#!/usr/bin/env python3
"""
默写助手 · 本地/NAS 语音生成 + 词库持久化服务
=============================================
无需 API key，使用微软 Edge 在线神经语音（与 Azure 神经音色同源）。
同时把词库（words / history）持久化到 NAS 文件，替代浏览器 localStorage，
清缓存 / 换设备 / 多设备都能可靠读写同一份数据。

启动：
    python3 tts_server.py --port 8765 --dir ./audio --data-dir ./data

接口：
    GET  /api/health          健康检查
    GET  /api/voices          可用音色列表
    POST /api/tts             生成语音
         请求 JSON: {"text":"春天来了","lang":"zh","voice":"zh-CN-XiaoxiaoNeural","rate":"+0%"}
         返回 JSON: {"ok":true,"file":"<sha256>.mp3","url":"/audio/<sha256>.mp3","cached":true/false}
    GET  /api/data            读取词库（words / history / deletedKeys / updated）
    POST /api/data            保存词库（原子落盘，避免半截文件）
    POST /api/translate       英译中（免费公网翻译大模型，无需 API key）
    GET  /api/audio/gc        预览孤儿音频（dry-run）
    POST /api/audio/gc        清理无任何词条引用的孤儿音频

依赖：
    pip install "edge-tts>=7.3.1"   （7.3.1+ 适配微软 Sec-MS-GEC v2 鉴权，旧版会 403）
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

try:
    import edge_tts
except ImportError:
    print("缺少 edge-tts，请先运行: pip install \"edge-tts>=7.3.1\"", file=sys.stderr)
    sys.exit(1)

# 默认音色（中文晓晓 / 英文 Aria），可在前端切换
DEFAULT_VOICES = {"zh": "zh-CN-XiaoxiaoNeural", "en": "en-US-AriaNeural"}
# 前端可选音色白名单（防止任意音色名打到服务上）
ALLOWED_VOICES = {
    "zh-CN-XiaoxiaoNeural", "zh-CN-XiaoyiNeural", "zh-CN-YunyangNeural",
    "zh-CN-YunxiNeural", "zh-CN-liaoning-XiaobeiNeural", "zh-CN-shaanxi-XiaoniNeural",
    "en-US-AriaNeural", "en-US-JennyNeural", "en-US-GuyNeural", "en-US-DavisNeural",
    "en-US-SaraNeural", "en-GB-SoniaNeural", "en-GB-RyanNeural",
}
AUDIO_DIR = "./audio"          # 由命令行参数覆盖
DATA_DIR = "./data"            # 词库持久化目录（由命令行参数覆盖）
RATE_RE = re.compile(r'^[+-]\d{1,3}%$')  # edge-tts 语速格式，如 +0% / -10%

# 同一文本并发生成时共用任务，避免重复请求
_inflight = {}
_inflight_lock = threading.Lock()
_data_lock = threading.Lock()


def data_file():
    return os.path.join(DATA_DIR, "words.json")


def read_data():
    """读取词库；文件不存在或损坏时返回空结构。"""
    path = data_file()
    with _data_lock:
        if not os.path.isfile(path):
            return {"words": [], "history": [], "deletedKeys": [], "updated": 0}
        try:
            with open(path, "r", encoding="utf-8") as f:
                d = json.load(f)
            return {
                "words": d.get("words", []) if isinstance(d.get("words"), list) else [],
                "history": d.get("history", []) if isinstance(d.get("history"), list) else [],
                "deletedKeys": d.get("deletedKeys", []) if isinstance(d.get("deletedKeys"), list) else [],
                "updated": d.get("updated", 0),
            }
        except Exception as e:
            print("[data] 读取失败: %s" % e, file=sys.stderr)
            return {"words": [], "history": [], "updated": 0}


def write_data(words, history, updated, deleted_keys=None):
    """原子写入词库；写前把旧版本留一份备份，防止误覆盖。"""
    path = data_file()
    payload = {"words": words, "history": history,
               "deletedKeys": deleted_keys or [], "updated": updated}
    with _data_lock:
        os.makedirs(DATA_DIR, exist_ok=True)
        # 内容与旧版不同才备份，保留最近 20 份
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    old = f.read()
                new = json.dumps(payload, ensure_ascii=False)
                if old != new:
                    bdir = os.path.join(DATA_DIR, "backups")
                    os.makedirs(bdir, exist_ok=True)
                    bpath = os.path.join(bdir, "words-%d.json" % int(time.time() * 1000))
                    with open(bpath, "w", encoding="utf-8") as f:
                        f.write(old)
                    keep = sorted(os.listdir(bdir))[-20:]
                    for name in os.listdir(bdir):
                        if name not in keep:
                            try:
                                os.remove(os.path.join(bdir, name))
                            except OSError:
                                pass
            except Exception as e:
                print("[data] 备份失败: %s" % e, file=sys.stderr)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False)
        os.replace(tmp, path)
    return payload


# 免费公网翻译大模型（B站开源 Index-Translate，35B-A3B，OpenAI 兼容，无需 key）
TRANSLATE_API = "https://index-translate.bilibili.com/v1/chat/completions"
TRANSLATE_MODEL = "Index-Translate-35B-A3B"
TRANSLATE_UA = "Index-Translate-Client/1.0"   # 公网 WAF 要求，否则返回 412


def translate_en_to_zh(text):
    """调用免费公网翻译大模型；失败抛异常由前端降级处理。"""
    prompt = (
        "你是中小学生英语默写助手，把下面的英文翻译成中文释义。严格遵守：\n"
        "1. 单词：只输出 1~3 个最常用中文义项，用「、」连接（如：熊猫；苹果）；\n"
        "2. 句子：只输出一句通顺自然的中文译文；\n"
        "3. 只输出中文，不要重复英文原词、不要音标、词性、例句、括号说明或任何解释，不要换行。\n\n"
        + text
    )
    payload = {
        "model": TRANSLATE_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.0,
        "max_tokens": 512,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(
        TRANSLATE_API,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": TRANSLATE_UA},
        method="POST",
    )
    last_err = None
    for attempt in range(2):  # 免费公网偶发 504，重试一次
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            out = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
            return (out or "").strip()
        except Exception as e:
            last_err = e
    raise last_err


def audio_gc(dry_run=True):
    """按词库引用集清理孤儿音频（内容 hash 命名，只删无任何词条引用的文件）。"""
    d = read_data()
    refs = set()
    for w in d.get("words", []):
        if isinstance(w, dict) and w.get("audio"):
            refs.add(os.path.basename(str(w["audio"])))
    if not os.path.isdir(AUDIO_DIR):
        return {"ok": True, "total": 0, "referenced": len(refs), "orphans": [], "removed": 0, "freed": 0}
    files = [f for f in os.listdir(AUDIO_DIR)
             if re.fullmatch(r'[0-9a-f]{24}\.mp3', f) and os.path.isfile(os.path.join(AUDIO_DIR, f))]
    orphans = sorted(set(files) - refs)
    freed = sum(os.path.getsize(os.path.join(AUDIO_DIR, f)) for f in orphans)
    removed = 0
    if not dry_run:
        for f in orphans:
            try:
                os.remove(os.path.join(AUDIO_DIR, f))
                removed += 1
            except OSError as e:
                print("[gc] 删除失败 %s: %s" % (f, e), file=sys.stderr)
    return {"ok": True, "total": len(files), "referenced": len(refs & set(files)),
            "orphans": orphans, "removed": removed, "freed": freed,
            "dryRun": dry_run}


def text_hash(text, voice, rate):
    """内容+音色+语速 决定文件名：任一变化即生成新文件，天然防错配。"""
    raw = (text + "|" + voice + "|" + rate).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:24]


def safe_voice(lang, voice):
    if voice in ALLOWED_VOICES:
        return voice
    return DEFAULT_VOICES.get(lang, DEFAULT_VOICES["en"])


async def _generate(text, voice, rate, path):
    comm = edge_tts.Communicate(text, voice, rate=rate)
    await comm.save(path)


async def synthesize(text, voice, rate, path):
    """生成语音文件；已存在则直接复用缓存。"""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    tmp = path + ".tmp"
    await _generate(text, voice, rate, tmp)
    if not os.path.exists(tmp) or os.path.getsize(tmp) == 0:
        raise RuntimeError("生成结果为空")
    os.replace(tmp, path)  # 原子落盘，避免半截文件
    return True


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        print("[tts] " + (fmt % args), file=sys.stderr)

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        # 应用页在 COEP=require-corp 下加载跨域音频时，需要 CORP 头才不被拦
        self.send_header("Cross-Origin-Resource-Policy", "cross-origin")

    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, content_type="audio/mpeg"):
        if not os.path.isfile(path):
            self.send_error(404)
            return
        size = os.path.getsize(path)
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "public, max-age=31536000, immutable")
        self._cors()
        self.end_headers()
        with open(path, "rb") as f:
            self.wfile.write(f.read())

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/api/health":
            self._json({"ok": True, "service": "edge-tts", "dir": AUDIO_DIR,
                        "storage": DATA_DIR, "dataSync": True})
        elif p == "/api/voices":
            self._json({"ok": True, "voices": sorted(ALLOWED_VOICES), "default": DEFAULT_VOICES})
        elif p == "/api/data":
            d = read_data()
            d["ok"] = True
            self._json(d)
        elif p == "/api/audio/gc":
            self._json(audio_gc(dry_run=True))
        elif p.startswith("/audio/"):
            name = os.path.basename(p)
            if not re.fullmatch(r'[0-9a-f]{24}\.mp3', name):
                self.send_error(400)
                return
            self._file(os.path.join(AUDIO_DIR, name))
        else:
            self.send_error(404)

    def do_POST(self):
        p = urlparse(self.path).path
        if p == "/api/audio/gc":
            self._json(audio_gc(dry_run=False))
            return
        if p == "/api/translate":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 20000:
                    self._json({"ok": False, "error": "invalid body length"}, 400)
                    return
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                text = (data.get("text") or "").strip()
                if not text:
                    self._json({"ok": False, "error": "empty text"}, 400)
                    return
                zh = translate_en_to_zh(text)
                if not zh:
                    self._json({"ok": False, "error": "empty translation"}, 502)
                    return
                self._json({"ok": True, "text": zh, "source": "index-translate"})
            except Exception as e:
                self._json({"ok": False, "error": str(e)}, 502)
            return
        if p == "/api/data":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 20000000:
                    self._json({"ok": False, "error": "invalid body length"}, 400)
                    return
                data = json.loads(self.rfile.read(length).decode("utf-8"))
                words = data.get("words", [])
                history = data.get("history", [])
                deleted_keys = data.get("deletedKeys", [])
                if not isinstance(words, list) or not isinstance(history, list) or not isinstance(deleted_keys, list):
                    self._json({"ok": False, "error": "words/history/deletedKeys must be arrays"}, 400)
                    return
                updated = int(time.time() * 1000)
                payload = write_data(words, history, updated, deleted_keys)
                self._json({"ok": True, "updated": payload["updated"],
                            "words": len(words), "history": len(history)})
            except Exception as e:
                self._json({"ok": False, "error": str(e)}, 500)
            return
        if p != "/api/tts":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 100000:
                self._json({"ok": False, "error": "invalid body length"}, 400)
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            text = (data.get("text") or "").strip()
            lang = (data.get("lang") or "zh")
            voice = safe_voice(lang, data.get("voice") or "")
            rate = data.get("rate") or "+0%"
            if not RATE_RE.match(rate):
                rate = "+0%"
            if not text:
                self._json({"ok": False, "error": "empty text"}, 400)
                return
            name = text_hash(text, voice, rate) + ".mp3"
            path = os.path.join(AUDIO_DIR, name)
            cached = os.path.exists(path) and os.path.getsize(path) > 0
            if not cached:
                asyncio.run(synthesize(text, voice, rate, path))
            self._json({"ok": True, "file": name, "url": "/audio/" + name,
                        "voice": voice, "cached": cached})
        except Exception as e:
            self._json({"ok": False, "error": str(e)}, 500)


def main():
    global AUDIO_DIR, DATA_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--dir", default="./audio", help="音频存放目录")
    ap.add_argument("--data-dir", default="./data", help="词库持久化目录")
    args = ap.parse_args()
    AUDIO_DIR = os.path.abspath(args.dir)
    DATA_DIR = os.path.abspath(args.data_dir)
    os.makedirs(AUDIO_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    print("默写助手服务启动: http://localhost:%d" % args.port)
    print("  音频目录: %s" % AUDIO_DIR)
    print("  词库文件: %s" % data_file())
    print("可用音色: %d 个；默认 中文=%s 英文=%s" % (
        len(ALLOWED_VOICES), DEFAULT_VOICES["zh"], DEFAULT_VOICES["en"]))
    server = ThreadingHTTPServer(("0.0.0.0", args.port), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
        server.shutdown()


if __name__ == "__main__":
    main()

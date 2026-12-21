#!/usr/bin/env python3
"""
默写助手 · 本地/NAS 语音生成服务（edge-tts）
=============================================
无需 API key，使用微软 Edge 在线神经语音（与 Azure 神经音色同源）。

启动：
    python3 tts_server.py --port 8765
    python3 tts_server.py --port 8765 --dir ./audio

接口：
    GET  /api/health          健康检查
    GET  /api/voices          可用音色列表
    POST /api/tts             生成语音
         请求 JSON: {"text":"春天来了","lang":"zh","voice":"zh-CN-XiaoxiaoNeural","rate":"+0%"}
         返回 JSON: {"ok":true,"file":"<sha256>.mp3","url":"/audio/<sha256>.mp3","cached":true/false}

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
RATE_RE = re.compile(r'^[+-]\d{1,3}%$')  # edge-tts 语速格式，如 +0% / -10%

# 同一文本并发生成时共用任务，避免重复请求
_inflight = {}
_inflight_lock = threading.Lock()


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
            self._json({"ok": True, "service": "edge-tts", "dir": AUDIO_DIR})
        elif p == "/api/voices":
            self._json({"ok": True, "voices": sorted(ALLOWED_VOICES), "default": DEFAULT_VOICES})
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
    global AUDIO_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--dir", default="./audio", help="音频存放目录")
    args = ap.parse_args()
    AUDIO_DIR = os.path.abspath(args.dir)
    os.makedirs(AUDIO_DIR, exist_ok=True)
    print("edge-tts 服务启动: http://localhost:%d  (音频目录: %s)" % (args.port, AUDIO_DIR))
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

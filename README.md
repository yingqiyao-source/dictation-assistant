# 默写助手 (Dictation Assistant)

一个面向中小学学生的**语文 + 英语默写练习工具**。纯前端单文件网页应用，打开即用，支持汉字词语、英语单词、英语句子与课文默写，内置语音朗读、手写板、自动批改、错题订正与抄写练习。

> 当前版本：`1.0.48` ｜ 许可证：ISC ｜ 形态：单文件网页应用（PWA，可打包 Android）

## ✨ 功能特性

### 默写模式
- 📝 **普通默写** — 按顺序显示词语/句子，写完逐题核对
- 🔁 **错题订正** — 自动收集错题，一键生成订正练习
- ✍️ **抄写练习** — 每字 3 格描红，帮助规范书写

### 核心能力
- 🔊 **语音朗读** — 基于浏览器原生 Web Speech API，中文 `zh-CN` / 英文 `en-US` 自动切换（英文句子 TTS 效果好）
- 🖊️ **手写板** — 默写后在手写板书写答案，支持压感笔，答案以图片存档
- ✅ **自动批改（OCR）** — 接入 Tesseract.js 对手写答案做 OCR 识别并自动判分（英文可用，**中文手写识别率偏低，建议人工复核**）
- 📚 **集合管理** — 按课程/单元分组（`三年级/上册/第1课` 这种 `/` 层级），默写前可多选集合、父集全选子集
- 📤📥 **词库导入导出** — 词语数据支持 JSON 导入/导出，自动去重，方便备份与跨设备迁移
- 💾 **本地持久化** — 词语本与练习历史存于浏览器 `localStorage`，无需联网/账号

### 支持的题型
| 类型 | 说明 | 语音 | OCR 批改 |
|---|---|---|---|
| 语文词语（cn） | 汉字词语，默写后手写 | 朗读拼音/词语 | 中文手写识别差，建议人工 |
| 英语单词（en） | 英文单词，默写后手写 | ✅ 英文 TTS | ✅ 较可用 |
| 英语句子（en-sentence） | 英文句子，整句一个格子 | ✅ 英文 TTS | ✅ 较可用 |
| 课文默写（textbook） | 长文本段落默写 | 无（中文无音频） | 建议人工 |

## 🚀 使用方法

### 方式一：浏览器直接使用（最简单）
直接用浏览器打开 `index.html` 即可使用。
- 语音朗读需要浏览器支持 Web Speech API（Chrome / Edge 桌面端和安卓端支持最好），且**首次使用需联网**加载语音。
- OCR 批改需要联网从 CDN 加载 Tesseract.js 模型。

### 方式二：打包为 Android APK

APK 采用**极简 WebView 壳 + 原生系统 TTS 桥**：
- 离线神经网络模型（Sherpa/Piper，约 330MB）**不打进 APK**——WebView 装不下也跑不动；
- 安卓端语音统一走系统 TTS（`android.speech.tts.TextToSpeech`，中文/英文即时、零模型、零卡顿）；
- 网页 `index.html` 检测到 `window.AndroidTTS` 时自动走原生桥，覆盖网页的离线引擎选择。

```bash
# 直接用 Android SDK build-tools 打包（无需 Gradle / Capacitor）
cd android_build
bash build_apk.sh
# APK 输出：android_build/build/dictation-assistant-v1.0.48.apk（约 70KB）
```
构建环境要求：Android SDK Platform 35 + Build Tools 35.0.0、`aapt2`/`d8`/`apksigner`/`zipalign`（脚本内已写绝对路径，按需修改）、JDK 17+。
签名用 `android_build/keystore/debug.keystore`（debug 密钥，别名 `androiddebugkey`）。

> 注：若设备缺少中文语音数据包，首次启动会引导安装；请确认系统已装中文 TTS 语音（多数国产安卓机自带）。

## 📦 项目结构

```
dictation-assistant/
├── index.html            # 主应用（单文件，内联 CSS/JS）
├── manifest.json         # PWA Manifest
├── sw.js                 # Service Worker（PWA 离线缓存）
├── icon.png              # 应用图标
├── capacitor.config.json # Capacitor 配置（appId / appName / webDir）
├── package.json          # npm 依赖与脚本
├── .github/workflows/    # GitHub Actions：APK 自动构建
└── README.md
```
> `android/` 与 `www/` 由 Capacitor 命令生成，不在版本库中。

## 🛠️ 技术栈
- **前端** — 纯 HTML + CSS + JavaScript（无框架依赖）
- **语音合成** — Web Speech API（浏览器原生 TTS）
- **手写识别/批改** — Tesseract.js（CDN 加载，中文手写识别率偏低）
- **跨平台** — Capacitor 8.x（Android 打包）+ PWA（Service Worker）
- **持久化** — localStorage

## 📝 数据格式

词语数据（存于 `localStorage`，键 `dictation_words`）：
```json
{
  "word": "苹果",
  "pinyin": "píng guǒ",
  "collection": "三年级/上册/第1课",
  "type": "cn"
}
```
- `word` — 词语/句子原文
- `pinyin` — 拼音（中文词语用，英文可为空）
- `collection` — 所属集合（支持 `/` 层级分隔）
- `type` — 题型：`cn`(语文词语) / `en`(英语单词) / `en-sentence`(英语句子) / `textbook`(课文默写)

## 📤📥 词库导入导出
- **导出**：词语本页面「📤 导出数据」→ 下载 `默写助手_词库_YYYY-MM-DD.json`
- **导入**：「📥 导入数据」→ 选 JSON 文件，相同词语+集合自动去重

## ⚠️ 已知限制
- **中文手写 OCR 识别率偏低**：自动批改对中文不可靠，默认走人工判分；英文单词/句子相对可用。
- **纯前端、无后端**：数据仅存于当前浏览器 `localStorage`，换设备/清缓存会丢失，需手动导出备份。
- **联网依赖**：语音朗读与 OCR 批改首次使用需联网（CDN 资源）。
- 单人维护，仓库尚在持续打磨中。

## 🌐 英文释义自动翻译（两级兜底）

预习页与词语管理列表的英文条目（单词 / 句子），**未手填中文释义时会自动翻译并显示**：

- **第一级（默认生效，零下载）**：桌面 Chrome / Edge 138+ 用浏览器内置 `Translator` API（Gemini Nano 本地推理，免费、离线、文字不出设备）。
- **第二级（可选增强，覆盖手机 / WebView / 旧浏览器）**：当浏览器不支持第一级时，懒加载本地 `transformers.js` + `opus-mt-en-zh` INT8 模型（约 80–180 MB）做设备内翻译，全程不连外部翻译服务。
- 两级都不可用（或未部署模型）→ 自动隐藏中文，不报错、不影响其它功能。
- 人工录入的「中文释义」优先级最高，始终优先显示；自动翻译结果标注「自动」以示区分。
- **已经添加（历史）的单词 / 句子同样会自动翻译**：译文会写回数据并永久保存（用 `meaningAuto` 标记来源），之后手机 / 平板 / 安卓 App 等**无翻译能力的设备**，只要同步了数据就能直接看到中文，不必再翻译一次。
- 词语管理页新增 **🌐 批量补中文（历史英文）**：一键把全部尚无中文的英语条目翻译并落库（带进度提示）；另有 **↩️ 清除自动翻译** 可一键撤销机器译文，人工填写的释义不受影响。

**部署第二级（可选）**：在能联网的机器上运行 `tools/fetch_translate_model.sh`，把运行时与模型拉到 `vendor/translate/`；再把 `vendor/` 整目录同步到 NAS / 本地服务器即可。然后进入「语音」页底部的 **🌐 本地翻译模型** 卡片，勾选「启用本地翻译模型」并保存——库路径 / 模型目录 / 量化类型 / WebGPU 均可在该卡片内设置（存本机 localStorage，无需改代码）。

> ⚠️ 注意：第二级为**可选增强**，未部署时仅桌面 Chrome/Edge 有自动翻译；安卓 APK 的 WebView（file://）下 `transformers.js` 的动态加载需另行验证，可能需让 APK 改用本地 http 服务而非 file://（参考语音 Sherpa 的兼容处理）。
>
> 💡 **手机 / 安卓 App 想看中文**：请先在桌面 Chrome/Edge 138+（或已部署本地模型的设备）点一次「批量补中文」，再用「导出数据 → 手机端导入」同步。因为译文会存进数据，同步后手机无需任何翻译能力即可显示。

## 🎙️ 预生成音频（高质量神经语音，无需 API key）

录入时把词语 / 句子转成高质量音频存到 NAS，朗读时优先播放。音质来自微软 Edge 神经语音（与 Azure 神经音色同源），**完全免费、无需申请任何 key**，全设备听到的都是同一个高质量声音——特别适合手机 / 平板（浏览器自带语音质量参差）。

**工作方式**：词条增加 `audio` 字段（文件名）；朗读优先级为 **绑定音频 → Azure 现请求 → 系统语音**，音频加载失败会自动回退，不会哑火。音频按「文本+音色+语速」的 hash 命名，内容一变即生成新文件，天然防错配。

### 本机验证（第一阶段）

```bash
pip install "edge-tts>=7.3.1"        # 7.3.1+ 适配微软 Sec-MS-GEC v2 鉴权，旧版 403
python3 tts_server.py --port 8765 --dir ./audio
```

然后在应用「语音」页的 **🎙️ 预生成音频** 卡片：勾选启用、服务地址填 `http://localhost:8765`、选好中英文音色（默认晓晓 + Aria）、保存。点「测试连接」确认就绪。

- **单条**：添加词条后自动异步补生成（静默，失败不影响录入）。
- **批量**：词语管理页「🎙️ 批量生成语音」按钮，为所有已录入但无音频的词条逐个生成，带进度、可中断、失败可重试。

接口：`GET /api/health`、`GET /api/voices`、`POST /api/tts`、`GET /audio/<hash>.mp3`、`GET/POST /api/data`（词库持久化）、`POST /api/translate`（英译中）、`GET/POST /api/audio/gc`（孤儿音频预览/清理）。

**孤儿音频清理**：音频按内容 hash 命名，删词/改词后旧文件不会自动删除。在「语音」页点「🧹 清理无用语音」，服务端按词库 `audio` 引用集找出无引用文件，先预览数量与体积、确认后清理，零误删。

**自动翻译（免费云端大模型）**：NAS 服务代理 B站开源 `Index-Translate-35B-A3B` 免费公网 API（OpenAI 兼容，无需注册/API key，国内直连），手机/平板/桌面统一可用；断网或 NAS 不可用时自动降级到浏览器内置 Translator / 本地模型。

**词库存储**：配了服务地址后，词库（words / history）自动同步到 NAS 文件 `data/words.json`（原子落盘），localStorage 只作本地缓存兜底——清缓存、换设备、多设备不再丢数据；服务不可用时仍可离线使用。

**多设备合并策略**：不做整份覆盖，而是按「内容 + 类型 + 集合」合并去重，两边独有的词都保留；同一条词冲突时保留已关联的 `audio`、优先人工填写的中文释义（非自动）。每次写入前服务端自动把旧版留一份到 `data/backups/`（保留最近 20 份）。

> ⚠️ 音频文件不进 git（`.gitignore` 已排除 `audio/`），部署时需保证 NAS 上该目录可写。第二阶段将把 tts 服务并入 NAS Docker（与同步 API 同容器），并把 `/api` 与 `/audio` 反代到同源，彻底消除跨域问题。

## 🖥️ NAS 部署（QNAP · 已实测）

**访问地址**：`http://<NAS_IP>:5079/`（5077/5078 被 QNAP 自带服务占用）。手机浏览器打开后「添加到主屏幕」即 PWA。

**目录**：网站文件放 `/share/Download/dictation-app-v2`（`index.html` + `vendor/` + `models/` + `nginx-root.conf`）。Container Station → 应用程序 → 创建 → 粘贴 `docker-compose.yml` 内容。

**两个必须知道的坑**（QNAP 特有）：
1. **镜像拉不下来**：QNAP 连不上 Docker Hub。在「映像 → 提取 → 高级模式」填 `docker.1ms.run/library/nginx:alpine` 拉取（毫秒源可用；轩辕源实测失败）。
2. **403 Forbidden**：nginx worker 默认以 `nginx` 用户运行，QNAP 的 ACL 阻止该用户读挂载文件（即使目录 777、文件 644，`wc` 能读但 nginx 报 Permission denied）。**解法**：挂载 `nginx-root.conf` 到 `/etc/nginx/nginx.conf`，其中写 `user root;`——worker 以 root 运行即可读。

**更新应用**：覆盖 `/share/Download/dictation-app-v2/index.html` 后在 Container Station 重启 `dictation-v2`。

**tts 服务（已跑通）**：`http://<NAS_IP>:8765/`，应用「语音」页服务地址填这个。容器联网装 edge-tts 失败的解法：本机 `pip download --platform musllinux_1_2_x86_64 --python-version 3.13 --implementation cp --abi cp313 --only-binary=:all: -d wheels-musl 'edge-tts>=7.3.1'` 下载 wheel，挂载进容器 `pip install --no-index --find-links=/wheels edge-tts` 离线安装（见 `docker-compose-tts.yaml`）。这样容器完全不用联网。跨域已验证（tts_server 带 CORS + CORP 头）。

## 📌 更新日志 (Changelog)

### v1.0.56（2026-12-24）
- **免费云端翻译**：`tts_server.py` 新增 `POST /api/translate`，代理 B站 Index-Translate 35B-A3B 免费公网翻译大模型（免 key、国内直连）；前端 `translateText()` 云端优先，浏览器/本地模型兜底。解决手机/平板无法自动翻译的问题。
- **手写板橡皮修复**：订正手写板补橡皮；抄写橡皮改背景色覆盖，不再擦掉背景。
- **删除/修改持久化修复**：加墓碑（deletedKeys）同步，防止刷新后旧词复活。

### v1.0.54（2026-12-23）
- **词库同步改为合并去重**：不再整份替换；多设备独有词全保留，冲突时保 audio 与人工释义；NAS 写入前自动备份最近 20 份到 `data/backups/`。

### v1.0.53（2026-12-23）
- **词库持久化到 NAS**：`tts_server.py` 新增 `GET/POST /api/data`，词库存 NAS `data/words.json`（原子写入），替代纯 localStorage；本地缓存兜底、多设备同步、清缓存不丢。
- **修复手写板「重新朗读」**：补传词条对象，优先播绑定音频。
- **编辑词语同步更新语音**：内容/类型变化时解绑旧音频并异步重新生成；未变则保留。
- **语音标记与去重**：词卡显示 🎙️ 已关联语音标记；批量生成明确跳过已有语音并统计数量。

### v1.0.52（2026-12-22）
- **TTS 服务上 NAS 成功**：`http://<NAS_IP>:8765/`，edge-tts 神经语音无需 key。容器联网装包失败的解法 = 本机下载 musllinux wheel（`wheels-musl/`）+ 离线安装，容器零联网。端到端验证：单条/批量/自动补生成/跨域播放全通过，console 零错误。新增 `docker-compose-tts.yaml`。

### v1.0.51（2026-12-22）
- **QNAP NAS 部署成功**：静态站跑在 `http://<NAS_IP>:5079/`，全资源 200 验证通过；PWA 可添加到主屏幕。
  - 新增 `nginx-root.conf`（`user root;` 解决 QNAP ACL 导致的 nginx 403）、`nginx-root-with-proxy.conf`（含 tts 反代，备用）、`docker-compose-with-tts.yaml`（双服务配置，备用）。
  - `docker-compose.yml` 改为已验证的单服务版，镜像源 `docker.1ms.run`。

### v1.0.50（2026-12-21）
- **预生成音频（第一阶段·本机验证）**：录入时可用 edge-tts 神经语音生成音频并绑定词条，朗读优先播放，失败自动回退。无需 API key。
  - 新增 `tts_server.py`（HTTP 服务，13 个可选音色，hash 命名 + 缓存 + 原子落盘 + CORS/CORP）；「语音」页新增预生成音频设置卡片（开关 / 服务地址 / 中英文音色可选 / 测试连接）。
  - 词语管理页新增「批量生成语音」按钮（进度、可中断、失败可重试）；添加词条后自动异步补音频。
  - `.gitignore` 排除 `audio/`；README 新增部署说明。

### v1.0.49（2026-11-03）
- **英文释义自动翻译（两级兜底）**：未手填中文的英文条目（单词 / 句子）现在会自动翻译。
  - 第一级：桌面 Chrome/Edge 138+ 浏览器内置 `Translator` API（免费、离线、隐私）。
  - 第二级（可选）：浏览器不支持时，懒加载本地 `transformers.js` + `opus-mt-en-zh` INT8 模型兜底，覆盖手机 / WebView / 旧浏览器；模型运行时懒加载、**绝不进 APK**。
  - 人工录入的「中文释义」优先级最高；自动翻译结果标注「自动」；两级都不可用则优雅隐藏。
  - 新增 `tools/fetch_translate_model.sh` 一键拉取翻译运行时与模型。
  - 「语音」页新增 **🌐 本地翻译模型** 设置卡片：可在界面内开关、填库路径 / 模型目录 / 量化类型 / WebGPU，存本机 localStorage，无需改代码。默认关闭。
  - **历史条目也能自动翻译**：译文写回词条并永久保存（`meaningAuto` 标记），同步数据后手机 / 安卓 App 无翻译能力也能显示；新增「批量补中文」「清除自动翻译」按钮，无翻译能力时给出明确提示。

### v1.0.47（2026-10-16）

### v1.0.47（2026-10-16）
- **彻底移除 Kokoro 模型**：删除 Kokoro 全部代码、设置项与 `vendor/kokoro`、`models/kokoro`（约 100MB）。Kokoro（89MB 模型 + 主线程 wasm 推理 + 开屏自动预载）是「一打开就卡好久、使用中卡死」的根因。
- **默认引擎改为系统语音（瞬时·零卡顿）**：开屏不再自动预载任何离线模型；系统语音走浏览器 `speechSynthesis`，异步播放、不占主线程，从根上消除卡顿与卡死。
- **Piper 改为可选且懒加载**：仅在设置中主动选「Piper 离线」、且首次朗读该引擎时才加载（约 60MB），不再拖慢开屏。

### v1.0.46（2026-10-14）
- **修复「朗读几次后卡死且没声音」**：根因是每次播放都 `new AudioContext()`，而 **iOS Safari 对 AudioContext 实例数有上限（约 6 个）**，超限后新 context 处于 `suspended` 状态、`start()` 不出声且 `onended` 永不触发 → 单槽控制器 `_openBusy` 永久锁死 → 后续点击全部静音。改为**单一复用 AudioContext + 播放前 `resume()` + `onended` 安全网超时**；并在单槽控制器增加 **45s 看门狗**，推理/播放异常时强制解锁续播，杜绝永久卡死。
- **iPad 朗读稳定性**：iPad/iPhone 上 WebGPU 尚不成熟易卡死，改为**这些设备强制走 wasm**（稳定，仅略慢），桌面独显才用 webgpu。
- **「再次打开无需手动加载模型」**：进入默写页时**自动后台预载**离线模型（引擎为系统语音时跳过）；并开启 transformers.js **浏览器缓存**（`useBrowserCache`），模型文件第二次打开即秒级从浏览器缓存就绪，不再重下 92MB。模型加载改为**并发去重**，多次调用只拉取一次。

### v1.0.45（2026-10-13）
- **修复 Piper 在 NAS 子路径下 404（路径多拼了一层 `vendor/`）。** `vendor/piper/piper-tts-web.js` 的 `HF_BASE` 原先按 `../models/piper` 从 `vendor/piper/` 计算，只上跳一级 → `vendor/models/piper`（错误）。改为 `../../models/piper`，正确落到与 `vendor/` 同级的 `models/piper`。此前你 NAS 上那条 `essac`(应为 `lessac`) 的报错也来自旧脚本副本——**务必把整个应用文件夹重新覆盖**到 NAS 再刷新。
- **Kokoro 朗读卡顿/连点卡死优化（四件套）：**
  1. **WebGPU 优先**：有 WebGPU（iPad / 桌面独显）时推理走 GPU，快数倍且不占主线程；不可用时自动回退 wasm（单线程，普通 NAS 静态服务器即可，无需 COOP/COEP）。
  2. **同词语音缓存**：同一词/同一语速的推理结果缓存，重读≈零延迟，不再每次重新跑几秒 wasm。
  3. **单槽控制器 + 打断**：推理期间快速连点只保留「最新一次」请求，且新朗读先打断上一段播放，避免 wasm 推理在主线程堆叠导致卡死。
  4. **模型预热**：加载完成后预热一次极短推理，消除「首次朗读冷启动慢」。
- 注：朗读按钮在推理进行中会短暂置灰，属于正常的防卡死保护；同词重读会立即从缓存播放。

### v1.0.44（2026-10-12）
- **修复 NAS 子路径部署下 Kokoro 离线加载失败（确定性 bug）。** 之前 `index.html` 把模型路径拼成绝对 `http(s)` URL 传给 transformers.js，而离线模式 `env.allowRemoteModels=false` 会拦截任何 `http(s)` 路径 → 报 `attempted to load a remote file`。改为传**相对路径** `models/kokoro`，transformers 走本地 `getFile()`（按 `document.baseURI` 解析到同源子路径，兼容 QNAP `/Public/...` 等任意子路径），不再被拦截。
- **修复 Kokoro 语音 `.bin` 离线必失败。** `kokoro.bundle.js` / `kokoro.iife.js` 中语音权重原先硬编码从 HuggingFace 拉取（`.../resolve/main/voices/af_heart.bin`），离线环境拿不到。改为按 `document.baseURI` 取本地 `./models/kokoro/voices/<voice>.bin`，HTTP 与 `file://`(内存 shim) 两种模式均生效。
- **Piper 加载失败给出明确指引。** 原先模型配置文件缺失时只抛 `JSON Parse error: Unrecognized token '<'`（拿到的是 HTML 404 页）。`piper-tts-web.js` 的 `fetchBlob` 现检查 HTTP 状态并提示「请确认 NAS 上该模型文件已完整拷贝」；`index.html` 引擎加载失败提示追加「多半是 NAS 上模型文件未完整拷贝，请把整个应用文件夹（含 vendor/ 与 models/）重新覆盖再刷新」。
- 注意：NAS 部署务必**完整拷贝 `vendor/` 与 `models/`**（尤其 `models/piper/` 含 ~63MB 的 `en_US-lessac-medium.onnx` 及其 `.onnx.json`），旧副本若只有空目录会导致 Piper 报上述 404。

### v1.0.43（2026-10-10）
- **QNAP / Apache Web 服务器（Web Station）兼容性修复**：很多 NAS 内置 Apache 不把 `.mjs` 识别为 JavaScript，导致离线引擎模块被浏览器以「MIME 不符」拒绝。改为：
  - 新增 `vendor/piper/onnxruntime-web/ort.all.bundle.min.js`（与 `.mjs` 同内容），`index.html` 的 import map 三处 `onnxruntime-*` 全部指向 `.js`；`piper-tts-web.js` 第 290 行动态 `import()` 也改指 `.js` —— **彻底不依赖 `.mjs` 的 MIME**。
  - 新增根目录 `.htaccess`：为 `.mjs`/`.wasm`/`.onnx`/`.bin`/`.data` 兜底正确 MIME（对 nginx 部署无副作用）。
  - 部署提醒：iPad Safari 需 **iOS 16.4+** 才支持 import maps（否则离线 Kokoro/Piper 不加载，但系统/云端语音仍可用）；访问务必带结尾斜杠。

### v1.0.41（2026-10-10）
- **file:// 直接双击打开也能加载离线语音（Kokoro / Piper）。** 浏览器在 `file://` 下禁止 ES 模块、import map、动态 `import()` 与 `fetch` 本地文件，原「强制回退系统语音」行不通。改为：
  - 新增经典脚本(IIFE)引擎包：`vendor/kokoro/dist/kokoro.iife.js`（Kokoro，ort 已内联）、`vendor/piper/onnxruntime-web/ort.all.bundle.iife.js`（`window.__ORT__`）、`vendor/piper/piper-o91UDS6e.iife.js`（分词器，挂 `window.PIPER_PHONEMIZE_WRAP`）、`vendor/piper/piper-tts-web.file.js`（经典版 Piper，去 `import.meta`、改读全局、去 `export`）。
  - `index.html` 在 `file://` 下：注入上述经典脚本 → 显示「选择应用根目录」选择器（`webkitdirectory`）→ 用户选含 `vendor/` 与 `models/` 的文件夹后，安装 `fetch`/`XMLHttpRequest` 内存拦截器，把模型/wasm 从内存喂给引擎。引擎内部 `fetch` 走相对路径，由拦截器映射回所选目录文件；命中不到的资源返回 404（供 Piper 回退本地 wasm）。
  - 仅拦截 `vendor/`、`models/` 路径，其余（如 Azure 云端 TTS）仍走原生 `fetch`，不破坏在线功能。
  - **仍缺 Piper 语音模型**：`models/piper/en/en_US/lessac/` 目录为空，需补 `en_US-lessac-medium.onnx` 与同名词 `.onnx.json`；Kokoro 的 `models/kokoro` 已齐全。
  - 注：`vendor/`、`models/` 被 .gitignore 忽略，新 IIFE 文件与改过的 `piper-tts-web.file.js` 只存在于本地工作区；部署（NAS/本地）时务必把整个 `vendor/`、`models/` 重新同步；HTTP/NAS 部署逻辑不变（仍用相对路径模块 + import map）。

### v1.0.42（2026-10-10）
- **修：`file://` 下 ONNX Runtime 的 wasm 后端被浏览器拦截（报 `no available backend` / `Failed to resolve module specifier ... .jsep.mjs` / `import() is called from a CORS-cross-origin script`）。** 根因是 Chrome/Edge 在 `file://` 下把本地脚本视为「跨源」，动态 `import()` 其 wasm 后端模块时基准 URL 被置为 `about:blank` 而失败——与路径对错无关（路径 `./vendor/piper/onnxruntime-web/...` 解析正确）。唯一解法：用 **`--allow-file-access-from-files`** 启动浏览器。新增 `start-file.bat`：自动定位 Chrome/Edge，带该参数 + 独立 `--user-data-dir`（不污染日常配置）打开 `index.html`。直接双击 `index.html`（不带该参数）必然失败，故页面顶部提示与加载失败提示都已改为引导使用 `start-file.bat`（或改用 `serve.bat` 走本地服务器，最稳）。
- 新增文件：`start-file.bat`（file:// 专用启动器）。`vendor/`、`models/` 仍需整目录同步（被 .gitignore 忽略）。

### v1.0.40（2026-10-10）
- **部署健壮性：补齐「无尾斜杠子路径」场景。** v1.0.39 已把资源改为相对路径，但若以 `http://host/sub`（无尾斜杠）打开，浏览器会把 `./vendor` 解析成丢段的 `http://host/vendor` → 仍 404。`_baseDir()` 现对「末段无扩展名」补斜杠，且明确部署铁律：**务必带尾斜杠访问**（如 `http://nas:5077/dictation/`，或让 NAS 把 `/dictation` 重定向到 `/dictation/`），否则 import map 的相对地址仍会丢段。

### v1.0.39（2026-10-10）
- **NAS / 子路径部署修复：离线资源全改相对路径 + 单线程 wasm（去掉 COOP/COEP 依赖）。** 用户在 NAS（http 5077）下 Kokoro/Piper 仍 404。根因：`index.html` 与 `vendor/piper/piper-tts-web.js` 内大量**根绝对路径**（`/vendor/...`、`/models/...`）在子路径或 web 根未指到本项目时解析不到 → 404。
  - `index.html`：import map 三处 onnxruntime 映射、`KOKORO_CDN`/`PIPER_CDN`（统一用 `_assetUrl()` 基于 `document.baseURI` 算绝对 URL，并处理「URL 无尾斜杠」取目录）、`checkOfflineVendor` 探测、Kokoro 模型路径全部相对化，兼容任意挂载子路径。
  - `vendor/piper/piper-tts-web.js`（离线修改，需重新同步到部署目录）：`HF_BASE`/`ONNX_BASE`/`WASM_BASE` 改为基于 `import.meta.url` 模块自定位；第 289 行 ort bundle 的 `import()` 改相对；**第 292 行 `numThreads` 由 `navigator.hardwareConcurrency` 改为 `1`**——去掉对 SharedArrayBuffer 的依赖，不再要求服务器发 COOP/COEP 头。
  - Kokoro 侧同样在 `mod.env.backends.onnx.wasm` 强制 `numThreads=1`、`proxy=false`。
- **注意**：`vendor/`、`models/` 被 .gitignore 忽略，本次改了 `vendor/piper/piper-tts-web.js`，部署时务必把更新后的该文件（连同 `vendor/`、`models/` 整目录）重新同步到 NAS；Piper 还需本地 `models/piper/en/en_US/lessac/medium/en_US-lessac-medium.onnx` 存在（当前该目录为空，缺失则 Piper 会在模型阶段失败，需补下或保证可联网拉取）。

### v1.0.38（2026-10-09）
- **Kokoro 离线加载彻底修好（用 esbuild 打真正自包含的单文件 bundle）。** 真机仍报 Kokoro `Failed to fetch dynamically imported module`。根因：jsDelivr 的 `@huggingface/transformers@3.5.1/+esm` 并非单文件，而是带几百个指向 `src/` 源码树的相对懒加载 re-export 的门面；手写改写路径只会越改越乱（曾出现嵌套三层的 `/vendor/kokoro/vendor/kokoro/...` 坏路径），且 transformers 源码用模板字面量动态 `import()` 分块，根本无法静态托管。改用 esbuild 在本地把 `kokoro-js` 连同 `transformers` **源码**（`src/transformers.js`）整体打包：开启 `splitting`、`alias` 强制指向源码入口、`onnxruntime-web/onnxruntime-common/onnxruntime-node` 标记 external，产出 `vendor/kokoro/dist/kokoro.bundle.js`（3.6MB，自包含）。剥离注释后实测：真实 `import()` 调用 0、相对路径 404 风险 0，external 是裸 `onnxruntime-web`/`onnxruntime-node`/`onnxruntime-common`（均经 import map 解析到 Piper 共用的 `ort.all.bundle.min.mjs`；已确认该 bundle 导出 `Tensor`，可满足 `import { Tensor } from "onnxruntime-common"`）。
- **index.html 配套改造**：`<head>` 新增 import map（把 `onnxruntime-web`/`onnxruntime-node`/`onnxruntime-common` 全部映射到本地 ort bundle）；`KOKORO_CDN` 指向 `vendor/kokoro/dist/kokoro.bundle.js`；`_ensureKokoro` 删除旧的坏 `transformers@3.5.1/+esm` 导入，改用 `mod.env` 配置 `allowRemoteModels=false / allowLocalModels=true / localModelPath='/'` 强制本地 `/models/kokoro` 加载（不回退被墙的 HuggingFace Hub）。
- **说明**：`vendor/` 被 `.gitignore` 忽略，新 bundle 仅落在 `D:\dictation-assistant\vendor\kokoro\dist\`（沙箱即真机目录），刷新即用、无需发版外额外操作。旧的 `vendor/kokoro/npm/` 门面文件已弃用。验证：`node --check` 语法通过、import map JSON 合法、bundle 内部依赖图经脚本确认无 404。真机 wasm 推理结果需你刷新确认。

### v1.0.37（2026-10-09）
- **离线语音加载失败的根因修复（Kokoro 必败的 MIME 问题 + 预览服务器误用）。** 真机反馈「kokoro/piper 加载失败」。排查确认两点：
  - ① 平台预览/IDE 内嵌服务器（如 `http://127.0.0.1:63786`）不会暴露 `/vendor` 模型目录，导致 `/vendor/piper/piper-tts-web.js` 取不到 → `Failed to fetch dynamically imported module`。**离线模型只能通过本项目的本地服务器访问**。
  - ② `serve.py` 把 jsdelivr 的 ESM 文件（`xxx/+esm`，无扩展名）按 `application/octet-stream` 返回，浏览器拒绝当作模块加载 → Kokoro 链之前必败。已重写 `serve.py`：对 `+esm`/`.mjs`/`.js` 强制 `text/javascript`，并补 `.data` 映射。实测 `+esm`→`text/javascript`、`.wasm`→`application/wasm`、`.onnx`→`application/octet-stream` 均正确。
- **离线语音诊断增强**：新增 `_probeModule()` 探测模块是否可加载（检查 HTTP 状态与 `Content-Type`）；`checkOfflineVendor()` 在启动时探测 `/vendor`，不可达直接在「引擎状态」给出明确指引（「请用 serve.bat 从本文件夹启动本地服务器」）；Kokoro/Piper 加载失败时状态栏显示原始错误 + MIME/404 原因，并回退系统语音。验证：jsdom 6 断言全 PASS（vendor 不可达→明确警告、kokoro 失败→记录原因）；`serve.py` 各类型 MIME 经 `curl -I` 实测确认。
- **使用方式（重要）**：必须用本项目 `serve.bat`（或 `python serve.py`）从 `D:\dictation-assistant` 目录启动，浏览器打开 `http://localhost:8000`；不要用平台预览/双击 `file://` 打开，否则离线模型不可用（会回退系统/云端语音，日常默写不受影响）。

### v1.0.36（2026-10-08）
- **file:// 打开体验改进（离线语音模型提示不再阻断使用）。** 浏览器安全策略禁止 `file://` 页面 `fetch` 本地模型，Kokoro/Piper 离线引擎在 `file://` 下本就无法加载；本次让 `file://` 模式自动回退系统/云端语音（中英文照常朗读，不再硬加载离线模型报错），并灰掉语音设置里的离线引擎选项（仅内存态、不持久化，用本地服务器打开仍是离线引擎）。顶部提示条改为明确「系统/云端语音仍可正常朗读」，并新增「复制启动命令」按钮（一键复制 `python -m http.server 8000`）+「知道了」关闭按钮。验证：jsdom 17 断言全 PASS（`file://` 下引擎强制 system、离线选项禁用、提示条含复制/关闭按钮；`http://` 下行为无回归）。

### v1.0.35（2026-10-08）

- **语音模型改为本地离线加载**：Kokoro 与 Piper 两个开源 TTS 的运行时与模型权重已下载打包到项目 `vendor/`（运行时）与 `models/`（模型）目录，朗读时改走本地相对路径，不再依赖被墙的 `huggingface.co` / `cdn.jsdelivr.net`，国内真机不再出现「模型下载失败」。
  - `vendor/piper/`：piper-tts-web 运行时 + piper-wasm + onnxruntime-web（wasm 内联 bundle）+ 英文语音 `en_US-lessac-medium`。
  - `vendor/kokoro/`：kokoro-js + @huggingface/transformers + phonemizer + onnxruntime-common 的 ESM 依赖树（onnxruntime 复用 Piper 的 bundle）。
  - `models/kokoro/`：Kokoro-82M 权重（config/tokenizer/`onnx/model_quantized.onnx`/`voices/af_heart.bin`）。
  - `models/piper/`：Piper 英文语音模型。
  - 体积约 250–300MB，**不进 GitHub**（`vendor/`、`models/`、`output/` 已加入 `.gitignore`）。
- **必须用本地服务器打开**：浏览器禁止 `file://` 下 `fetch` 本地模型文件。项目根目录提供 `serve.py` / `serve.bat`，运行后访问 `http://localhost:8000` 即可；以 `file://` 打开时页面顶部会提示。`file://` 下语音模型无法加载，会自动回退系统语音。
- 加载状态文案由「下载」改为「加载」。

### v1.0.34（2026-10-08）
- **双引擎开源免费语音（彻底解决英文句子听不清）。** 集成两个完全开源、无需密钥的浏览器端 TTS 模型，替代系统破音语音：
  1. **Kokoro-82M（Apache-2.0）**：82M 参数，英文质量接近真人朗读者，浏览器端经 Transformers.js 跑 WebGPU/WASM；桌面 Chrome/Edge 效果最佳。
  2. **Piper TTS（语音 MIT / 代码 Apache）**：纯 WASM CPU 推理，无需 GPU，安卓 WebView / 手机 / 平板可跑，英文清晰自然。
  - **自动降级**：语音设置新增「英文语音引擎」下拉（自动 / Kokoro / Piper / 系统）。「自动」检测 WebGPU 可用则走 Kokoro、否则 Piper，再不行回退系统 / 云端语音；任一开源引擎加载或推理失败也会自动回退，不会哑火。中文朗读仍走系统 / 云端（避免多下载中文模型）。
  - 首次朗读英文自动从 CDN 拉取模型（Kokoro ~80MB / Piper ~60MB），之后 PWA 缓存可离线；设置页提供「立即下载语音模型」按钮预热。英文语速、质量等沿用既有「语音设置」。
  - 验证：新增 `test_v1034.js`（jsdom 12 断言全 PASS：引擎下拉与切换保存、回填、无模型回退系统、Kokoro / Piper 成功路径不走系统、中文段仍走系统、system 模式走系统、预热加载标记就绪）。

### v1.0.33（2026-09-29）
- **语音朗读优化（重点改善英文句子发音）。** 两层改进：
  1. **离线层（默认生效）：** 重写选音逻辑，强力优先系统里的「神经 / 在线 / 自然」高质量语音（如微软 Aria / Xiaoxiao、Google US/UK English）；`en-US` 请求可接受任意 `en-*` 高质量音；支持在「语音设置」里手动指定英文/中文语音，并新增英文/中文朗读语速滑块。英文长句按逗号/分号等从句分句朗读，弱引擎语调更自然；朗读改为顺序队列播放并规避 `cancel` 后首句被吞音。
  2. **云端层（可选·换更好的语音模型）：** 「语音设置」新增「使用云端高质量语音（英文）」开关，开启后英文走微软 Azure 神经 TTS（Aria / Jenny / Guy / Davis / Sara 等），全设备一致高质量；需自备 Azure 订阅密钥（仅存本机、带安全提示），失败自动回退本地语音。默认关闭。
  - 验证：新增 `_github_review/test_v1033.js`（jsdom 19 断言全 PASS：英文/中文优选神经语音、手动指定生效、长句分句、语速持久化、云端开关与配置显隐、云端失败回退本地）。

### v1.0.32（2026-09-16）
- **词语本整理增强（针对早期散词无规范集合、整理繁琐）。** 新增四项能力：
  1. **顶部搜索框**：实时按「词语文本 / 集合名」过滤，快速定位散落词语。
  2. **「未分类」筛选 tab**：一键只看 `collection` 为空的早期散词，配合批量移动集中归位。
  3. **集合树「展开全部 / 收起全部」**：集合层级变多时一键折叠，减少滚动疲劳。
  4. **批量移动浮层**：勾选多个词后点「📁 选集合」，弹出集合树（复用 `openCollEdit`）点目标集合即归位，支持新建集合与任意层级，免去反复下拉确认。原有下拉「移动」入口保留。
  - 验证：新增 `_github_review/test_v1032.js`（jsdom 22 断言全 PASS：搜索按词/集合名命中、未分类筛选只显空集合词、展开/收起全部、批量移动浮层归位、原有下拉移动与未分类筛选回归全绿）。

### v1.0.31（2026-09-15）
- **修复「检查全部题目」页修改某题后，被迫把该题后续所有题都重默一遍」。** 根因：`modifyReviewItem(i)` 仅把 `dictIdx` 设回第 i 题回到手写页，但手写页的「确定 / 提交并下一题 / 跳过」在 `dictIdx < length-1` 时会 `dictIdx++` 继续下一题，没有「只改这一题、改完回检查页」的退出机制，于是用户被一路推着答完 i 之后所有题。
- 修复：新增 `reviewModifyMode` 标志——从检查页「修改」单题进入时置 `true`；`submitAnswer` / `hwSubmit` / `skipWord` 在修改模式下交卷后直接 `reviewAllDictation()` 回检查页（不再 `dictIdx++` 推进后续题）；回到检查页 / 新默写会话 / 确认提交时清除该标志。其余题答案原封保留，不被重做。
  - 验证：新增 `test_v1031.js`（jsdom 17 断言全 PASS：修改单题后直接回检查页、dictIdx 不推进、后续题未被重做、检查页缩略图刷新、手写修改同样生效；正常答题流程推进与末题回检查页的回归全绿）。

### v1.0.30（2026-09-14）
- **修复「统计页『清除所有数据』清不掉普通词语」。** 根因：`clearAllData()` 误用 `words = words.filter(w => w.collection !== '错题')`，只删除了错题集合、把普通词语原样保留，与「清除所有数据」语义相反——用户点清除后普通词仍在、错题反而被删。现改为直接 `words = []` 清空全部（含错题集合），同时 `history` 练习历史、进行中的默写/手写会话（`dictList`/`hwDrafts` 等）一并重置，统计页与最近成绩立即刷新为空。
  - 验证：新增 `_github_review/test_v1030.js`（jsdom 断言：内存与 localStorage 词语全清、练习历史清空、普通词与错题集合均被清除、统计页数字归零、最近成绩显示空状态）。

### v1.0.29（2026-09-14）
- **修正答案显示时机（防孩子抄答案）。** 上一版 v1.0.28 在「检查全部题目」(提交前预览) 阶段内联并显示放大框正确答案，方向有误——该阶段孩子看到答案会直接抄写。现改为：
  - 「检查全部题目」阶段**不显示正确答案**：既不内联、点开手写缩略图放大框也只显示孩子自己的手写（不显示答案），孩子只能对照自己写的字。
  - 正确答案仅在**结果页（自检/批改，带「✓判对/✗判错」）**显示，供提交后核对。
  - `showReviewLightbox(arg, answer, showAnswer)` 新增第三参数 `showAnswer`：`false` 强制隐藏答案（检查全部题目页调用），`true`/缺省显示（结果页调用）。
  - 验证：新增 `_github_review/test_v1029.js`（jsdom 断言：检查页不内联答案、该页点缩略图放大框不显示答案、结果页点缩略图显示答案、item 缺失不崩溃）。

### v1.0.28（2026-09-14，已被 v1.0.29 修正）
- 曾尝试在「检查全部题目」阶段显示正确答案，但会让孩子抄答案，故在 v1.0.29 撤销。仅保留 `showReviewLightbox` 取答案的健壮性（优先传入值→`dictList[i].word`→`r.item.word`/`r.answer`）。

### v1.0.27（2026-09-14）
- **修复「重新默写时手写板串入上一会话草稿」。** 根因：手写草稿 `hwDrafts` 按会话内索引 `dictIdx` 缓存，但每次开启新默写会话 `dictIdx` 都会重置为 0，而 `hwDrafts` 是全局、跨会话不清空，导致新会话第一题把上一会话同一 `dictIdx` 的草稿绘回来。
  - 修复：在三个新会话起点（`startDictation`、`startWrongBookPractice`、`practiceWrongItem`）与「清除所有数据」(`clearAllData`) 中统一置 `hwDrafts = {}`；会话内「取消/返回重开同一题保留草稿」的行为不受影响（同一会话内 `dictIdx` 稳定）。
  - 验证：新增 `_github_review/test_v1027.js`（jsdom 全 PASS：首会话写字存草稿、重新默写后 `hwDrafts` 已空、新会话首题不再绘回旧草稿）。

### v1.0.26（2026-09-11）
- **手写答案「取消」按钮防误触 + 取消后保留手写内容。**
  - 取消按钮改为二次确认：首次点击变为「确认取消？」（红色高亮，3 秒后自动复位），再次点击才真正关闭，避免误点丢字。
  - 取消（以及提交）时把当前各手写画布内容暂存为草稿 `hwDrafts[dictIdx]`；重新打开同一题的手写弹窗时，`renderHwPage` 初始化画布后自动把草稿绘回，之前写的内容不丢失。
  - 验证：新增 `_github_review/test_v1026.js`（jsdom 全 PASS：取消二次确认、单次误点不写草稿也不关弹窗、取消/提交均写入草稿、重开按画布序号对齐恢复）。

### v1.0.25（2026-09-11）
- **修复「默写错题重复一次」并移除旧错题集。**
  - 根因：历史中间构建写入的错题副本若缺失 `_key`，`copyToWrongCollection` 仅靠 `_key` 去重会再建一条，导致 `words` 中存在重复 `collection='错题'` 条目；而 `getWrongItems()` 不过滤，默写错题会话里同一词出现两次。
  - 修复：`getWrongItems()` 按 `word|from|type` 去重（保留首条）；`copyToWrongCollection` 对缺 `_key` 的历史错题按 `word|from|type` 兜底匹配，杜绝新增重复；选"全部"集合默写时排除「错题」派生集合，避免与原始集合里的同一词重复。
  - 移除旧版独立 `dictation_wrong_book` 的迁移代码（自 v1.0.25 起不再支持旧格式错题数据）。
  - 验证：新增 `_github_review/test_v1025.js`（jsdom 全 PASS：重复错题副本去重、缺 _key 不重复写入、选"全部"不含错题副本）。

### v1.0.24（2026-09-11）
- **错题集重构为「错题」集合（彻底解决"错题集为空"）。** 按用户要求，错题不再存于独立数组，而是作为 `words` 里 `collection='错题'` 的词语，与正常集合同等地位：
  - 答错/跳过的题：自动复制进「错题」集合，并**保留原集合路径到 `from` 字段**（如 `三年级/上册/第1课`），错题集页面与结果页均显示"来源：…"，可知错题归属。
  - 默写「错题」集合时：答对自动**移出**（已掌握），答错/跳过**保留**并错误次数 +1。手写的错题仍需在结果页点「✗ 判错」才进（保持人工批改，不依赖联网 OCR）。
  - 「错题」集合会出现在左侧集合树里，可像普通集合一样直接选中"开始默写"；旧版独立的 `dictation_wrong_book` 数据在首次打开时自动迁移并入。
  - 验证：新增 `_github_review/test_v1024.js`（jsdom 全 PASS：答错复制进错题集合且 from 保留、去重不重复、默写错题答对移出 / 答错保留、手写判错才进、清空移除全部错题条目）；`test_v1023.js`/`test_en_hw.js`/`test_v1020.js`/`test_result_judge.js`/`test_en.js`/`test_wb_null.js`/`test_clear.js`/`test_syntax.js` 回归 PASS。

### v1.0.23（2026-09-11）
- **取消手写 OCR 与自动批改，回到纯人工批改。** 用户反馈 v1.0.22 手写提交后一直"识别中"（Tesseract.js 在离线/弱网环境卡住加载 worker）。`hwSubmit()` 删除对 `autoGradeHw()` 的调用与"识别中…"按钮状态，手写题提交后 `correct=null` 走结果页人工点「✓ 判对 / ✗ 判错」；`finishDictation()` 仅同步 `correct !== null` 的题。保留 `autoGradeHw`/`preprocessHwImage` 为死代码备用。

### v1.0.22（2026-09-11）
- **撤销 v1.0.21「手写题默认判错」——修复「提交后全部判错」的误伤。** v1.0.21 为让手写题进错题集，把 `correct === null` 的题在 `finishDictation()` 里一律判为错，但英文单词手写提交后 `correct` 本就是 `null`，导致**所有英文手写题被一刀切判错**。
  - 根因：应用早有 `autoGradeHw()`（Tesseract OCR，英文走 `eng` 语言、注释标注"英文可用"），但 `hwSubmit()` 从未调用它，手写题始终 `correct=null`，被 v1.0.21 的默认值强制判错。
  - 修复：`hwSubmit()` 对英文/英语句子手写题提交时**真正调用 OCR 自动判分**——高置信度（`matchScore >= 0.85`）自动判对（不进错题集），低置信度/识别失败保持 `null` 留"待批改"，结果页由用户点「✓ 判对 / ✗ 判错」确认；**绝不自动判错任何手写题**，写对的不再被误伤。中文手写 OCR 不准，仍走人工批改。
  - 提交按钮加"识别中…"状态（首题 OCR 加载 worker 稍慢属正常）。
  - 结果页对 `correct === null` 的题显示「? 待批改」+ OCR 识别文本与分值，便于人工核对。
  - 验证：新增 `_github_review/test_v1022.js`（jsdom：英文手写高置信度自动判对不进错题集、低置信度留待批改、中文手写不自动判错、文字题判分不受影响）ALL PASS；`test_syntax.js` 及 v1.0.21 全量回归 PASS。
  - 注意：OCR 需联网（Tesseract.js CDN）；离线时英文手写退化为"待批改"人工判，不会误判。

### v1.0.21（2026-09-10）
- **修复「手写/未批改题漏进错题集」——结果页未批改题默认判错。** 从截图复现发现：用户用英文单词手写板作答后，结果页显示红 ✗，但错题集仍空。根因是手写题提交后 `correct=null`，`finishDictation()` 原设计「只自动同步 `correct !== null` 的题」，手写题必须逐题点「判错」才进；且判错按钮点了之后没有视觉反馈（CSS 缺少 `.btn-danger-outline`），用户容易漏点或以为没生效。
  - `finishDictation()` 在渲染结果页前，先把所有 `correct === null` 且未跳过的题默认判为 `false`，随后统一同步到错题集；答对的文字题仍会自动移出，不会被误加。
  - 结果页继续保留「✓ 判对 / ✗ 判错」按钮，用户可事后把真正写对的题点「判对」移出错题集；重复点同一判定不再重复计数（`manualMark()` 加 `oldCorrect` 判断）。
  - 新增 `.btn-danger-outline` 样式，点「判错」后按钮变红，反馈明确；手写题结果页文案从「你的答案：（无）」改为「你的答案：见手写图」。
  - 验证：`_github_review/test_en_hw.js`（复现截图场景，未点判错即自动进 2 条）ALL PASS；`test_v1020.js`/`test_result_judge.js` 更新断言后全 PASS；`test_wb_null.js`/`test_clear.js`/`test_v1015.js`/`test_v1017.js`/`test_en.js`/`test_syntax.js` 回归 PASS。

### v1.0.20（2026-09-10）
- **修复「批改后错题集仍为空」——结果页批改按钮对所有题型可见。** 之前结果页的「✓ 判对 / ✗ 判错」按钮只在手写/课文题（`correct === null`）时显示，文字题自动判分后不显示按钮，用户误以为"无法批改"；且旧版缓存下手写题的批改写入路径也未生效。现改为**结果页对每一题都显示判对/判错按钮**：
  - 任意题点「✗ 判错」即调用 `syncWrongBookItem()` 立即加入错题集（答对的题点判错也会强制加入）；点「✓ 判对」则从错题集移出。每次判定经 `saveData()` 持久化到 `localStorage`，打开错题集页面即时渲染。
  - 文字题/跳过题仍按原逻辑在 `finishDictation()` 确认提交后自动同步（答对移出、答错/跳过加入），与手动批改互不冲突。
  - 验证：`_github_review/test_v1020.js`（jsdom 端到端真实点击，全 PASS：所有题型按钮显示、文字题原判对点判错强制加入、原判错点判对移出、未判定题点判错加入、localStorage 持久化、错题集页面正确渲染）；`test_result_judge.js`（按钮数断言更新为每题 2 个）同步 PASS。

### v1.0.19（2026-09-10）
- **修复：结果页手动批改后才写入错题集。** 上一版在「检查全部题目」页直接加判定，打断了连续答题流程。现回退到 v1.0.18 的连续答题 + 检查页结构：
  - 文字题、跳过题仍按原逻辑在 `finishDictation()` 确认提交后自动同步错题集（答对移出、答错/跳过加入）。
  - 手写题（`correct === null`）不再被自动加入错题集，而是留在结果页（详细结果）等待用户逐题点「✓ 判对 / ✗ 判错」；每点一次即时调用 `syncWrongBookItem()` 更新错题集并重新渲染结果页。
  - 新增 `renderResultPage()` 专门负责渲染结果页，避免 `manualMark()` 重复写入历史记录。
  - 验证：`_github_review/test_result_judge.js`（jsdom，ALL PASS：结果页判对移出错题、判错加入错题、跳过题自动加入、未批改手写题不提前加入、重复提交不重复计数），v1.0.15/16/17/18 回归套件全部 PASS。

### v1.0.18（2026-09-10）
- **修复：默写错题未进入错题集。** 根因：`finishDictation` 在渲染成绩页与更新错题集前，对 `dictResults` 中的 `null`（未作答题目）直接读 `r.correct` 抛错，导致函数中断、**错题集更新逻辑整段未执行**——只要本次默写存在任意一道未作答的题（例如空着没填、或用「检查/修改」后留空），所有错题都不会写入错题集。
  - 成绩统计 `filter`、成绩页渲染 `map`、错题集更新 `forEach` 三处均加 `null` 防护；未作答的题不再计入成绩、不在成绩页崩溃、也不产生空错题。
  - `manualMark` 同样加 `dictResults[idx]` 非空判断。
  - 回归：新增 `test_wb_null.js` / `test_wb_review_null.js`（含「留空一题仍正确写入错题」端到端），旧套件 v1.0.15/16/17 全部 PASS。

### v1.0.17（2026-09-10）
- ✨ **提交前「检查全部题目」**：所有题目答完后不再直接出结果，而是先进入检查页，逐题列出答案（文本/手写缩略图，未答显「未填写」、跳过显「已跳过」），每题可点「修改」返回重做；底部「确认提交」出结果、「继续答题」返回。答题页新增「检查」按钮，可随时查看全部进度。
- ✨ **橡皮大小可调**：手写板与抄写练习的橡皮擦范围此前固定偏小。现新增橡皮大小滑块（6–48，默认 10，画布内按 2× 换算），开启橡皮时显示、关闭时隐藏；清除时一并复位。手写擦除 `lineWidth = 橡皮大小×2`，抄写擦除同步生效。
- 验证：`_github_review/test_v1017.js`（jsdom，26 项断言 ALL PASS：检查页出现/逐题修改回填/确认提交/中途检查未填写、橡皮控件开关与大小联动）；`test_v1015.js`、`test_clear.js` 回归无破坏。

### v1.0.16（2026-09-09）
- 🐛 **修复「清除所有数据」后默写页残留原数据**：原 `clearAllData()` 只清空 `words`/`history` 并重渲染词库与统计，未重置进行中的默写会话（`dictList`/`dictResults`/`dictIdx`），也未刷新默写页的集合选择器（`updateCollectionList`），且漏清错题集 `wrongBook`。
  - 现 `clearAllData()` 一并清空 `wrongBook` 并 `saveData()`；重置 `dictList`/`dictResults`/`dictIdx`/`dictStartTime`/`hwRestoreImg`，若正停留在默写/练习页则退回默写设置页；重渲染词库、统计、**默写集合列表**、错题集。
  - `switchPage('dictation')` 进入默写页时额外调用 `updateCollectionList()`，确保集合选择器始终按当前 `words` 重新渲染，杜绝任何残留。
  - 验证：`_github_review/test_clear.js`（jsdom，17 项断言 ALL PASS）；`test_v1015.js` 回归无破坏。

### v1.0.15（2026-09-09）
- **默写可返回上一题修改**：默写答题页新增「← 上一题」按钮（仅非第一题时显示）。点击后保存当前进度并返回上一题，已填写的答案/已手写内容自动回填；回到该题修改后「确定」即原地覆盖（不再追加重复结果），可一路前进回到原处。课文手写题返回时，手写板会显示「上次手写」参考图，可参考后重新书写覆盖。
- **批改放大时同步显示正确答案**：结果页/批改页点击手写缩略图全屏放大时，lightbox 内新增「正确答案（供批改参考）」面板，自动显示该题对应的原文（课文按段落原样展示），批改课文无需再来回对照，放大即可一眼比对。

### v1.0.14（2026-09-09）
- **手写板「清除」二次确认**：默写时手写板的「清除」按钮改为二次点击确认——首次点击按钮变红显示「确认清除？」，3 秒内再次点击才真正擦除刚写的内容，超时自动恢复，避免误点丢失手写答案。
- **课文默写手写区按段落分页**：课文默写时手写板不再用单个受限区域，而是按 `\n` 将课文拆成多页（每页一个手写区、高度按段落长度自适应），手写板底部出现「← 上一页 / 下一页 →」翻页控件；提交时所有页纵向合并为一张长图（批改时不再被压扁看不清）。
- **批改手写缩略图点击放大**：结果页与批改页的手写小图均可点击，弹出全屏 lightbox 查看大图，再次点击/关闭按钮退出。
- **新增「错题集」**：底部导航新增「错题集」页。每次正式默写结束后，结果会**自动更新**错题集——答错或跳过的词自动加入（记录错次/时间），答对的词自动移除；错题集页可查看全部错题、单条「练习」（进入手写订正）或「已掌握」（移出），也支持「开始错题练习」整体强化与「清空错题集」。

### v1.0.13（2026-09-09）
- **修复「新建集合」弹窗不在最上层**：新建/编辑集合弹窗 `coll-edit-overlay` 复用 `modal-overlay`（z-index:200），在「📷 拍照添加」的手写板弹窗（z-index:300）里点击「新建集合」时会被手写板遮住。现已给该弹窗独立设置 `z-index:400`，高于所有其它图层（头部/底栏 100、批量条 150、普通弹窗 200、手写板 300），无论在哪一层弹窗中触发都显示在最顶层。

### v1.0.12（2026-09-09）
- **集合管理增强**：① 每个集合标题栏右侧新增「✏️ 重命名」「🗑️ 删除」按钮——删除会连同其全部子集合与词语一起删除（带二次确认）；重命名通过「新建/编辑集合」弹窗改路径前缀，并同步更新该集合及子树下所有词语的归属路径。② 每条词语/课文项新增「✏️ 修改」按钮，弹窗预填原内容（类型、所属集合、词语或课文标题+正文），保存即原地替换；修改时隐藏批量输入框，课文类型自动切换正文编辑区。
- **顺手修了潜在报错**：`deleteCollection`/导入/别处调用了未定义的 `updateStats()`，统一改为已存在的 `renderStats()`，避免控制台抛 ReferenceError。

### v1.0.11（2026-09-09）
- **修复「词语本不显示集合和词语」**：`renderWordList` 内的 `countItems` 递归统计子树词数时写错——只统计子节点的 `.children` 而漏算了每个中间节点自身的直接词语，导致「若某集合分组的词只加在叶子层（如 `三年级/上册/第1课`）」时，中间节点 `三年级`/`上册` 被算成 0 项，`if (totalItems === 0) return;` 直接整组跳过不渲染，词语全部消失。现已改为正确遍历 `n.children` 汇总子树全部词数，多级集合正常显示。

### v1.0.10（2026-09-08）
- **修复「修改集合」编辑多级集合时的路径错乱**：v1.0.9 的 `openCollEdit` 在传入的上级集合（如 `三年级/上册`）未单独存在于下拉项时，会被重置为顶层、导致「完整路径」预览错拼成 `/第1课`。现改为：上级在列表里直接选中；非空但不在列表里则自动切到「＋ 新建上级集合…」并回填该路径到上级输入框；空则为顶层。预览/确认均正确拼出 `三年级/上册/第1课`。

### v1.0.9（2026-09-08）
- **修复「新建集合」找不到集合名输入框**：重排「新建/编辑集合」弹窗——把「名称」输入框提到第一位并显式加边框/聚焦样式、增加非空校验（确定时若未填名称会提示）；「上级集合」改为可选、放第二位。原「＋ 新建上级集合…」不再弹原生 `prompt()`（手机端易丢失焦点），改为在弹窗内就地展开一个上级路径输入框，路径实时拼入「完整路径」预览。添加词语 / 批量移动 / 修改集合三处入口均生效。

### v1.0.8（2026-09-08）
- **修复「新建集合」无法新建子集合**：在「新建/编辑集合」弹窗的「上级集合」下拉框末尾新增「＋ 新建上级集合…」选项。选中后输入新的上级路径（支持 `/` 分隔多级，如 `三年级/上册`），即可一次性创建任意深度的子集合（如 `三年级/上册/第1课`），不再受限于只能选已有集合作父级。

### v1.0.7（2026-09-08）
- **合集创建不再需要手输 `/`**：新增「新建/编辑集合」弹窗，用「上级集合」下拉框选择父级（列出所有现有集合）+「名称」输入叶子名，实时预览完整路径。添加词语、批量移动、修改集合三处入口统一改用此弹窗，知识层级（如 `三年级/上册/第1课`）照常保留，只是不再靠手敲斜杠。

### v1.0.6（2026-09-08）
- **UI 整体美化**：统一设计语言，采用更柔和的圆角、分层阴影与蓝→浅蓝渐变主色；中文字体栈优化（PingFang SC / 微软雅黑）。
- 头部与底部导航改为圆角渐变 + 激活态指示条；按钮改为胶囊形并加渐变与按压反馈。
- 卡片、词语条目、集合分组、统计卡片（四色渐变）、弹窗（毛玻璃背景 + 弹出动效）、空状态、手写/批改面板等全面提升质感。
- 新增页面/弹窗淡入与上浮动效（尊重 `prefers-reduced-motion`），输入框聚焦光环。

### v1.0.5（2026-09-08）
- **课文默写输入框改进**：默写答案框由单行 `input` 改为可自动增高、超长可滚动的 `textarea`；课文默写时左对齐、最高约 440px，长课文不再写不下。
- **批改答案预览放大**：核对页「正确答案」对课文内容采用浅黄底卡片、可滚动（最高 360px）、保留换行，内容多时清晰可读；详细结果列表中的题目与答案也支持换行显示。

### v1.0.4（2026-09-04）
- **集合管理**：移除默认「未分类」集合。空词库不再自动生成该集合；未指定集合的词不再写入占位值「未分类」，仅作为列表页显示分组（`📋 未分类`）承载无集合词。旧数据加载时自动将 `未分类` 还原为空集合。
- **导入修复**：导入词库后同步内存 `words` 数组并即时刷新列表（此前仅写 localStorage，需手动刷新页面才生效）；导入时兼容还原旧「未分类」占位值。

### v1.0.3（2026-09-04）
- 整理为正式项目：重写 README、统一版本号、补全 package.json 元数据。
- 语音朗读优化：按语言分句朗读（中文夹英文不再带中文腔）、优选高质量 voice 并缓存。

### v1.0.2 及更早
- 初始版本：普通默写、错题订正、抄写练习、手写板、OCR 批改、集合层级管理、词库导入导出、PWA 与 Capacitor Android 打包。

## 🗺️ 后续规划
- 内置常用教材词库（如人教版语文、外研社英语），开箱即用
- 复习计划（FSRS / 艾宾浩斯遗忘曲线）自动安排薄弱词
- 离线语音包 / 本地 OCR，断网可用
- 词库云端同步

## 📄 License
ISC

## 🙏 致谢
- [Capacitor](https://capacitorjs.com/) — 跨平台原生运行时
- [Tesseract.js](https://tesseract.projectnaptha.com/) — 手写识别/OCR
- [jsDelivr](https://www.jsdelivr.com/) — 前端 CDN

## 🎙️ 语音引擎现状（v1.0.48）
- **默认引擎**：系统语音（浏览器 `speechSynthesis`，异步播放、不占主线程，瞬时零卡顿）。
- **中文离线**：可选 **Sherpa-ONNX**（matcha-icefall-zh-baker，Web Worker 后台推理，不卡界面；模型约 140MB，仅首次下载并缓存）。在「语音」页选「Sherpa 离线」后，首次朗读自动加载。
- **英文离线**：可选 **Piper**（lessac 已内置 / libritts 更耐听，首次朗读自动从 CDN 下载）。
- **英文云端**：可选 **微软 Azure 神经 TTS**（需自备订阅密钥，仅存本机）。
- **独立「语音」页**：底部导航新增「语音」入口，中英文引擎、语速、系统音色、离线模型下载集中设置。
- **加载提示条**：离线引擎（Sherpa / Piper）下载/初始化时，页面顶部出现非阻塞进度条与动画，明确告知「正在加载」，避免误以为页面卡死。
- **已彻底移除 Kokoro**（89MB 模型 + 主线程 wasm 推理 + 开屏预载，是「一打开就卡好久、使用中卡死」的根因）。
- **预加载优化（消除首词延迟）**：一旦在「语音」页选定离线引擎，应用启动即后台预载该引擎（仅首次，中文约 140MB / 英文约 78MB），之后朗读即时；切换引擎时也会立即预热。中文 matcha 已是 sherpa-onnx 中最轻量档（VITS 中文模型普遍 115MB+，无更小可替），故以预加载而非换模型来解决延迟。
- **安卓 APK 走原生系统 TTS**：APK 内 `MainActivity` 通过 `@JavascriptInterface` 暴露 `AndroidTTS` 桥，网页检测到后直接用系统 `TextToSpeech`（中文/英文即时、零模型、零卡顿）；离线神经网络模型不入 APK（否则约 330MB，WebView 装不下也跑不动）。

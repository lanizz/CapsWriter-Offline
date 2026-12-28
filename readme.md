# CapsWriter-Offline

![demo](assets/demo.png)

> **按一下右 Alt 开始说话，再按一下结束，识别结果自动填入当前输入框。**

**CapsWriter-Offline** 是一个专为 Windows 打造的**完全离线**语音输入工具。

## Windows 一键安装

**[下载安装包（Windows 10/11 x64，约 1.5 GB）](https://github.com/lanizz/CapsWriter-Offline/releases/download/v2.6.3/CapsWriter-Offline-2.6.3-Setup-x64.exe)** · [不含模型的轻量安装包](https://github.com/lanizz/CapsWriter-Offline/releases/download/v2.6.3/CapsWriter-Offline-2.6.3-Setup-Lite-x64.exe) · [下载完整版 ZIP](https://github.com/lanizz/CapsWriter-Offline/releases/download/v2.6.3/CapsWriter-Offline-2.6.3-win-x64.zip) · [全部版本](https://github.com/lanizz/CapsWriter-Offline/releases)

安装包已包含客户端、识别服务端、Qwen3-ASR 1.7B 量化模型和推理运行库。语音输入无需安装 Python，也无需再下载模型。请预留至少 6 GB 可用空间。

1. 首次安装前，退出旧版的客户端和服务端。如果以前手动设置了开机启动，请先关闭旧版自启，避免重复录音或占用端口。
2. 双击文件名以 `Setup-x64.exe` 结尾的安装包，确认 Windows 管理员权限提示，点击 **Install（安装）**。
3. 安装完成后点击 **Launch（启动）**，或从桌面打开 **CapsWriter 语音输入**。首次加载模型需要一点时间，等客户端提示连接成功再说话。

服务端随 Windows 开机自动运行，客户端在你登录桌面后自动启动。**安装版无需再双击服务端**。先在记事本里试一句「今天下午三点开会」，用下表中的快捷键结束录音。

轻量安装包不含语音模型，安装后暂时无法识别。需要另外下载 Qwen3-ASR 模型，并解压到安装目录下 `models\Qwen3-ASR\Qwen3-ASR-1.7B`；再到 Windows「服务」中启动 **CapsWriter Offline ASR**，并将启动类型设为“自动”。模型下载地址和目录结构见[模型说明](docs/模型下载的若干问题.md)。轻量版客户端会在登录时启动，服务需在模型准备完成后手动启动。完整版和轻量版不要同时安装；要切换版本，请先卸载当前版本。

## 默认快捷键

| 快捷键 | 怎么用 |
| --- | --- |
| **右 Alt** | 按一下开始，松手说话，再按一下停止并识别。结果自动输入当前光标位置。 |
| 鼠标侧键 `X2` | 按住说话，松开停止并识别。 |
| Caps Lock | 仍用于切换大小写。 |

麦克风只在录音期间打开，结束或取消录音后立即关闭；空闲和识别期间不会占用麦克风。录音时请保持目标输入框处于选中状态。切换输入框后，文字会输入识别完成时有焦点的位置。

## 🎙️ 录音与识别提示

先把光标放在输入框里。按一下右 `Alt` 后就可以松手说话，再按一下右 `Alt` 停止录音并开始识别。屏幕底部中央的悬浮窗会在收到最终结果后自动消失。

| 第一次按右 Alt · 正在录音 | 第二次按右 Alt · 正在识别 |
| :---: | :---: |
| ![录音时，蓝绿色波形随麦克风音量起伏](assets/voice-recording.png) | ![识别时，紫色圆点依次跳动](assets/voice-recognizing.png) |
| 蓝绿色波形随音量起伏。 | 紫色圆点依次跳动，等待识别结果。 |

## 免安装版

下载上方的完整版 ZIP，解压到有写入权限的目录，先运行 `start_server.exe`，再运行 `start_client.exe`。两个程序都要保持运行。便携版不注册系统服务，也不设置开机启动。需要转录其他音视频格式时，可另外安装 [FFmpeg](https://ffmpeg.org/download.html)。

## 配置、服务与卸载

- **修改快捷键**：安装版按 `Win + R`，输入 `%LOCALAPPDATA%\CapsWriter-Offline`，打开 `config_client.py`，找到 `shortcuts`。右 Alt 对应 `key = 'alt_gr'`，`hold_mode = False` 表示按两次切换。保存后退出并重启客户端。便携版直接修改解压目录中的同名文件。
- **检查服务**：按 `Win + R`，输入 `services.msc`，找到 **CapsWriter Offline ASR**。服务以 LocalService 身份运行，默认只监听 `127.0.0.1:6016`。如连接失败，请先退出占用该端口的旧服务端，再启动此服务。
- **开机启动**：在 Windows「设置 → 应用 → 启动」中可以开关客户端自启。服务端在「服务」中单独管理。录音热键和悬浮窗需要登录后的客户端。
- **升级与卸载**：先从托盘退出客户端，再在 Windows「已安装的应用」里卸载 CapsWriter Offline。卸载会移除服务、快捷方式和自启项，保留个人配置、录音和日记。便携版用户请先备份旧配置、日记和热词，避免直接覆盖新版的右 Alt 设置。
- **可选 LLM**：默认不启用在线角色。使用 DeepSeek 角色时，可在用户环境变量中设置 `DEEPSEEK_API_KEY`，再启用对应角色。

## ✨ 核心特性

-   **语音输入**：单击右 `Alt` 开始或停止录音。也可以按住鼠标侧键说话，松开结束。
-   **文件转录**：音视频文件往客户端 exe 一丢，字幕 (`.srt`)、文本 (`.txt`)、时间戳 (`.json`) 统统都有。
-   **数字 ITN**：自动将「十五六个」转为「15~16个」，支持各种复杂数字格式。
-   **热词替换**：在 `hot.txt` 记下偏僻词，通过音素模糊匹配，相似度大于阈值则强制替换。
-   **正则替换**：在 `hot-rule.txt` 用正则或简单等号规则，精准强制替换。
-   **LLM 角色**：预置了润色、小助理等角色，当识别结果的开头匹配任一角色名字时，将交由该角色处理。
-   **托盘菜单**：右键托盘图标即可添加热词、复制结果、清除LLM记忆。
-   **C/S 架构**：服务端与客户端分离，虽然 Win7 老电脑跑不了服务端模型，但最少能用客户端输入。
-   **日记归档**：按日期保存你的每一句语音及其识别结果。
-   **录音保存**：所有语音均保存为本地音频文件，隐私安全，永不丢失。

**CapsWriter-Offline** 的精髓在于：**完全离线**（不受网络限制）、**响应极快**、**高准确率** 且 **高度自定义**。我追求的是一种「如臂使指」的流畅感，让它成为一个专属的一体化输入利器。无需安装，一个U盘就能带走，随插随用，保密电脑也能用。

以下为支持的模型：

| 引擎名 | 准确性 | 速度 | 格式 | 显卡加速 |
|------|-------|------|------|---------|
| Paraformer | ★★★☆☆ | ★★★★★ | ONNX | ❌ |
| SenseVoice-Small | ★★★☆☆ | ★★★★★ | ONNX | ✅ |
| Fun-ASR-Nano | ★★★★☆ | ★★★★☆ | ONNX + GGUF | ✅ |
| Qwen3-ASR | ★★★★★ | ★★★☆☆ | ONNX + GGUF | ✅ |


性能参考（20s 音频转录延迟）：

| 模型 | CPU U9-285H | GPU RTX5050 |
|------|------------|------------|
| Paraformer | 0.6s | - |
| SenseVoice-Small | 0.6s | 0.15s |
| Fun-ASR-Nano | 2.0s | 0.5s |
| Qwen3-ASR-1.7B | 4.0s | 1.0s |

详细功能说明请参考 [`docs/`](docs/) 目录：
- [环境依赖安装说明](docs/环境依赖安装说明.md) — VC++ 运行库、FFmpeg 安装
- [热词功能如何使用](docs/热词功能如何使用.md) — 热词替换、规则替换、自定义短语
- [角色功能如何使用](docs/角色功能如何使用.md) — LLM 角色配置、输出模式、创建新角色
- [识别语言如何配置](docs/识别语言如何配置.md) — 各引擎语言支持范围与配置方法
- [文件转录功能如何使用](docs/文件转录功能如何使用.md) — 拖拽转字幕、时间戳对齐
- [显卡加速的若干问题](docs/显卡加速的若干问题.md) — DirectML、Vulkan 加速配置
- [模型下载的若干问题](docs/模型下载的若干问题.md) — 引擎选择、模型下载、目录结构
- [常见问题](docs/常见问题.md) — FAQ
- [更新日志](docs/CHANGELOG.md) 


## 💻 平台支持

目前**仅能保证在 Windows 10/11 (64位) 下完美运行**。

- **Linux**：暂无环境进行测试和打包，无法保证兼容性。
- **MacOS**：由于底层的 `keyboard` 库已放弃支持 MacOS，且系统限制极多，暂时无法支持。

[LazyTyper](https://lazytyper.com/) 和 [闪电说](https://shandianshuo.cn/) 也是很优秀的作品，都有离线引擎，都支持 Windows Linux 与 MacOS，并都有漂亮的图形化页面，推荐使用。

CapsWriter 的特别之处在于追求：

- 无感输入
- 完全离线，不受网络约束
- 低延迟，尽量做到硬件极限的最快速度
- 高度自定义的热词系统


## 🛠️ 常见问题


**Q: 为什么按了没反应？**  
A: 请确认 `start_client.exe` 的黑窗口还在运行。若想在管理员权限运行的程序中输入，也需以管理员权限运行客户端。

**Q: 为什么识别结果没字？**  
A: 到 `年/月/assets` 文件夹中检查录音文件，看是不是没有录到音；听听录音效果，是不是麦克风太差，建议使用桌面 USB 麦克风；检查麦克风权限。

**Q: 想要隐藏黑窗口？**  
A: 点击托盘菜单即可隐藏黑窗口。

**Q: 如何开机启动？**

A: 安装版已自动配置。便携版可将服务端和客户端的快捷方式放入 `shell:startup`。

更多问题请参阅 [docs/常见问题.md](docs/常见问题.md)。

## 🚀 我的其他优质项目推荐

| 项目名称 | 说明 | 体验地址 |
| :--- | :--- | :--- |
| [**IME_Indicator**](https://github.com/HaujetZhao/IME_Indicator) | Windows 输入法中英状态指示器 | [下载即用](https://github.com/HaujetZhao/IME_Indicator/releases/latest/download/IME-Indicator.exe) |
| [**Rust-Tray**](https://github.com/HaujetZhao/Rust-Tray) | 将控制台最小化到托盘图标的工具 | [下载即用](https://github.com/HaujetZhao/Rust-Tray/releases/latest/download/Tray.exe) |
| [**Gallery-Viewer**](https://github.com/HaujetZhao/Gallery-Viewer-HTML) | 网页端图库查看器，纯 HTML 实现 | [点击即用](https://haujetzhao.github.io/Gallery-Viewer-HTML/) |
| [**全景图片查看器**](https://github.com/HaujetZhao/Panorama-Viewer-HTML) | 单个网页实现全景照片、视频查看 | [点击即用](https://haujetzhao.github.io/Panorama-Viewer-HTML/) |
| [**图标生成器**](https://github.com/HaujetZhao/Font-Awesome-Icon-Generator-HTML) | 使用 Font-Awesome 生成网站 Icon | [点击即用](https://haujetzhao.github.io/Font-Awesome-Icon-Generator-HTML/) |
| [**五笔编码反查**](https://github.com/HaujetZhao/wubi86-revert-query) | 86 五笔编码在线反查 | [点击即用](https://haujetzhao.github.io/wubi86-revert-query/) |
| [**快捷键映射图**](https://github.com/HaujetZhao/ShortcutMapper_Chinese) | 可视化、交互式的快捷键映射图 (中文版) | [点击即用](https://haujetzhao.github.io/ShortcutMapper_Chinese/) |

## ❤️ 致谢

本项目基于以下优秀的开源项目：

-   [Sherpa-ONNX](https://github.com/k2-fsa/sherpa-onnx)
-   [FunASR](https://github.com/alibaba-damo-academy/FunASR)

感谢 Google Antigravity、Anthropic Claude、GLM、DeepSeek，如果不是这些编程助手，许多功能（例如基于音素的热词检索算法）我是无力实现的。

特别感谢那些慷慨解囊的捐助者，你们的捐助让我用在了购买这些优质的 AI 编程助手服务，并最终将这些成果反馈到了软件的更新里。


如果觉得好用，欢迎点个 Star 或者打赏支持：


![sponsor](assets/sponsor.jpg)	

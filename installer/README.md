# Windows x64 整合版构建

在干净的 Windows x64 检出目录里操作。使用 Python 3.12、PyInstaller 6 和 WiX Toolset 3.14.1 的 binaries 压缩包。构建目录至少预留 12 GB。服务端和客户端使用同一套依赖。

1. 新建虚拟环境，运行 `python -m pip install -r requirements-client.txt -r requirements-server.txt`。普通话输入使用默认的 Qwen3-ASR 识别引擎。
2. 在项目根目录运行 `python -m PyInstaller --noconfirm build.spec`。项目代码从 Git 跟踪的文件列表复制，添加新模块后须先纳入版本控制。务必检查角色、热词和配置中没有个人数据、密钥或调试端口。
3. 将以下资源添加到 `dist\CapsWriter-Offline`。
   - 从 [模型发布页](https://github.com/HaujetZhao/CapsWriter-Offline/releases/tag/models) 获取 Qwen3-ASR 1.7B Q4_K。将两个 ONNX 编码器和一个 GGUF 解码器放入 `config_server.py` 中 `ModelPaths` 指定的目录。使用 [原始模型](https://huggingface.co/Qwen/Qwen3-ASR-1.7B) 的 Apache 2.0 许可，保留模型转换来源说明。
   - 按 `core/server/engines/llama/bin` 下说明下载匹配的 llama.cpp Windows Vulkan x64 二进制，核对上游 SHA-256。将 `llama.dll`、`ggml.dll`、`ggml-base.dll`、`ggml-cpu-*.dll` 和 OpenMP 运行库放进包内同名目录。语音服务可用 CPU 运行。
   - 将模型、llama.cpp、OpenMP 及依赖许可放在 `licenses` 中。检查文件夹中没有日志、个人音频、缓存或链接，便携版不含 `installed.flag`。
4. 将完整目录压缩成 ZIP。运行 `python installer/build.py dist\CapsWriter-Offline --wix C:\Tools\wix314` 生成带模型的一键安装 EXE；添加 `--no-model` 可生成不含模型的轻量安装 EXE。两种安装包的界面使用 `zh-CN.wxl` 简体中文资源。程序目录和模型合计不能超过 WiX 3 单文件封装限制；发布前核对每个附件小于 2 GiB。
5. 在隔离环境验证安装、服务启动和停止、右 Alt 单击两次、客户端连接、识别、卸载和用户数据保留。使用 `Get-FileHash` 核对发布附件。

安装标记 `installed.flag` 由 MSI 单独提供。Windows 服务运行在独立会话中，不能直接注册用户桌面的热键。因此完整安装版由 SCM 自动启动识别服务，用户登录时由 Windows Run 项启动交互客户端。轻量版不启动服务；用户准备模型后需在服务管理器中启动服务并将启动类型改为自动。卸载时保留用户配置和私人日记。

# M5Stack 插件

[English](../README.md) · [下载 1.1.0 候选包](../packages/m5stack-1.1.0.zip?raw=true) · [校验值](../packages/SHA256SUMS.txt)

插件汇集硬件文档检索、开发答疑、UIFlow2 编程和屏幕设计，以及 M5Burner 公开固件查询和浏览器虚拟设备测试。当前为目录提交候选版本，尚未在 OpenAI 插件目录发布。

在克隆后的仓库根目录运行以下命令，使用支持插件的 Codex CLI 试装。

```sh
codex plugin marketplace add .
codex plugin add m5stack@m5stack-dev
codex plugin list --marketplace m5stack-dev
```

安装后新建对话，尝试“查一下 CoreS3 Port A 的 SDA 和 SCL 引脚，并给出依据”或“用 UIFlow2 为 CoreS3 设计一个显示温湿度的仪表盘，使用模拟数据”。

文档检索和 FAE 问答可能记录查询内容。请移除凭据和个人信息，反馈经用户同意后才提交人工评估。自动查询公开固件需要 Python 3.10+、Playwright 和 Chrome 或 Chromium，也可在 [M5Burner](https://burner.m5stack.com/firmwares) 核对型号与版本。查询工具不执行烧录。

试试“在网页模拟器运行 CoreS3 的 LVGL + PIR 示例，点一下按钮，再模拟有人经过，给我前后画面”。[浏览器模拟器 Skill](../plugins/m5stack/skills/m5stack-browser-simulator/SKILL.md) 使用 [GitHub Pages 工作台](https://m5agent.github.io/m5stack-esp-emulator/?engine=qemu-wasm&device=cores3&autostart=0)。在桌面 Chromium 里先选准设备和浏览器本地运行模式，待页面重载完成后再选完整合并的 BIN。公开网页可以读取所选文件，请使用适合该站点的镜像。客户端无法操作浏览器时可按指引手动验证。虚拟运行结果仅适用于受测镜像和运行环境。

使用 `python3 -B scripts/build.py --check` 比对源码和归档。执行 `python3 -B scripts/build.py` 生成目录提交 ZIP。上传时选用 [packages](../packages) 中的插件包，GitHub 自动生成的源码归档还包含仓库维护文件。

[提审说明](submission.md) · [验收和录屏用例](review-cases.md) · [固件查询说明](../plugins/m5stack/skills/m5stack-firmware-query/SKILL.md)

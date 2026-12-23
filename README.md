# M5Stack for Codex

[简体中文](docs/README.zh-CN.md) · [Download the 1.1.0 candidate](packages/m5stack-1.1.0.zip?raw=true) · [SHA-256](packages/SHA256SUMS.txt)

Check the wiring for a sensor, compare boards, write UIFlow2 MicroPython, find public firmware and test compatible images in a browser. This repository contains a release candidate for the OpenAI plugin directory. Directory review and publication are pending.

## Try it locally

From a checkout of this repository, run the following commands with a Codex CLI that supports plugins.

```sh
codex plugin marketplace add .
codex plugin add m5stack@m5stack-dev
codex plugin list --marketplace m5stack-dev
```

Start a new session and try one of these prompts.

| Skill | Example |
| --- | --- |
| [M5Stack Assistant](plugins/m5stack/skills/m5stack-assistant/SKILL.md) | Which GPIOs does Port A use for I2C on CoreS3? Cite the pin map. |
| [UIFlow2 Coder](plugins/m5stack/skills/uiflow2-coder/SKILL.md) | Write a minimal UIFlow2 MicroPython example to draw Hello on CoreS3. |
| [UIFlow2 UI Designer](plugins/m5stack/skills/uiflow2-ui-designer/SKILL.md) | Design a CoreS3 dashboard with two simulated readings. Check the layout. |
| [Firmware Query](plugins/m5stack/skills/m5stack-firmware-query/SKILL.md) | Find the current public UIFlow2 version for CoreS3 and check its version history. |
| [Browser Simulator](plugins/m5stack/skills/m5stack-browser-simulator/SKILL.md) | Run the CoreS3 LVGL + PIR demo in the browser. Check the counter after a touch and show the motion response. |

The [remote MCP](plugins/m5stack/.mcp.json) supports documentation search, engineering answers and feedback for human review. Queries and questions may be logged. Omit secrets and personal information. Send feedback only after the user approves the report.

Automated firmware queries require Python 3.10+, Playwright and Chrome or Chromium. See the [setup instructions](plugins/m5stack/skills/m5stack-firmware-query/SKILL.md#setup-and-availability) or check [M5Burner](https://burner.m5stack.com/firmwares) in a browser. The helper reads public catalog data and leaves device firmware unchanged.

Open the [CoreS3 simulator](https://m5agent.github.io/m5stack-esp-emulator/?engine=qemu-wasm&device=cores3&autostart=0) in desktop Chromium. Choose the exact board and the browser-local runtime before selecting a compatible merged BIN. The public page can read the file you select. Use an image suitable for that site. If the client lacks browser control, follow the manual steps and treat execution as unverified. Virtual results cover the tested image and runtime only.

## Verify the candidate

```sh
python3 -B scripts/build.py --check
python3 -B plugins/m5stack/skills/m5stack-firmware-query/scripts/test_m5stack_firmware_query.py
```

Run `python3 -B scripts/build.py` to produce a ZIP in `dist/`. The build uses the Python standard library. Use Python 3.12 for the reference build. The check compares every file and its executable bit with the archived package and verifies the archived SHA-256. ZIP compression can vary across environments.

The [submission checklist](docs/submission.md) covers manual tests, privacy disclosures, known display issues and recording the [review cases](docs/review-cases.md). For directory submission, use the plugin ZIP in [packages](packages), which includes the manifest and the MCP configuration.

[License](LICENSE) · [Third-party notices](plugins/m5stack/THIRD_PARTY_NOTICES.md) · [Support](https://m5stack.com/contact)

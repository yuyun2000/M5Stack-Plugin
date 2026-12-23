---
name: m5stack-browser-simulator
description: Test a merged M5Stack firmware BIN, run a UIFlow2 example or check a virtual device screenshot, touch or PIR response in the GitHub Pages browser simulator. Use for virtual boot and display checks. Route catalog-only requests to m5stack-firmware-query.
---

# M5Stack Browser Simulator

Reply in the user's language. Match the requested board revision, firmware and expected result. For a combined search and test, use the public catalog to identify the exact version first. Load a public BIN only when testing is requested. Keep local files in browser-local mode. Never publish a BIN, use a remote device service or flash hardware as part of this workflow. The public web app can read files selected in its picker. Use only images suitable for that site.

## Choose the runtime before the image

1. Open the [GitHub Pages workbench](https://m5agent.github.io/m5stack-esp-emulator/?engine=qemu-wasm&autostart=0) in a standalone desktop Chromium tab. For [CoreS3](https://m5agent.github.io/m5stack-esp-emulator/?engine=qemu-wasm&device=cores3&autostart=0), allow the Service Worker reload to finish. Switching engines can reset the firmware selection to the default programming environment.
2. Filter by **Browser runnable** (浏览器可运行) and select the exact device marked 浏览器运行. In **Validation and run options** (校验与运行选项), select **Run locally in browser** (浏览器本地运行) and QEMU-WASM where offered. If shared memory is unavailable, open the standalone page and check for a reload. Report a model-only device, unavailable runtime or lack of browser control as untested and provide manual steps.
3. In **Load firmware** (加载固件), choose the source below. Recheck the board, engine and source after any navigation. Click **Start** (开始运行) and verify the loaded filename or example. If the page loads a different image, stop it and reselect the requested one.

| Request | Source and checks |
| --- | --- |
| Test a BIN | Select **Local file** (本地文件) for a complete merged flash image with matching bootloader, partition table and app. For a ZIP, separate segments or an app-only BIN, request the merged image. Check the filename and byte count in `#firmwareFile` and enter the known input SHA-256 when available. **Link** (链接) requires a public HTTPS BIN with CORS. Keep signed or private URLs out of links and reports. |
| Run a demo | Choose **UIFlow / Examples** (UIFlow / 示例) and a visible example such as 屏幕与按键示例. Identify the actual example in the report. |
| Run code | Choose **Local MicroPython** (本地 MicroPython 编程). Wait for readiness, enter the requested code and click **Run code** (运行代码). Verify output and the requested screen. A stock BIN may have no browser REPL. |

If Chrome blocks file selection with an extension file access message, try the native picker or ask the user to select the file there. Report a picker failure separately from an image validation error. A CORS error also leaves the BIN untested.

## Check the running guest

- Monitor startup, **Serial output** (串口输出) and **Flat touch screen** (平面触屏). Allow time for WASM and ROM downloads. A CoreS3 stock BIN with the div8 clock can take over 30 seconds. Use a bounded wait, for example 120 seconds. Inspect the application while the guest is live. Black frames, a splash and increasing frame numbers only establish frame delivery. A stopped session can retain an old frame.
- When testing interaction, capture before and after frames and check guest output. For CoreS3 LVGL + PIR (原始程序（正常时钟）), map (160, 184) from the 320 × 240 display to the visible canvas, hold for about 650 ms and release. Check for `touch_clicked` and an increased **Clicks** value. For PIR, toggle the motion input and check both the guest event and the on-screen state. For other images choose a target on their own screen. Report an input with no confirmed response as unverified.
- Click **Stop** (停止) for the run you started and confirm it ended. Use **Download local run record** (下载本地运行记录) for structured evidence. On download timeout check recent downloads before retrying. Parse the saved `browser-local-qemu-evidence` JSON. Match the session ID or start time, board and firmware. Keep raw records private. Do not combine results from different sessions.
- Report **virtual-device validation (browser WASM)** with model, image/version, observed UI, relevant errors and separate results for boot, display and each requested interaction. For a custom image compare `input_file_sha256` from the original bytes to `receipt.firmwareInputSha256`. Report `runtime_firmware_sha256` from `receipt.firmwareRuntimeSha256` or legacy `receipt.firmwareSha256`. Padding with `0xFF` can change the runtime digest. Flag missing hashes or mismatches. If the record says `applicationReady: unknown`, preserve that value and describe the screen you actually saw.

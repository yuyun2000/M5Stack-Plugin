# M5Stack

Use the five bundled skills to check M5Stack documentation, write UIFlow2 MicroPython, design for a specific display, find public firmware and test compatible images in Chromium. Use the exact board revision. Before wiring or flashing, verify the device, voltage and current limits in the [product documentation](https://docs.m5stack.com/en/start).

| Try this | What to expect |
| --- | --- |
| Which pins does CoreS3 Port A use? | A pin mapping with source evidence or a clear gap. |
| Write a CoreS3 dashboard with two simulated values. | A UIFlow2 example with layout and on-device checks. |
| Check the latest public UIFlow2 release for CoreS3. | A dated catalog result with the exact variant or steps to verify it on [M5Burner](https://burner.m5stack.com/firmwares). |
| Run the CoreS3 LVGL + PIR demo in a browser. | A virtual display check with separate touch and motion results. |

The remote MCP server needs no login. Search and engineering questions may be logged by M5Stack and processed by its search or AI providers. Send only the minimum product context. Omit secrets and personal data. Reporting an issue sends the approved report to M5Stack for human review. Wait for consent and a queue receipt. Do not retry an ambiguous write automatically.

Local reference files can be read directly. Automated firmware queries use Python 3.10+, Playwright and Chrome or Chromium. Check the firmware skill for setup. If a client cannot run the helper, open the public catalog and verify the board, author and version. Never infer availability from a failed request. This workflow does not install firmware or access private accounts.

Open the [CoreS3 simulator](https://m5agent.github.io/m5stack-esp-emulator/?engine=qemu-wasm&device=cores3&autostart=0) in desktop Chromium. Choose the exact board and the browser-local runtime before selecting a compatible merged BIN. The public page can read the file you select. Use an image suitable for that site. If the client lacks browser control, follow the manual steps and treat execution as unverified. Virtual results cover the tested image and runtime only.

[Contact M5Stack](https://m5stack.com/contact) · [Documentation](https://docs.m5stack.com/en/start)

# Directory submission

Use [OpenAI's submission guide](https://developers.openai.com/plugins/deploy/submission) and check the [plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) for the current requirements. The candidate is under [plugins/m5stack](../plugins/m5stack). Its [manifest](../plugins/m5stack/.codex-plugin/plugin.json) includes five positive and three negative review cases. The [MCP configuration](../plugins/m5stack/.mcp.json) declares a single remote server with anonymous access.

1. Verify the intended organization, project and publisher identity. Confirm the artwork, support contact, and terms. Confirm that the public privacy policy covers submitted data, service providers, retention, access controls, telemetry and user choices before review.
2. Check the archive against the source with `python3 -B scripts/build.py --check`. For source changes, update the version and skill digests, review the output of `python3 -B scripts/build.py` and record the new archive and checksum together.
3. Install the candidate in a clean client. Run the [review cases](review-cases.md), check the firmware fallback and browser simulation, and record a walkthrough. Keep private reviewer data, service credentials and diagnostic logs outside the repository.
4. Use the [submission portal](https://platform.openai.com/plugins) to upload the package with its remote MCP. Complete domain verification, review skill and tool scans, and confirm that search, answers and authorized feedback are classified correctly.
5. Add a recording link accessible to reviewers and complete the review steps. Verify a fresh installation after publication.

## Candidate checks on 2026-12-23

The initial package passed file validation and local Codex discovery for four skills and one server. Direct calls verified document search and engineering answers. Feedback used a simulated queue. The public firmware helper passed 19 live queries across 13 supported commands. The legacy `comments` and `recommended` commands require compatible GET deployments. Use `recommend-device` for device-specific suggestions based on public catalog data.

The CoreS3 dashboard and StickS3 Widgets hourglass rendered in simulation. The LVGL hourglass rendered incompletely on simulated CoreS3 and showed a black screen on simulated Core2. Physical hardware and full installed-client review cases still need validation.

### Browser Simulator in 1.1.0

Codex discovered five skills and one remote MCP. In desktop Chromium, the public GitHub Pages workbench ran CoreS3 using QEMU-WASM. These checks used separate virtual sessions.

| Image or environment | Observed result |
| --- | --- |
| Public M5Burner UIFlow2 v2.5.6, CoreS3 | The Develop menu appeared on two runs. The input hash and the hash after padding to 16 MiB matched the run records. Tapping and holding Settings produced recorded touch events without a visible page change. Serial output included I2C initialization errors. The workbench reported application readiness as unknown. Stock REPL access remains untested. |
| Built-in CoreS3 LVGL + PIR | A touch increased the counter from 0 to 1 with a guest event. Enabling motion changed CLEAR to MOTION with a matching guest PIR event. |
| Local MicroPython programming | Guest output and a custom display were both visible. |

Each run stopped cleanly. Use public images suitable for the hosted page. The plugin contains instructions and icons only for this simulator. It requires browser access for automated interaction.

# Directory submission

Use [OpenAI's submission guide](https://developers.openai.com/plugins/deploy/submission) and check the [plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) for the current requirements. The candidate is under [plugins/m5stack](../plugins/m5stack). Its [manifest](../plugins/m5stack/.codex-plugin/plugin.json) includes five positive and three negative review cases. The [MCP configuration](../plugins/m5stack/.mcp.json) declares a single remote server with anonymous access.

1. Verify the intended organization, project and publisher identity. Confirm the artwork, support contact, and terms. Confirm that the public privacy policy covers submitted data, service providers, retention, access controls, telemetry and user choices before review.
2. Check the archive against the source with `python3 -B scripts/build.py --check`. For source changes, update the version and skill digests, review the output of `python3 -B scripts/build.py` and record the new archive and checksum together.
3. Install the candidate in a clean client. Run the [review cases](review-cases.md), check the firmware fallback and record a walkthrough. Keep private reviewer data, service credentials and diagnostic logs outside the repository.
4. Use the [submission portal](https://platform.openai.com/plugins) to upload the package with its remote MCP. Complete domain verification, review skill and tool scans, and confirm that search, answers and authorized feedback are classified correctly.
5. Add a recording link accessible to reviewers and complete the review steps. Verify a fresh installation after publication.

## Candidate checks on 2026-12-23

The initial package passed file validation and local Codex discovery for four skills and one server. Direct calls verified document search and engineering answers. Feedback used a simulated queue. The public firmware helper passed 19 live queries across 13 supported commands. The legacy `comments` and `recommended` commands require compatible GET deployments. Use `recommend-device` for device-specific suggestions based on public catalog data.

The CoreS3 dashboard and StickS3 Widgets hourglass rendered in simulation. The LVGL hourglass rendered incompletely on simulated CoreS3 and showed a black screen on simulated Core2. Physical hardware and full installed-client review cases still need validation.

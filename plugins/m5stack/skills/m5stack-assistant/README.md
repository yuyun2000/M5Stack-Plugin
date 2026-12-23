# M5Stack Assistant

Use the official M5Stack documentation service to verify product details, wiring and development APIs. The assistant replies in the language of the question. 中文提问时会用中文回答。

## Connect

Use Streamable HTTP at `https://mcp.m5stack.com/mcp` or keep your existing SSE connection at `https://mcp.m5stack.com/sse`. The MCP client exposes `knowledge_search`, `knowledge_answer` and `knowledge_feedback`. The bundled Node.js 18+ helpers use SSE for search only.

Queries, questions and feedback may be logged. Remove credentials and personal data. Submit reports for human review only when authorized.

## Search from this directory

```bash
node m5-search.mjs --help
node m5-search.mjs "CoreS3 Port A pinout" --filter product
node m5-search.mjs "M5StickC Plus button example" --filter arduino
node m5-search.mjs "ESP32-S3 registers" --chip
node m5-search.mjs "CoreS3 引脚定义" --filter product
```

Use `--filter` with `product`, `product_no_eol`, `program`, `arduino`, `uiflow`, `esp-idf` or `esphome`. Add `--chip` for datasheet excerpts. When evidence is missing and `has_more` is true, use the printed continuation command with `--offset` set to the previous `next_offset`. Keep the query and filters identical.

## Search from JavaScript

```javascript
import { mcpSearch } from './scripts/mcp.mjs';

const result = await mcpSearch('CoreS3 Port A pinout', {
  filter_type: 'product',
  is_chip: false,
  offset: 0,
});
```

CommonJS clients can use `require('./scripts/mcp.js')`. The structured result includes `offset`, `next_offset`, `returned_chars`, `total_chars` and `has_more`. The default page limit is 12,000 characters.

See [tool selection and filters](SKILL.md) for examples. When the service is unavailable, consult the [official documentation](https://docs.m5stack.com) and [M5Stack repositories](https://github.com/m5stack).

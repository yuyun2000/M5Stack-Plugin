#!/usr/bin/env node
// Search official M5Stack documentation over MCP.

import { mcpSearch } from './scripts/mcp.mjs';

const FILTER_TYPES = new Set([
  'product',
  'product_no_eol',
  'program',
  'arduino',
  'uiflow',
  'esp-idf',
  'esphome',
]);

function printUsage() {
  console.log('Usage: node m5-search.mjs <query> [options]');
  console.log('  --filter <type>    ' + Array.from(FILTER_TYPES).join(', '));
  console.log('  --chip             Include chip datasheets');
  console.log('  --offset <number>  Continue from the previous next_offset');
  console.log('  --help, -h         Show this help');
}

const args = process.argv.slice(2);
if (args.length === 1 && ['--help', '-h'].includes(args[0])) {
  printUsage();
  process.exit(0);
}
if (args.length === 0) {
  printUsage();
  process.exit(1);
}

let query = '';
let filter_type = undefined;
let is_chip = false;
let offset = 0;

for (let i = 0; i < args.length; i++) {
  if (args[i] === '--filter') {
    filter_type = args[++i];
    if (!FILTER_TYPES.has(filter_type)) {
      console.error(`❌ Unsupported filter: ${filter_type}`);
      console.error(`Valid filters: ${Array.from(FILTER_TYPES).join(', ')}`);
      process.exit(1);
    }
  } else if (args[i] === '--chip') {
    is_chip = true;
  } else if (args[i] === '--offset') {
    const rawOffset = args[++i];
    if (!/^\d+$/.test(rawOffset || '')) {
      console.error('❌ offset must be a non-negative integer.');
      process.exit(1);
    }
    offset = Number(rawOffset);
    if (!Number.isSafeInteger(offset)) {
      console.error('❌ offset exceeds the safe integer range.');
      process.exit(1);
    }
  } else if (args[i].startsWith('--')) {
    console.error(`❌ Unknown option: ${args[i]}`);
    printUsage();
    process.exit(1);
  } else {
    query += (query ? ' ' : '') + args[i];
  }
}

if (!query.trim()) {
  console.error('❌ Enter a search query.');
  process.exit(1);
}

console.log(`🔍 Searching for: ${query}`);
console.log(`⚙️  Options: filter=${filter_type || 'all'}, is_chip=${is_chip}, offset=${offset}`);
console.log('='.repeat(80));

try {
  const result = await mcpSearch(query, { filter_type, is_chip, offset });
  console.log('✅ Search complete.');
  console.log('='.repeat(80));

  if (result && result.content && Array.isArray(result.content)) {
    result.content.forEach((item) => {
      if (item.type === 'text') {
        console.log(item.text);
      }
    });
  } else {
    console.log(JSON.stringify(result, null, 2));
  }

  const pagination = result?.structuredContent || result?.structured_content;
  if (pagination && Number.isSafeInteger(pagination.total_chars)) {
    console.log('='.repeat(80));
    console.log(
      `📄 Page: offset=${pagination.offset}, returned=${pagination.returned_chars}, ` +
      `total=${pagination.total_chars}, has_more=${pagination.has_more}`
    );
    if (pagination.has_more) {
      const filterArg = filter_type ? ` --filter ${filter_type}` : '';
      const chipArg = is_chip ? ' --chip' : '';
      console.log(
        `➡️  Next page: node m5-search.mjs ${JSON.stringify(query)}` +
        `${filterArg}${chipArg} --offset ${pagination.next_offset}`
      );
    }
  }

  process.exit(0);
} catch (err) {
  console.error('❌ Search failed:', err.message);
  process.exit(1);
}
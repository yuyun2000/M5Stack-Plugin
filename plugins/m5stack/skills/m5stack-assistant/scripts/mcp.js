#!/usr/bin/env node
// M5Stack documentation search over legacy MCP SSE.
const https = require('https');
const { URL } = require('url');
const { TextDecoder } = require('util');

/** Search the M5Stack knowledge base with optional is_chip, filter_type and offset. */
async function mcpSearch(query, options = {}) {
  return new Promise((resolve, reject) => {
    const searchArguments = buildSearchArguments(query, options);
    let messageEndpoint = null;
    let sseConnection = null;
    let result = null;
    let initialized = false;
    let toolsListed = false;
    let timeout = null;

    const sseUrl = new URL('https://mcp.m5stack.com/sse');
    const decoder = new TextDecoder('utf-8');
    sseConnection = https.get(sseUrl, (res) => {
      if (res.statusCode !== 200) {
        cleanup();
        reject(new Error(`SSE connection failed (HTTP ${res.statusCode})`));
        return;
      }
      let data = '';
      res.on('error', fail);
      res.on('data', (chunk) => {
        // Wait for both the complete UTF-8 sequence and the SSE event terminator.
        data += decoder.decode(chunk, { stream: true });
        const events = data.split(/\r?\n\r?\n/);
        data = events.pop();
        for (const event of events) {
          const lines = event.split(/\r?\n/);
          const body = lines.filter(line => line.startsWith('data:'))
            .map(line => line.slice(5).trimStart()).join('\n');
          if (!body) continue;
          try {
            if (!messageEndpoint && lines.some(line => /^event:\s*endpoint$/.test(line))) {
              const endpoint = new URL(body, sseUrl);
              if (endpoint.origin !== sseUrl.origin || !/^\/messages\/?$/.test(endpoint.pathname)) {
                throw new Error('Invalid MCP message endpoint');
              }
              messageEndpoint = endpoint;
              sendJsonRpc(1, 'initialize', {
                protocolVersion: '2024-11-05',
                capabilities: {},
                clientInfo: { name: 'simple-mcp-client', version: '1.0.0' }
              });
              continue;
            }
            if (!messageEndpoint) continue;
            const reply = JSON.parse(body);
            if (reply.error) throw new Error(`MCP request failed (${reply.error.code})`);
            if (reply.id === 1 && !initialized) {
              initialized = true;
              sendJsonRpc(2, 'tools/list', {});
            } else if (reply.id === 2 && initialized && !toolsListed) {
              toolsListed = true;
              sendJsonRpc(3, 'tools/call', {
                name: 'knowledge_search', arguments: searchArguments
              });
            } else if (reply.id === 3 && toolsListed) {
              result = reply.result;
              if (!result || result.isError) throw new Error('M5Stack search failed');
              cleanup();
              resolve(result);
              return;
            }
          } catch (error) {
            fail(error);
            return;
          }
        }
      });
      res.on('end', () => {
        if (!result) fail(new Error('Connection closed before a result arrived'));
      });
    });
    sseConnection.on('error', fail);

    function fail(error) {
      cleanup();
      reject(error);
    }

    function sendJsonRpc(id, method, params) {
      const postData = JSON.stringify({
        jsonrpc: '2.0',
        id: id,
        method: method,
        params: params
      });

      const url = messageEndpoint;
      const options = {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Content-Length': Buffer.byteLength(postData)
        }
      };

      const req = https.request(url, options, (response) => {
        response.resume();
        if (response.statusCode < 200 || response.statusCode >= 300) {
          fail(new Error(`MCP request failed (HTTP ${response.statusCode})`));
        }
      });
      req.setTimeout(30000, () => req.destroy(new Error('MCP request timed out')));
      req.on('error', fail);
      req.write(postData);
      req.end();
    }

    function cleanup() {
      if (timeout) {
        clearTimeout(timeout);
        timeout = null;
      }
      if (sseConnection) {
        sseConnection.destroy();
        sseConnection = null;
      }
    }

    timeout = setTimeout(() => {
      cleanup();
      reject(new Error('Search timed out'));
    }, 30000);
  });
}

function buildSearchArguments(query, options = {}) {
  const args = { query };
  if (options.is_chip !== undefined) {
    args.is_chip = Boolean(options.is_chip);
  }
  if (options.filter_type) {
    args.filter_type = options.filter_type;
  }
  if (options.offset !== undefined) {
    const offset = Number(options.offset);
    if (!Number.isSafeInteger(offset) || offset < 0) {
      throw new TypeError('offset must be a non-negative safe integer');
    }
    args.offset = offset;
  }
  return args;
}

// Standalone example
if (require.main === module) {
  (async () => {
    console.log('🦾 M5Stack MCP search demo');
    console.log('='.repeat(50));

    try {
      console.log('\n🔍 Query: M5Stack CoreS3');
      const result = await mcpSearch('M5Stack CoreS3', { filter_type: 'product' });

      console.log('\n✅ Results:');
      console.log(JSON.stringify(result, null, 2));

    } catch (e) {
      console.error('❌ Error:', e);
    }
  })();
}

module.exports = { mcpSearch };

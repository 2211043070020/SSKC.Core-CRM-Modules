---
name: mcp-query-test
description: Test a specific query against the HR or CRM MCP server and show results with source files and similarity scores. Use to verify a query returns the right chunks before/after changes. Invoke when user says "test this query", "does MCP know about X", "check what MCP returns for", or "verify retrieval for".
---

Ask the user for:
1. **Query text** — what to search for
2. **Server** — HR (:8010) or CRM (:8012)
3. **Tool** — usually `search_codebase` (RAG retrieval) or a specific tool like `get_model_schema`

---

## Option A — search_codebase (RAG retrieval)

```bash
curl -s -X POST http://13.202.101.41:8010/mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "search_codebase",
      "arguments": {"query": "<YOUR_QUERY_HERE>"}
    }
  }' | python3 -m json.tool
```

Replace `8010` with `8012` for CRM.

## Option B — specific tool (e.g., get_model_schema, get_url_map)

```bash
curl -s -X POST http://13.202.101.41:8010/mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/call",
    "params": {
      "name": "<TOOL_NAME>",
      "arguments": {"model_name": "<MODEL_NAME>"}
    }
  }' | python3 -m json.tool
```

## Option C — Direct /query endpoint (raw RAG, bypasses MCP protocol)

```bash
curl -s -X POST http://13.202.101.41:8010/query \
  -H "Content-Type: application/json" \
  -H "X-API-Key: V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM" \
  -d '{"query": "<YOUR_QUERY_HERE>", "top_k": 5}' \
  | python3 -m json.tool
```

This shows raw retrieved chunks with file paths and similarity scores — useful for debugging retrieval directly.

---

## Interpreting results

For `search_codebase`, check:
- **Source files** — are the returned file paths relevant to the query?
- **Symbol names** — are the right class/function names appearing?
- **Chunk content** — does the retrieved text actually answer the query?

**Common failure patterns:**
- Wrong module returned → keyword/symbol naming mismatch → add synonym to query or improve chunk
- Empty result / low confidence → topic not indexed → run `/mcp-reindex` if code exists
- Stale content (old field names) → code changed but not reindexed → run `/mcp-reindex`

**If the query returns wrong results:**
1. Note the query and expected source file
2. Run `/mcp-golden-set` to add it as a regression test
3. Investigate chunk content directly via Option C above
4. Consider adding a code-pattern entry via `/mcp-add-bug` if it's a known gap

---
name: mcp-server-status
description: One-command health check for both HR and CRM MCP servers. Checks /health, chunk counts, circuit breaker, Redis, DB pool, Prometheus metrics, and recent logs. Invoke when user says "check MCP", "is MCP healthy", "server status", or before starting any MCP-dependent work.
---

Run all checks in parallel and output a clean status table.

## Step 1 — Health endpoints
```bash
curl -s http://13.202.101.41:8010/health | python3 -m json.tool
curl -s http://13.202.101.41:8012/health | python3 -m json.tool
```

Expected: `{"status": "healthy", "db": "ok", "redis": "ok", "circuit_breaker": "closed"}`

## Step 2 — Chunk counts (must match expected baselines)
```bash
ssh horilla-mcp "cd /srv/Horilla-HR-MCP && docker compose exec postgres psql -U postgres -d horilla_rag -c 'SELECT COUNT(*) as total, COUNT(embedding) as modernbert FROM horilla_chunks;'"
ssh horilla-mcp "cd /srv/Horilla-CRM-MCP && docker compose exec postgres psql -U postgres -d horilla_crm_rag -c 'SELECT COUNT(*) as total, COUNT(embedding) as modernbert FROM horilla_crm_chunks;'"
```

Baselines: HR ~7,132 | CRM ~2,218. Flag if either drops >100 chunks.

## Step 3 — Container status
```bash
ssh horilla-mcp "docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}' | grep -E 'mcp|postgres|redis'"
```

All containers must show `Up X minutes/hours` — not `Restarting` or `Exited`.

## Step 4 — Recent error logs (last 2 minutes)
```bash
ssh horilla-mcp "cd /srv/Horilla-HR-MCP && docker compose logs --tail 30 mcp_server | grep -E 'ERROR|WARNING|circuit|breaker'"
ssh horilla-mcp "cd /srv/Horilla-CRM-MCP && docker compose logs --tail 30 mcp_server | grep -E 'ERROR|WARNING|circuit|breaker'"
```

## Step 5 — Quick tool smoke test
```bash
curl -s -X POST http://13.202.101.41:8010/mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_coding_conventions","arguments":{}}}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('HR OK —', len(str(d)), 'chars')"

curl -s -X POST http://13.202.101.41:8012/mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_coding_conventions","arguments":{}}}' \
  | python3 -c "import sys,json; d=json.load(sys.stdin); print('CRM OK —', len(str(d)), 'chars')"
```

---

## Output format

After running all checks, report a status table:

| Check | HR MCP (:8010) | CRM MCP (:8012) |
|---|---|---|
| Health endpoint | ✅ healthy / ❌ down | ✅ healthy / ❌ down |
| Chunk count | ✅ 7132 / ⚠️ 7010 (-122) | ✅ 2218 / ⚠️ drop |
| Containers | ✅ all up | ✅ all up |
| Circuit breaker | ✅ closed / ❌ open | ✅ closed / ❌ open |
| Redis | ✅ ok / ⚠️ fallback | ✅ ok / ⚠️ fallback |
| Tool smoke test | ✅ responding | ✅ responding |

If any check fails, print the raw error output and suggest the fix:
- Container down → `sudo docker compose up -d`
- Circuit breaker open → check LLM quota, restart container
- Chunk count drop → run `/mcp-reindex`
- Redis down → `sudo docker compose restart redis`

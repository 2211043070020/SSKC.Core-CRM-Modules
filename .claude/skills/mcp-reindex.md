---
name: mcp-reindex
description: Trigger a RAG reindex on the HR or CRM MCP server after code changes. Covers three scenarios: incremental (new commits), full knowledge-base rebuild, and AST-only (live-parsed tools, no reindex needed). Invoke when user says "reindex", "update MCP", "index new code", or after committing changes to Horilla HR or CRM.
---

First, ask: **Which server?** (HR / CRM / both) and **What changed?** (Horilla codebase commits / MCP code-patterns / MCP server code itself)

---

## Scenario A — Horilla codebase changed (new models/views/signals committed)

These 16 of 23 tools parse code live and need only a `git pull` on the index repo:
```bash
ssh horilla-mcp "cd /srv/Horilla-HR-Index && sudo git pull"   # HR
ssh horilla-mcp "cd /srv/Horilla-CRM-Index && sudo git pull"  # CRM
```

The remaining 7 RAG tools need an incremental reindex:
```bash
# Get the before/after commit hashes
ssh horilla-mcp "cd /srv/Horilla-HR-Index && sudo git log --oneline -3"

# Run incremental (replace BASE_HASH and HEAD_HASH)
ssh horilla-mcp "cd /srv/Horilla-HR-MCP && sudo docker compose exec mcp_server python -m ingestion.incremental --base <BASE_HASH> --head <HEAD_HASH>"

# Verify chunk count increased
ssh horilla-mcp "cd /srv/Horilla-HR-MCP && docker compose exec postgres psql -U postgres -d horilla_rag -c 'SELECT COUNT(*) FROM horilla_chunks;'"
```

CRM equivalent:
```bash
ssh horilla-mcp "cd /srv/Horilla-CRM-Index && sudo git pull"
ssh horilla-mcp "cd /srv/Horilla-CRM-MCP && sudo docker compose exec mcp_server python -m ingestion.incremental --base <BASE_HASH> --head <HEAD_HASH>"
ssh horilla-mcp "cd /srv/Horilla-CRM-MCP && docker compose exec postgres psql -U postgres -d horilla_crm_rag -c 'SELECT COUNT(*) FROM horilla_crm_chunks;'"
```

---

## Scenario B — code-patterns/*.md knowledge base files updated

Knowledge base files are baked into the Docker image — a rebuild is required:
```bash
# HR MCP
ssh horilla-mcp "cd /srv/Horilla-HR-MCP && sudo git pull && sudo docker compose up -d --build"

# CRM MCP
ssh horilla-mcp "cd /srv/Horilla-CRM-MCP && sudo git pull && sudo docker compose up -d --build"
```

After rebuild, run 3 warm-up queries to prime the cache:
```bash
curl -s -X POST http://13.202.101.41:8010/mcp \
  -H "Content-Type: application/json" \
  -H "X-API-Key: V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_coding_conventions","arguments":{}}}' > /dev/null
```

---

## Scenario C — Full fresh reindex (after major changes or dump restore)

```bash
# HR — run in background (takes ~1 hour on server)
ssh horilla-mcp "cd /srv/Horilla-HR-MCP && nohup sudo docker compose exec -T mcp_server python -m ingestion.initial_index --skip-docs > /tmp/hr-index.log 2>&1 &"
ssh horilla-mcp "tail -f /tmp/hr-index.log"

# CRM — run in background
ssh horilla-mcp "cd /srv/Horilla-CRM-MCP && nohup sudo docker compose exec -T mcp_server python -m ingestion.initial_index --skip-docs > /tmp/crm-index.log 2>&1 &"
ssh horilla-mcp "tail -f /tmp/crm-index.log"
```

Expected chunk counts after full index:
- HR: ~7,132 chunks
- CRM: ~2,218 chunks

---

## After any reindex — verify health
```bash
curl http://13.202.101.41:8010/health
curl http://13.202.101.41:8012/health
```

Always confirm chunk count before and after. If count drops significantly, investigate before proceeding.

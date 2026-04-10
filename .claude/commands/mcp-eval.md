---
name: mcp-eval
description: Run the accuracy evaluation suite against the HR or CRM MCP server and report grade + regression vs baseline. Invoke when user says "run eval", "check accuracy", "test MCP quality", or after making changes to retrieval, reranker, or prompt settings.
---

The eval suite is at `eval/evaluate.py` in the local MCP repos. It runs 40 HR / 20 CRM golden questions and grades A–F.

## Step 1 — Choose target
Ask: **HR, CRM, or both?**

- HR local repo: `/Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp/`
- CRM local repo: `/Users/nikhilravi/Documents/Horilla-AI/horilla-crm-rag-mcp/`

## Step 2 — Run the eval

HR eval (targets live server at 13.202.101.41:8010):
```bash
cd /Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp
python eval/evaluate.py --server http://13.202.101.41:8010 \
  --api-key V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM \
  --golden eval/golden_set.json
```

CRM eval (targets live server at 13.202.101.41:8012):
```bash
cd /Users/nikhilravi/Documents/Horilla-AI/horilla-crm-rag-mcp
python eval/evaluate.py --server http://13.202.101.41:8012 \
  --api-key V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM \
  --golden eval/golden_set.json
```

Note: If `--server` flag doesn't exist in the script, check `eval/evaluate.py` for the correct argument name and adjust.

## Step 3 — Interpret results

| Grade | Score | Action |
|---|---|---|
| A | 90–100% | Excellent — no action needed |
| B+ | 80–89% | Good — acceptable baseline |
| B | 70–79% | Acceptable — watch for regression |
| C | 60–69% | Degraded — investigate reranker + retrieval |
| D/F | <60% | Critical — do not deploy, roll back last change |

**Key metrics to report:**
- Overall grade and score
- Hit rate (was the right chunk in top-K results?)
- MRR (Mean Reciprocal Rank — was the best chunk ranked first?)
- Keyword recall (did key terms appear in retrieved chunks?)
- Any golden-set questions that newly failed vs baseline

## Step 4 — Compare against baseline

Baselines to compare against:
- HR baseline: B+ (80.8%, 82.5% hit rate) — established 2026-04-06
- CRM baseline: A (88.9%, 95% hit rate) — established 2026-04-07

If score drops >5 points from baseline, flag it and identify which questions regressed.

## Step 5 — Document results

After eval, update the relevant eval results file:
- HR: `eval/results/` directory in `horilla-hr-rag-mcp`
- CRM: `eval/results/` directory in `horilla-crm-rag-mcp`

Save result as `eval_YYYY-MM-DD_<grade>.json`. Then update memory if grade changed significantly.

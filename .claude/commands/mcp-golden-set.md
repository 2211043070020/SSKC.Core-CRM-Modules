---
name: mcp-golden-set
description: Add a regression test case to the MCP evaluation golden set when a query returns wrong results. Prevents the same retrieval failure from silently reappearing after future changes. Invoke when user says "add to golden set", "prevent this regression", "track this query", or after /mcp-query-test returns wrong results.
---

The golden set is the ground truth for eval accuracy. Add a case whenever a query returned wrong results that you've now fixed — or a query that should always work correctly.

## Step 1 — Confirm what the correct answer should be

Before adding to the golden set, verify:
- What file/symbol should be retrieved for this query?
- What keywords must appear in the result?
- Is this a known correct retrieval you want to protect?

## Step 2 — Read the current golden set

```bash
# HR golden set
cat /Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp/eval/golden_set.json | python3 -m json.tool | tail -50

# CRM golden set
cat /Users/nikhilravi/Documents/Horilla-AI/horilla-crm-rag-mcp/eval/golden_set.json | python3 -m json.tool | tail -50
```

Note the last `id` value — new entry gets `id + 1`.

## Step 3 — Add the new entry

Format for a new golden set entry:
```json
{
  "id": <NEXT_ID>,
  "query": "<the exact query that failed or should be tested>",
  "expected_sources": [
    "app_name/file.py",
    "app_name/other_file.py"
  ],
  "required_keywords": ["ClassName", "method_name", "key_term"],
  "category": "<model|view|form|signal|url|template|permission|api|other>",
  "notes": "<why this case matters — what regression it prevents>"
}
```

Append this entry to the `golden_set.json` array (before the closing `]`).

## Step 4 — Validate JSON

```bash
python3 -m json.tool /Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp/eval/golden_set.json > /dev/null && echo "JSON valid"
```

## Step 5 — Run eval to confirm new case passes

```bash
cd /Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp
python eval/evaluate.py --server http://13.202.101.41:8010 \
  --api-key V4HAK7ykxrhJGKU1b_03u7bGVLf9MFHdVU7FsUWVgWM \
  --golden eval/golden_set.json
```

The new case should now pass (show as hit). If it still fails, the underlying retrieval issue is not fixed yet — don't add it to the golden set until retrieval is correct.

## Step 6 — Commit the golden set

```bash
cd /Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp
git add eval/golden_set.json
git commit -m "[UPDT] EVAL: Add golden case for '<short description>'"
git push horilla master
```

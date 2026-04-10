---
name: mcp-add-bug
description: Quickly document a new bug fix or gotcha in the MCP knowledge base while context is fresh. Faster and more focused than update-mcp-knowledge. Invoke when user says "document this fix", "add this bug", "save this gotcha", or immediately after fixing a non-obvious bug.
---

This skill adds a single bug+fix entry to `common-bugs-solutions.md`. Use it immediately after fixing something — don't wait until end of session.

## Step 1 — Determine which repo(s)

- Bug in HR code → `horilla-hr-rag-mcp/code-patterns/common-bugs-solutions.md`
- Bug in CRM code → `horilla-crm-rag-mcp/code-patterns/common-bugs-solutions.md`
- Bug in MCP server itself → both repos (cross-reference)

## Step 2 — Get next ID

Read the file and find the last H-0XX (HR) or C-0XX (CRM) entry number. Increment by 1.

```bash
grep "^## H-" /Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp/code-patterns/common-bugs-solutions.md | tail -5
grep "^## C-" /Users/nikhilravi/Documents/Horilla-AI/horilla-crm-rag-mcp/code-patterns/common-bugs-solutions.md | tail -5
```

## Step 3 — Append the entry

Format for HR bugs (append to bottom of file):
```markdown
## H-0XX: [Short descriptive title]

**Root cause:** [One sentence — what was wrong and why]

**Fix:** [What was changed]

**Files:** `app_name/file.py:line_number`

**Pattern:** [When does this happen? What should developers watch for?]

**Example:**
```python
# WRONG
old_code_here

# CORRECT
fixed_code_here
```
```

Format for CRM bugs — same structure but prefix `C-0XX`.

## Step 4 — Verify the entry is useful for future code generation

Ask yourself: if a developer hits this bug again and MCP searches `common-bugs-solutions.md`, will this entry help them? It should contain:
- The exact error message or symptom (so keyword search finds it)
- The file and line where the fix lives
- A code example showing before/after

## Step 5 — Flag for reindex

After adding, output:
```
Entry H-0XX added. Run /mcp-reindex (Scenario B) to bake this into the server.
```

Do NOT trigger reindex automatically — the user may have more entries to add first.

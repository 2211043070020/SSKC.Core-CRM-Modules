---
name: horilla-fix-issue
description: Pick up a GitHub issue or sprint task, understand it via MCP, implement the fix, and update Jira. Full end-to-end workflow for developers. Invoke when user says "fix issue #NNN", "work on #NNN", "start on ticket", or "pick up this task".
---

Trigger: user provides a GitHub issue number (e.g., #942) or Jira key (e.g., HR-42).

---

## Step 1 — Understand the issue (run all in parallel)

Search MCP for context on the affected area:
- `search_codebase` with the feature name or module mentioned in the issue
- `get_model_schema` if the issue mentions a specific model
- `search_docs` with "common bugs" to check if this is a known pattern

Also read the issue title and description carefully. Identify:
- **Affected module** (leave, payroll, recruitment, etc.)
- **Affected file(s)** (views.py? models.py? template?)
- **Type of fix** (validation, UI, calculation, permission)

## Step 2 — Locate the exact code

Use MCP to find the right file:
```
get_url_name          → if the issue is about a view or URL
get_model_schema      → if the issue is about a field or model behavior
search_codebase       → for anything else ("leave balance calculation", "payslip zero rows")
```

Read the file at the identified location. Never modify code you haven't read.

## Step 3 — Create/update Jira ticket

If a Jira ticket exists: transition to "In Progress" using `jira_transition_issue`.
If no ticket exists: create one with `jira_create_issue`:
- project: HR (for HR issues) or CRM (for CRM issues)
- issuetype: Bug or Task
- summary: `[Module] Short description matching issue title`
- description: Include affected file paths + MCP context

## Step 4 — Implement the fix

Apply the minimum change needed. Rules:
- Do NOT refactor surrounding code
- Do NOT add docstrings or comments to unchanged lines
- DO add `{% trans %}` for any new user-visible text
- DO add `@login_required` and appropriate permission decorator if adding a new view
- DO run `makemigrations` if a model field changed

## Step 5 — Verify the fix

For model/form changes:
```bash
python manage.py check
python manage.py makemigrations --check
```

For view changes, test the URL manually or write a quick test:
```bash
python manage.py test <app_name>.tests --verbosity=2
```

## Step 6 — Update Jira with fix details

Add a comment to the Jira issue:
```
**Fix applied**
- Root cause: [what was wrong]
- Fix: [what was changed]
- Files: app_name/file.py:line_number
- Tested: [how verified]
```

Then transition: In Progress → Done (if verified) or In Progress → In Review (if needs PR review).

## Step 7 — Commit

```
git add <specific files only — never git add .>
git commit -m "[FIX] APP_NAME: Short description matching issue title"
```

Commit format: `[FIX] LEAVE: Prevent leave request exceeding available balance (#751)`

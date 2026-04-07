# Horilla Jira Workflow

Trigger: user says "create issue", "log to Jira", "post to Jira", "update ticket",
"track this", "add comment to", "close ticket", or references an issue key like HR-123.

Projects: HR (Horilla HR), CRM (Horilla CRM), MCP (Horilla MCP infrastructure)

---

## 1. Creating a new issue

Use `jira_create_issue`. Standard format:

**Bug:**
- project: HR or CRM (match the repo you're in)
- issuetype: Bug
- summary: Short title — include affected module (e.g., "[Leave] Balance not updating after approval")
- description:
  ```
  **Affected file(s):** leave/views.py:142, leave/models.py:67
  **Steps to reproduce:** 1. ... 2. ... 3. ...
  **Expected:** ...
  **Actual:** ...
  **Root cause (if known):** ...
  **MCP context:** [paste relevant get_model_schema / search_codebase result]
  ```
- priority: Highest / High / Medium / Low

**Task / Feature:**
- issuetype: Task or Story
- summary: "[Module] Short description"
- description: What needs to be built, why, any relevant MCP search results

Always confirm the issue key (e.g., HR-42) after creation.

---

## 2. Logging debug progress to an issue

Use `jira_add_comment` while actively debugging. Add a comment when:
- A root cause is identified
- An approach was tried and failed
- A fix is applied and verified

Comment format:
```
**Progress update**
- Investigated: [what was checked]
- Root cause: [finding]
- Fix applied: [what was changed, include file:line]
- Status: In progress / Fixed — pending verification
```

---

## 3. Transitioning issue status

Use `jira_get_transitions` first to see available transitions for the issue,
then `jira_transition_issue` with the correct transition ID.

Common flow:
- To Do → In Progress (when starting work)
- In Progress → In Review (when fix is ready, PR raised)
- In Review → Done (when merged and verified)

---

## 4. Looking up an issue

Use `jira_get_issue` with the issue key (e.g., HR-42).
Use `jira_search` with JQL for broader queries:
- All open HR bugs: `project = HR AND issuetype = Bug AND status != Done ORDER BY priority DESC`
- My issues: `project = HR AND assignee = currentUser() AND status != Done`
- Recent activity: `project = HR AND updated >= -7d ORDER BY updated DESC`

---

## 5. Full debug-to-close workflow

```
1. jira_create_issue        → create bug with affected files + MCP context
2. jira_transition_issue    → move to "In Progress"
3. [debug with MCP tools]   → search_codebase, get_model_schema, etc.
4. jira_add_comment         → log root cause + fix
5. jira_transition_issue    → move to "In Review" / "Done"
6. jira_update_issue        → add resolution field if needed
```

---

## 6. Linking related issues

Use `jira_link_issues` to connect:
- Duplicate issues
- Bug blocked by another issue
- Sub-task relationships

---

## Key rules

- Always include affected file paths in bug descriptions
- Always attach relevant MCP tool output (model schema, search results) to issue descriptions
- Use `jira_add_comment` freely during debugging — more context is always better for teammates
- Never close an issue without a comment explaining the fix
- Use project key HR for HR repo work, CRM for CRM repo work, MCP for RAG server work

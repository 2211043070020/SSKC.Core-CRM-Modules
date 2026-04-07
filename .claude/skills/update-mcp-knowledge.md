---
name: update-mcp-knowledge
description: >
  End-of-session audit and update of CRM MCP knowledge bases. Invoke when
  the user says "update knowledge base", "end of session", or asks to document
  what was fixed in the CRM codebase.
---

Review the session history and check each category:

1. **New bugs fixed** → append to `/Users/nikhilravi/Documents/Horilla-AI/horilla-crm-rag-mcp/code-patterns/common-bugs-solutions.md`
   - Format: `CRM-B-XXX: [Title] | Root cause | Fix | Files changed`
   - Number sequentially after the last CRM-B-0XX entry

2. **New patterns used** → append to `/Users/nikhilravi/Documents/Horilla-AI/horilla-crm-rag-mcp/code-patterns/crm-architecture-guide.md`
   - Only if the pattern isn't already documented

3. **New structural facts** → update the relevant `code-patterns/*.md` file in the CRM MCP repo
   - Module structure changes → `crm-module-structure.md`

4. **HR changes** → if HR files were modified, update equivalents in `/Users/nikhilravi/Documents/Horilla-AI/horilla-hr-rag-mcp/code-patterns/`

After updating, output: "Re-index locally to apply changes" — never trigger server re-index.
Then update `/Users/nikhilravi/.claude/projects/-Users-nikhilravi-Documents-Horilla-AI-Horilla-HR-AI/memory/feedback_mcp_knowledge_updates.md`
with the files updated and what was added in this session.

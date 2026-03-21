---
description: Run a comprehensive Horilla CRM-specific code review on recent changes.
---

1. Get the list of changed files:
   ```bash
   git diff --name-only HEAD
   ```
   If no uncommitted changes, check last commit:
   ```bash
   git diff --name-only HEAD~1
   ```

2. Invoke the `horilla-reviewer` agent on all changed files. The agent checks CRM-specific patterns:
   - Multi-tenancy (CompanyFilteredManager, OWNER_FIELDS)
   - Four-layer permissions (model + field + row + role)
   - CBV patterns (LoginRequiredMixin, HorillaView hierarchy)
   - AppLauncher configuration
   - CRM model patterns (from horilla.db, not django.db)
   - Security (XSS, CSRF, secrets, IDOR)

3. Display results by severity: CRITICAL / HIGH / MEDIUM

4. Final verdict: APPROVE / WARNING / BLOCK

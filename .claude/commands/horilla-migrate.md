---
description: Safely create and validate Django migrations for Horilla CRM. Checks for data loss, missing company FK, OWNER_FIELDS, and CURRENCY_FIELDS issues.
---

1. Detect unmigrated changes:
   ```bash
   python manage.py makemigrations --check --dry-run
   ```

2. If changes detected, invoke the `horilla-migration-checker` agent to validate safety. The agent checks:
   - Data loss risks (fields removed without data migration)
   - Null handling (new non-nullable fields without defaults)
   - HorillaCoreModel company FK preserved
   - CompanyFilteredManager preserved in migration
   - OWNER_FIELDS referenced fields exist
   - CURRENCY_FIELDS MoneyField companion fields included
   - Index additions on large tables

3. Based on the agent's verdict:

   **If SAFE:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

   **If WARNING:** Show warnings, ask for confirmation.

   **If DANGEROUS:** Show issues, do NOT run. Suggest fixes.

4. After migration, verify:
   ```bash
   python manage.py check
   ```

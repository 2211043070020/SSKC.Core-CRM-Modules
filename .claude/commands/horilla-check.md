---
description: Run Django system checks, migration check, and Horilla CRM-specific linting.
---

Run these checks in sequence and report results:

1. **Django System Check:**
   ```bash
   python manage.py check
   ```

2. **Migration Check:**
   ```bash
   python manage.py makemigrations --check --dry-run
   ```

3. **CRM-Specific Checks:**
   - **Missing CompanyFilteredManager**: Find models extending HorillaCoreModel without `CompanyFilteredManager`
   - **Missing LoginRequiredMixin**: Find CBVs that don't have `LoginRequiredMixin`
   - **Wrong model import**: Search for `from django.db import models` (should be `from horilla.db import models`)
   - **Missing AppLauncher**: Check new apps.py files for `AppLauncher` usage
   - **Missing registration.py**: Check if new models have `register_model_for_feature()`
   - **Hardcoded secrets**: Search for `sk-`, `ghp_`, `AKIA`, `password = "` in .py files
   - **XSS risks**: Search for `|safe` in .html files and `mark_safe` in .py files

Report each check as PASS / WARNING / FAIL with specific file:line references.

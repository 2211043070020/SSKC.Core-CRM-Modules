# Horilla CRM Coding Style

- Follow PEP 8. Max line length 120 chars.
- Import order: stdlib, Django, third-party, Horilla apps. Alphabetical within groups.
- Use `from horilla.db import models` (NOT `from django.db import models`).
- Models: Inherit `HorillaCoreModel`. Use `CompanyFilteredManager` as default manager.
- Views: CBV with `LoginRequiredMixin` — CRM uses class-based views exclusively.
- Use `AppLauncher` for app configuration with `auto_import_modules`, `url_prefix`, `url_module`.
- Templates: Use HTMX patterns. Use `{% load i18n %}` for all user text.
- URLs: Use `from horilla.urls import path`. Set `app_name` in every urls.py.
- Naming: snake_case for Python, snake_case for URL names, PascalCase for classes.
- Commits: `[ADD/FIX/UPDT/REMOVE] SECTION: Short description`
- No `print()` — use the `logging` module.
- Use f-strings, not `.format()` or `%`.

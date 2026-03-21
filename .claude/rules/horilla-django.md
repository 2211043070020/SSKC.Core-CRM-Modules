# Horilla CRM Django Rules

- Django 6.0.3.
- Always run `makemigrations` after model changes. Never edit migration files manually.
- Use `select_related()` for FK joins, `prefetch_related()` for M2M/reverse FK. Prevent N+1 queries.
- Use Django ORM exclusively. No raw SQL unless absolutely necessary (and only with parameterized queries).
- Register new apps via `AppLauncher` with `url_prefix` and `url_module` in apps.py.
- Use `registration.py` with `register_model_for_feature()` to enable import/export/global search.
- Use Django signals for cross-module side effects. Auto-imported via `auto_import_modules = ["signals"]`.
- Background jobs: Celery for async tasks, APScheduler for in-process jobs.
- Use `@htmx_required` decorator for views that should only respond to HTMX requests.
- Always handle the case where related objects may not exist.

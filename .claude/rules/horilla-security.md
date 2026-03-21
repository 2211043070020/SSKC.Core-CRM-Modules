# Horilla CRM Security Rules

- NEVER hardcode API keys, passwords, or secrets. Use environment variables or Django settings.
- ALWAYS validate user input via `model.clean()` and `form.clean()`.
- ALWAYS use `CompanyFilteredManager` — never bypass multi-tenant isolation.
- Use `all_objects` manager only when you explicitly need cross-company access (rare, document why).
- Respect the four-layer permission model: Model → Field → Row (OWNER_FIELDS) → Role.
- NEVER use `|safe` template filter without explicit sanitization. Use `format_html()` in Python.
- ALWAYS use parameterized ORM queries. No raw SQL. No `raw()` without params.
- ALWAYS add `{% csrf_token %}` to POST forms.
- NEVER expose stack traces or internal errors in API responses.
- ALWAYS validate file upload types and sizes before saving.
- ALWAYS use `LoginRequiredMixin` on all CBVs.
- ALWAYS use `@permission_required` or `@htmx_required` decorators where appropriate.

---
name: debug-crm-issue
description: >
  Debug bugs, errors, or unexpected behavior in the Horilla CRM codebase.
  Auto-invoked for tracebacks, permission errors, AttributeError, pipeline
  issues, or "why isn't X working" questions in CRM.
---

Step 1 — Gather context with MCP (run in parallel):
- `search_codebase` with the error message or function/class name
- `search_docs` with keywords from the traceback
- `get_signal_flow` if the bug involves post_save, automations, or currency changes
- `get_pipeline_flow` if the bug involves lead/opportunity stages or scoring

Step 2 — Check known bugs:
- Call `search_docs` with "common bugs solutions" to check if this is a documented CRM issue
- Known CRM gotcha: `HorillaUser.save()` line 292 — `set_password()` returns None; don't assign its return value

Step 3 — Verify with direct reads:
- Read the specific file:line mentioned in the traceback
- `get_url_name` if NoReverseMatch — CRM uses `app_name` namespacing: `reverse("leads:lead_list")`
- `get_model_schema` if FieldError or AttributeError
- `get_view_permissions` if getting 403 or permission-denied

CRM-specific checks before proposing fix:
- Is the model using `HorillaCoreModel`? (not `HorillaModel`)
- Is `from horilla.db import models` used? (not `django.db`)
- Is `CompanyFilteredManager` set? (not `HorillaCompanyManager`)
- Is `registration.py` with `register_model_for_feature()` present? (missing = no permissions)
- Is `AppLauncher` used in apps.py? (not plain AppConfig)

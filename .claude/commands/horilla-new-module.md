---
description: Scaffold a complete new Horilla CRM module with AppLauncher, CBV views, menu, registration, and migrations.
---

1. Ask the user for:
   - Module name (snake_case, e.g., `quotes`)
   - Brief description of the module's purpose
   - Main model name(s)
   - Key fields for each model

2. Invoke the `horilla-planner` agent to create a plan. The planner will:
   - Query the CRM MCP server for existing patterns and related models
   - Design models (HorillaCoreModel, CompanyFilteredManager, OWNER_FIELDS)
   - Design CBV views (HorillaView, HorillaListView, etc.)
   - Plan AppLauncher config, menu.py, registration.py

3. Wait for explicit user confirmation before writing any code.

4. After user confirms, use the `new-horilla-module` skill to generate:
   - apps.py (AppLauncher with auto_import_modules, url_prefix, url_module)
   - models.py (HorillaCoreModel, CompanyFilteredManager, OWNER_FIELDS)
   - forms.py (HorillaModelForm)
   - filters.py (django_filters FilterSet)
   - views.py (CBVs with LoginRequiredMixin)
   - urls.py (with app_name namespace)
   - menu.py (floating_menu and main_section_menu registration)
   - registration.py (register_model_for_feature)
   - signals.py
   - __init__.py

5. Run migrations:
   ```bash
   python manage.py makemigrations module_name
   python manage.py migrate
   ```

6. Invoke the `horilla-reviewer` agent on the generated code.

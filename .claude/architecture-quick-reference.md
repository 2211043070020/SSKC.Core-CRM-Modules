## Architecture Quick Reference

### Models
- Base class: `horilla.contrib.core.models.HorillaCoreModel`
- Multi-tenancy: `horilla.contrib.core.models.CompanyFilteredManager` (default manager, auto-filters)
- Unfiltered access: `all_objects = Manager()` (secondary manager for explicit cross-company queries)
- Import models via: `from horilla.db import models`
- Row-level access: Set `OWNER_FIELDS = ["field_name"]` on model for owner-based filtering
- Currency fields: Use `MoneyField` from django-money. Set `CURRENCY_FIELDS = ["field_name"]` for auto-conversion on company currency change
- Audit logging: `AuditlogHistoryField()` (included via HorillaCoreModel)
- Color fields: `ColorField` from django-colorfield

### Four-Layer Permission Model
1. **Model level**: `view_X`, `add_X`, `change_X`, `delete_X` + `view_own_X`, `change_own_X`
2. **Field level**: `FieldPermission` model — readonly, readwrite, hidden per user/role
3. **Row level**: `OWNER_FIELDS` on model + `OwnerFiltersetMixin`
4. **Role level**: `Role` hierarchy with `parent_role` self-FK, cascading permissions

### Views (CBV-first architecture)
```python
from django.contrib.auth.mixins import LoginRequiredMixin
from horilla.contrib.generics.views import (
    HorillaView,           # Base page view
    HorillaListView,       # List with filter, search, sort, export
    HorillaDetailView,     # Detail page
    HorillaDetailTabView,  # Tabbed detail
    HorillaSingleFormView, # Single form
    HorillaMultiFormView,  # Multi-step wizard
    HorillaNavView,        # Navigation bar
    HorillaCardView,       # Card layout
    HorillaChartView,      # Chart view (ECharts)
    HorillaKanbanView,     # Kanban board
    HorillaGroupByView,    # Group by view
    HorillaSplitView,      # Split pane view
    HorillaTimelineView,   # Timeline view
)
```

### Decorators
```python
from horilla.utils.decorators import htmx_required, permission_required
# Also: @permission_required_or_denied(perms, template_name="403.html")
# Also: @db_initialization(model=Model) for init views
```

### Forms
- `HorillaMultiStepForm`: `step_fields = {1: [...], 2: [...], 3: [...]}` with cross-step persistence
- `HorillaModelForm`: single-step with condition fields, FK/M2M validation
- `HorillaFormMixin`: field permission enforcement, Select2 widget config
- Select2 with AJAX pagination: `/generics/{app}/{model}/select2/?q=search&page=1`

### URL Pattern
```python
# In module/urls.py
from horilla.urls import path

app_name = "module_name"
urlpatterns = [
    path("module-view/", views.ModuleView.as_view(), name="module_view"),
    path("module-list/", views.ModuleListView.as_view(), name="module_list"),
    path("module-detail/<int:pk>/", views.ModuleDetailView.as_view(), name="module_detail"),
]
```

### App Configuration
```python
# module/apps.py
from horilla.apps import AppLauncher

class ModuleConfig(AppLauncher):
    default = True
    default_auto_field = "django.db.models.BigAutoField"
    name = "module_name"
    verbose_name = _("Module Name")
    auto_import_modules = ["menu", "signals", "registration"]
    url_prefix = "module/"
    url_module = "module_name.urls"
```

### Menu Registration
```python
# module/menu.py
from horilla.menu import floating_menu, main_section_menu, settings_menu

@floating_menu.register
class ModuleFloating:
    title = "Module"
    url = reverse_lazy("module:create")
    icon = "/assets/icons/module.svg"
```

### Feature Registration
```python
# module/registration.py
from horilla.registry.feature import register_model_for_feature

register_model_for_feature(
    app_label="module_name",
    model_name="MyModel",
    all=True  # Enables import, export, global search, etc.
)
```

### Signals (6 custom signals)
- Standard: `@receiver(pre_save/post_save/post_delete, sender=Model)`
- Custom CRM signals (6 total):
  - `company_currency_changed` — triggers bulk_update across Lead, Opportunity, Campaign, Forecast
  - `company_created` — initializes fiscal year, default currency
  - `pre_logout_signal` — fires before user logout
  - `pre_login_render_signal` — fires before login page render
  - `lead_stage_created` — triggers opportunity stage initialization
  - `opp_stage_created` — triggers opportunity pipeline setup
- Lead scoring: 3 handlers recalculate on ScoringRule/Criterion/Condition changes
- Campaign metrics: 6 handlers update stats on member/opportunity/lead changes
- KNOWN BUG: `HorillaUser.save()` line 292: `self.password = self.set_password(contact_number)` — set_password() returns None, overwrites the hash. Fix: remove `self.password =` assignment.

### Automation (5 trigger types — more than HR's 3)
- `HorillaAutomation`: trigger on any model (via ContentType FK, not string path like HR)
- 5 triggers: `on_create`, `on_update`, `on_create_or_update`, `on_delete`, `scheduled` (time-based)
- `AutomationCondition`: field + operator + value with AND/OR logic + order
- `AutomationRunLog`: tracks execution for dedup on scheduled automations
- Delivery: email (HorillaMailManager), notification (Channels), or both
- Uses ContentType-based universal signals (post_save/pre_delete on ALL models)
- `USE_ASYNC_AUTOMATIONS` setting for Celery async execution
- Currency cascade: `company_currency_changed` signal triggers bulk_update across Lead, Opportunity, Campaign, Forecast

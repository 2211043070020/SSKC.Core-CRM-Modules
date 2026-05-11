# Horilla CRM — Claude Code Configuration

## Project
Horilla CRM is an open-source Django CRM with modular architecture and real-time features.
- Stack: Python 3.13, Django 6.0.3, DRF, PostgreSQL, Celery + Redis, Channels (WebSockets)
- Frontend: HTMX + Tailwind CSS + Flowbite + ECharts + Select2 (AJAX) + Summernote
- Background jobs: Celery for async tasks, APScheduler for in-process jobs
- Branch: master (syncs from upstream horilla-opensource/horilla-crm)

## MCP Servers (Use BEFORE reading code files)
- CRM: http://13.202.101.41:8012/mcp — 24 tools, 2218 indexed chunks
- HR: http://13.202.101.41:8010/mcp — 23 tools, 6073 indexed chunks
- API Key: configured in .mcp.json
- Key tools: search_codebase, get_model_schema, get_app_structure,
  get_model_relationships, get_url_map, get_coding_conventions,
  get_business_logic, get_signal_flow, get_template_hierarchy,
  get_pipeline_flow, get_view_permissions, get_api_endpoints

## MCP-First Rule
ALWAYS call MCP tools before writing any code. Never guess model fields, view patterns,
or import paths. If in doubt, call `search_codebase` first.

**MCP Tool Order:**
1. `get_model_schema` — before touching any model
2. `get_url_name` — before any `reverse()` (CRM uses `app_name` namespace: `reverse("leads:lead_list")`)
3. `search_codebase` — for any pattern you're unsure about
4. `get_code_example` — for view/form/template boilerplate
5. `get_pipeline_flow` — before touching lead/opportunity stages or scoring

## Two-Codebase Rule
This is the CRM repo (Horilla-CRM-AI). If the user mentions "HR", switch to
`/Users/nikhilravi/Documents/Horilla-AI/Horilla-HR-AI`.
Never mix CRM and HR patterns:
- CRM base model: `HorillaCoreModel` — NEVER `HorillaModel`
- CRM ORM: `from horilla.db import models` — NEVER `from django.db import models`
- CRM app config: `AppLauncher` — NEVER plain `AppConfig`

## Commands
- /horilla-check — Django checks + CRM-specific linting
- /horilla-review — Code review against CRM conventions
- /horilla-new-module — Scaffold a complete new CRM module
- /horilla-migrate — Safe migration creation and validation

## Jira Integration
Projects: HR (Horilla HR), CRM (Horilla CRM), MCP (infrastructure)
- Jira MCP server configured in .mcp.json — tools available: jira_create_issue,
  jira_get_issue, jira_search, jira_add_comment, jira_transition_issue, jira_update_issue
- Use /horilla-jira skill for the full create → debug → close workflow
- Always include affected file paths + MCP context in issue descriptions
- Log debug progress as comments while working — teammates read it to pick up issues

## Skills
- /debug-crm-issue — Debug any bug or error (runs MCP search before proposing fix)
- /update-mcp-knowledge — End-of-session MCP knowledge base audit and update
- /horilla-crm-filters — Create HorillaFilterSet + OwnerFiltersetMixin filters
- /horilla-crm-api — Create ModelViewSet + Serializer + Router endpoint
- /horilla-crm-views — Configure HorillaListView/KanbanView/CardView/DetailView
- /horilla-crm-tests — Write CRMTestCase suites with multi-tenant isolation
- /horilla-crm-pipeline — Lead/opportunity stage management and scoring patterns
- /horilla-jira — Create/update/track Jira issues (bugs, tasks, debug progress)
- /horilla-fix-issue — Pick up a sprint issue (#NNN), understand via MCP, fix, and update Jira

### MCP Server Operations
- /mcp-server-status — Health check both MCP servers (health, chunks, containers, circuit breaker)
- /mcp-reindex — Trigger reindex after Horilla code changes or knowledge base updates
- /mcp-eval — Run accuracy eval suite and report grade vs baseline (HR: B+ 80.8%, CRM: A 88.9%)
- /mcp-query-test — Test a specific query against HR/CRM server and inspect retrieved chunks
- /mcp-add-bug — Document a new bug fix in common-bugs-solutions.md while context is fresh
- /mcp-golden-set — Add a regression test case to eval/golden_set.json

## Critical Rules
1. ALWAYS extend `HorillaCoreModel` (`from horilla.contrib.core.models import HorillaCoreModel`) — provides
   is_active, additional_info (JSONField), company (FK), created_at, created_by, updated_at, updated_by.
   **EXCEPTION: Company extends models.Model directly** (it IS the root entity, has its own created_at/by).
2. ALWAYS use `CompanyFilteredManager` as default manager
   (`from horilla.contrib.core.models import CompanyFilteredManager`).
   CRM also provides `all_objects = Manager()` for explicit unfiltered access.
   Use `EncryptedCharField` (not plain CharField) for storing passwords/secrets.
3. ALWAYS use `from horilla.db import models` (NOT `from django.db import models`)
4. ALWAYS use CBV with `LoginRequiredMixin` — CRM uses class-based views exclusively
5. Use `AppLauncher` (`from horilla.apps import AppLauncher`) for app configuration
6. Templates MUST extend the appropriate base template
7. Use `{% load i18n %}` and `{% trans %}` for all user-visible text
8. Use HTMX (hx-get, hx-post, hx-target) for dynamic content
9. Commit format: `[ADD/FIX/UPDT/REMOVE] SECTION: description`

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

## New CRM App Checklist (MUST have all these files)
Every new CRM app MUST include:
- `models.py` — extending `HorillaCoreModel`, with `OWNER_FIELDS` if there's an assigned user FK, `CURRENCY_FIELDS` if there's a `MoneyField`
- `views.py` — CBVs from `horilla.contrib.generics.views` with `LoginRequiredMixin`
- `forms.py` — `HorillaModelForm` or `HorillaMultiStepForm` (NOT bare `ModelForm`)
- `urls.py` — with `app_name` for namespacing
- `apps.py` — `AppLauncher` (NOT plain `AppConfig`) with `auto_import_modules`
- `menu.py` — `@floating_menu.register` + `@main_section_menu.register`
- `registration.py` — `register_model_for_feature()` — WITHOUT THIS, THE MODEL HAS NO PERMISSIONS
- `signals.py` — auto-imported by AppLauncher
- `api/` — `views.py` (ModelViewSet), `serializers.py`, `urls.py` (Router)

::: CRITICAL: Missing `registration.py` means the model has NO permissions in the 4-layer system.

## Key Differences from Horilla HR
| Aspect | HR | CRM |
|--------|-----|-----|
| Django version | 5.2 | 6.0.3 |
| Base model | `HorillaModel` | `HorillaCoreModel` |
| Company manager | `HorillaCompanyManager` | `CompanyFilteredManager` |
| Unfiltered access | `objects.entire()` | `all_objects` manager |
| Model imports | `from django.db import models` | `from horilla.db import models` |
| View pattern | FBV + decorators (primary) | CBV with mixins (primary) |
| App config | Standard Django AppConfig | `AppLauncher` with auto-import |
| Menu system | `sidebar.py` | `menu.py` with `@floating_menu.register` |
| Feature registration | Manual URL includes | `registration.py` with `register_model_for_feature` |
| Charts | ApexCharts | ECharts |
| Real-time | Not used | Channels + WebSockets |
| Permissions | 2-layer (model + row) | 4-layer (model + field + row + role) |

## Core CRM Apps

**v1.10+ namespace.** Platform apps live under `horilla.contrib.*` (Python module path) with short `app_label`s (`core`, `generics`, etc.). Permission strings, FK content-type strings, and ORM `apps.get_model()` use the **short label**; Python `import` uses the full **module path**. See `docs/upgrade-1.10-contrib-layer.md`.

Platform apps (Python path → app_label):
- `horilla.contrib.core` (label: `core`) — Base models, managers, utilities
- `horilla.contrib.generics` (label: `generics`) — CBV framework, filter panel, card/kanban/timeline views
- `horilla.contrib.dashboard` (label: `dashboard`) — Dashboard framework with KPIs and charts
- `horilla.contrib.reports` (label: `reports`) — Report builder
- `horilla.contrib.mail` (label: `mail`) — Email integration
- `horilla.contrib.automations` (label: `automations`) — Workflow automations with scheduled tasks
- `horilla.contrib.activity` (label: `activity`) — Activity tracking
- `horilla.contrib.calendar` (label: `calendar`) — Calendar integration
- `horilla.contrib.theme` (label: `theme`) — Theme management with dynamic Tailwind config
- `horilla.contrib.notifications` (label: `notifications`) — Real-time notifications via Channels
- `horilla.contrib.duplicates` (label: `duplicates`) — Duplicate detection
- `horilla.contrib.keys` (label: `keys`) — API key management
- `horilla.contrib.utils` (label: `utils`) — Shared utilities + middlewares
- `horilla.contrib.process.approvals` / `horilla.contrib.process.reviews` — Process engine
- `horilla.contrib.cadences` — Sequenced outreach

Business/vertical apps (at project root, NOT in contrib):
- `horilla_crm.leads` — Lead management, scoring, pipeline
- `horilla_crm.opportunities` — Opportunity tracking, stages
- `horilla_crm.contacts` — Contact management
- `horilla_crm.accounts` — Account/company management
- `horilla_crm.campaigns` — Campaign management
- `horilla_crm.forecast` — Forecasting with ECharts

---
name: new-horilla-crm-module
description: >
  Step-by-step guide to scaffold a complete new Horilla CRM module with models,
  views, forms, URLs, app config, menu, registration, and migrations.
  Invoke when user says "create a new module", "add a new app", "build a new feature".
---

# Creating a New Horilla CRM Module

Before starting, query the CRM MCP server:
- `get_coding_conventions` — learn current project patterns
- `get_app_structure` on a similar existing module (e.g., `horilla_crm.leads`)
- `get_model_schema` on related models

## Step 1: Create the App Directory

```bash
mkdir -p horilla_crm/module_name
```

## Step 2: apps.py (AppLauncher)

```python
from django.utils.translation import gettext_lazy as _
from horilla.apps import AppLauncher


class ModuleNameConfig(AppLauncher):
    default = True
    default_auto_field = "django.db.models.BigAutoField"
    name = "horilla_crm.module_name"
    verbose_name = _("Module Name")

    auto_import_modules = [
        "menu",
        "signals",
        "registration",
    ]

    url_prefix = "module-name/"
    url_module = "horilla_crm.module_name.urls"
```

## Step 3: models.py

```python
from horilla.db import models  # NOT from django.db
from django.utils.translation import gettext_lazy as _
from django.conf import settings

from horilla.contrib.core.models import HorillaCoreModel, CompanyFilteredManager


class MyModel(HorillaCoreModel):
    """
    MyModel description.
    HorillaCoreModel provides: is_active, additional_info (JSONField),
    company (FK), created_at, created_by, updated_at, updated_by,
    AuditlogHistoryField
    """

    name = models.CharField(max_length=255, verbose_name=_("Name"))
    description = models.TextField(null=True, blank=True, verbose_name=_("Description"))
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="my_models",
        verbose_name=_("Owner"),
    )

    # Multi-tenancy — auto-filters by company
    objects = CompanyFilteredManager()
    all_objects = models.Manager()  # Explicit unfiltered access

    # Row-level access control
    OWNER_FIELDS = ["owner"]

    # If using MoneyField:
    # CURRENCY_FIELDS = ["amount"]

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("My Model")
        verbose_name_plural = _("My Models")

    def __str__(self):
        return self.name
```

## Step 4: forms.py

```python
from horilla.db import models
from django.utils.translation import gettext_lazy as _
from horilla.contrib.generics.forms import HorillaModelForm
from horilla_crm.module_name.models import MyModel


class MyModelForm(HorillaModelForm):
    class Meta:
        model = MyModel
        fields = ["name", "description", "owner"]

    def clean(self):
        cleaned_data = super().clean()
        # Custom validation
        return cleaned_data
```

## Step 5: filters.py

```python
import django_filters
from horilla_crm.module_name.models import MyModel


class MyModelFilter(django_filters.FilterSet):
    name = django_filters.CharFilter(lookup_expr="icontains")

    class Meta:
        model = MyModel
        fields = ["name", "owner", "is_active"]
```

## Step 6: views.py (CBV Pattern)

```python
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from horilla.utils.decorators import htmx_required

from horilla.contrib.generics.views import (
    HorillaView,
    HorillaNavView,
    HorillaListView,
    HorillaDetailView,
    HorillaSingleFormView,
)
from horilla_crm.module_name.models import MyModel
from horilla_crm.module_name.forms import MyModelForm
from horilla_crm.module_name.filters import MyModelFilter


class MyModelView(LoginRequiredMixin, HorillaView):
    """Main page for MyModel."""
    nav_url = "module_name:my_model_navbar"
    list_url = "module_name:my_model_list"


@method_decorator(htmx_required, name="dispatch")
class MyModelNavbar(LoginRequiredMixin, HorillaNavView):
    """Navigation bar for MyModel."""
    nav_url = "module_name:my_model_navbar"
    list_url = "module_name:my_model_list"
    create_url = "module_name:my_model_create"


@method_decorator(htmx_required, name="dispatch")
class MyModelListView(LoginRequiredMixin, HorillaListView):
    """List view with filtering, search, export."""
    model = MyModel
    filter_class = MyModelFilter


@method_decorator(htmx_required, name="dispatch")
class MyModelDetailView(LoginRequiredMixin, HorillaDetailView):
    """Detail view with tabs."""
    model = MyModel


class MyModelCreateView(LoginRequiredMixin, HorillaSingleFormView):
    """Create form."""
    model = MyModel
    form_class = MyModelForm
```

## Step 7: urls.py

```python
from horilla.urls import path
from horilla_crm.module_name import views

app_name = "module_name"

urlpatterns = [
    path("", views.MyModelView.as_view(), name="my_model_view"),
    path("navbar/", views.MyModelNavbar.as_view(), name="my_model_navbar"),
    path("list/", views.MyModelListView.as_view(), name="my_model_list"),
    path("create/", views.MyModelCreateView.as_view(), name="my_model_create"),
    path("detail/<int:pk>/", views.MyModelDetailView.as_view(), name="my_model_detail"),
]
```

## Step 8: menu.py

```python
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from horilla.menu import floating_menu, main_section_menu
from horilla_crm.module_name.models import MyModel


@floating_menu.register
class MyModelFloating:
    title = MyModel()._meta.verbose_name
    url = reverse_lazy("module_name:my_model_create")
    icon = "/assets/icons/module.svg"
    order = 10


@main_section_menu.register
class MyModelMenu:
    title = _("Module Name")
    icon = "/assets/icons/module.svg"
    url = reverse_lazy("module_name:my_model_view")
    order = 10
```

## Step 9: registration.py

```python
from horilla.registry.feature import register_model_for_feature

register_model_for_feature(
    app_label="module_name",
    model_name="MyModel",
    all=True,  # Enables import_data, export_data, global_search, recycle_bin
)
```

## Step 10: signals.py

```python
# Create empty or add signal handlers
```

## Step 11: __init__.py

```python
# horilla_crm/module_name/__init__.py
default_app_config = "horilla_crm.module_name.apps.ModuleNameConfig"
```

## Step 12: Migrations

```bash
python manage.py makemigrations module_name
python manage.py migrate
```

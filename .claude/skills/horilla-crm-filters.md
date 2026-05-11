---
name: horilla-crm-filters
description: >
  Horilla CRM filter class patterns using HorillaFilterSet and OwnerFiltersetMixin.
  Invoke when user says "filter", "search", "FilterSet", or "django-filters" in CRM context.
---

# CRM Filter Patterns

## MCP Tools to Call First

1. `get_model_schema` — check field names before using `field_name=`
2. `search_codebase` with "{module} FilterSet" — find existing filter patterns in the same module
3. `get_form_validation` — check if the model has custom validation filters must respect

## Base Imports (CRM-specific)

```python
from horilla.contrib.generics.filters import HorillaFilterSet
from horilla.contrib.core.mixins import OwnerFiltersetMixin
```

**Never use** `from horilla.filters import FilterSet` — that's the HR import path.

## Standard Filter (no owner filtering)

```python
from horilla.contrib.generics.filters import HorillaFilterSet
from .models import MyModel


class MyModelFilter(HorillaFilterSet):
    class Meta:
        model = MyModel
        fields = "__all__"
        exclude = ["additional_info"]         # always exclude JSONField
        search_fields = ["name", "email"]     # fields for full-text search
```

## Owner-Filtered (row-level access)

Use `OwnerFiltersetMixin` when the model has `OWNER_FIELDS`:

```python
from horilla.contrib.core.mixins import OwnerFiltersetMixin
from horilla.contrib.generics.filters import HorillaFilterSet
from .models import Lead


class LeadFilter(OwnerFiltersetMixin, HorillaFilterSet):
    """Lead filter — respects OWNER_FIELDS = ['lead_owner'] on Lead model."""

    class Meta:
        model = Lead
        fields = "__all__"
        exclude = ["additional_info", "is_convert", "message_id"]
        search_fields = ["first_name", "email", "title"]
```

`OwnerFiltersetMixin` must come **before** `HorillaFilterSet` in MRO.

## Custom Filter Method

```python
import django_filters
from horilla.contrib.generics.filters import HorillaFilterSet


class OpportunityFilter(HorillaFilterSet):
    amount_min = django_filters.NumberFilter(field_name="amount", lookup_expr="gte")
    amount_max = django_filters.NumberFilter(field_name="amount", lookup_expr="lte")
    stage_name = django_filters.CharFilter(method="filter_by_stage")

    def filter_by_stage(self, queryset, name, value):
        return queryset.filter(stage__name__icontains=value)

    class Meta:
        model = Opportunity
        fields = "__all__"
        exclude = ["additional_info"]
        search_fields = ["name", "account__name"]
```

## Connecting to HorillaListView

```python
from horilla.contrib.generics.views import HorillaListView
from .filters import MyModelFilter
from .models import MyModel


class MyModelListView(LoginRequiredMixin, HorillaListView):
    model = MyModel
    filter_class = MyModelFilter
```

## Key Rules

- Always `exclude = ["additional_info"]` — it's a JSONField on every HorillaCoreModel that breaks filter generation
- `search_fields` in Meta defines which fields the global search box queries
- `OwnerFiltersetMixin` uses `OWNER_FIELDS` from the model — verify the model has them before using the mixin

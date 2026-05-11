---
name: horilla-crm-model-patterns
description: >
  Horilla CRM model design patterns including HorillaCoreModel,
  CompanyFilteredManager, OWNER_FIELDS, CURRENCY_FIELDS, MoneyField,
  and GenericForeignKey. Invoke when user says "create model", "add field",
  "model design", "database design".
---

# Horilla CRM Model Patterns

## Base Class: HorillaCoreModel

Every CRM model MUST inherit from `horilla.contrib.core.models.HorillaCoreModel`. It provides:

| Field | Type | Purpose |
|-------|------|---------|
| `is_active` | BooleanField | Soft delete support |
| `additional_info` | JSONField | Flexible extra data storage |
| `company` | FK to Company | Multi-tenant isolation |
| `created_at` | DateTimeField | Auto-set on creation |
| `created_by` | FK to User | Auto-set via middleware |
| `updated_at` | DateTimeField | Auto-set on save |
| `updated_by` | FK to User | Auto-set on save |

Plus: `AuditlogHistoryField` for automatic change tracking.

## Import Pattern

Always use Horilla's model wrapper:

```python
from horilla.db import models  # NOT from django.db import models
```

## Company Manager + Unfiltered Access

```python
from horilla.contrib.core.models import HorillaCoreModel, CompanyFilteredManager

class MyModel(HorillaCoreModel):
    objects = CompanyFilteredManager()   # Default — auto-filters by company
    all_objects = models.Manager()       # Secondary — explicit unfiltered access
```

- `MyModel.objects.all()` → company-filtered
- `MyModel.all_objects.all()` → all records across companies (use sparingly)

## OWNER_FIELDS (Row-Level Access)

Controls which users can see/edit specific rows:

```python
class Lead(HorillaCoreModel):
    lead_owner = models.ForeignKey(settings.AUTH_USER_MODEL, ...)

    OWNER_FIELDS = ["lead_owner"]  # Only owner (or users with view perm) can see
```

Used by `OwnerFiltersetMixin` in views to automatically filter querysets.

## CURRENCY_FIELDS (Auto Currency Conversion)

For models with `MoneyField` that should auto-convert when company currency changes:

```python
from djmoney.models.fields import MoneyField

class Opportunity(HorillaCoreModel):
    amount = MoneyField(max_digits=14, decimal_places=2, default_currency="USD")

    CURRENCY_FIELDS = ["amount"]  # Auto-converts on company_currency_changed signal
```

## Color Fields

```python
from colorfield.fields import ColorField

class Stage(HorillaCoreModel):
    color = ColorField(default="#E54F38")
```

## GenericForeignKey Pattern

For models that can relate to any other model:

```python
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

class Activity(HorillaCoreModel):
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey("content_type", "object_id")
```

## Self-Referential Hierarchy

```python
class Account(HorillaCoreModel):
    parent_account = models.ForeignKey(
        "self", on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="child_accounts",
    )
```

## Model Choices

```python
class LeadSource(models.TextChoices):
    WEB = "web", _("Web")
    EMAIL = "email", _("Email")
    REFERRAL = "referral", _("Referral")
    COLD_CALL = "cold_call", _("Cold Call")

lead_source = models.CharField(
    max_length=20,
    choices=LeadSource.choices,
    default=LeadSource.WEB,
)
```

## Meta Class

```python
class Meta:
    ordering = ["-created_at"]
    verbose_name = _("Lead")
    verbose_name_plural = _("Leads")
    permissions = [
        ("can_convert_lead", _("Can convert lead to opportunity")),
    ]
```

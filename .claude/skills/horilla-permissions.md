---
name: horilla-crm-permissions
description: >
  Horilla CRM permission and access control patterns including four-layer
  model, CBV mixins, OWNER_FIELDS, field permissions, and role hierarchy.
  Invoke when user says "permission", "access control", "who can access".
---

# Horilla CRM Permissions

## CBV Permission Pattern

CRM uses `LoginRequiredMixin` on all views:

```python
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils.decorators import method_decorator
from horilla.utils.decorators import htmx_required, permission_required

class MyModelView(LoginRequiredMixin, HorillaView):
    """Main page — any authenticated user."""
    pass

@method_decorator(htmx_required, name="dispatch")
class MyModelListView(LoginRequiredMixin, HorillaListView):
    """List — HTMX only, any authenticated user."""
    model = MyModel
    filter_class = MyModelFilter

@method_decorator(permission_required("module.change_mymodel"), name="dispatch")
class MyModelEditView(LoginRequiredMixin, HorillaSingleFormView):
    """Edit — requires specific permission."""
    model = MyModel
    form_class = MyModelForm
```

## Decorators

From `horilla.utils.decorators`:

```python
from horilla.utils.decorators import (
    htmx_required,                    # Rejects non-HTMX requests
    permission_required,               # Silent rejection for HTMX fragments
    permission_required_or_denied,     # Renders 403 template
    db_initialization,                 # Guards init views
)
```

## Four-Layer Permission Model

### Layer 1: Model Permissions
```python
class Meta:
    permissions = [
        ("can_convert_lead", "Can convert lead to opportunity"),
        ("can_bulk_assign", "Can bulk assign leads"),
    ]
```

Check in views:
```python
if request.user.has_perm("leads.can_convert_lead"):
    # convert logic
```

### Layer 2: Field Permissions
Controlled by `FieldPermission` model — configured via admin UI:
- `readonly` — user sees field but can't edit
- `readwrite` — full access
- `hidden` — field not rendered in forms/views

`HorillaFormMixin` auto-enforces field permissions in forms.

### Layer 3: Row-Level Access (OWNER_FIELDS)
```python
class Lead(HorillaCoreModel):
    lead_owner = models.ForeignKey(settings.AUTH_USER_MODEL, ...)
    OWNER_FIELDS = ["lead_owner"]
```

`OwnerFiltersetMixin` in views auto-filters queryset:
- Users with `view_lead` perm → see all leads in their company
- Users with `view_own_lead` perm → see only leads they own

### Layer 4: Role Hierarchy
```python
class Role(HorillaCoreModel):
    name = models.CharField(max_length=255)
    parent_role = models.ForeignKey("self", null=True, blank=True, ...)
```

Permissions cascade: child roles inherit parent role permissions.

## API Permissions

```python
from rest_framework.permissions import IsAuthenticated

class MyModelViewSet(ModelViewSet):
    permission_classes = [IsAuthenticated, IsCompanyMember]

    def get_queryset(self):
        return MyModel.objects.all()  # CompanyFilteredManager handles isolation
```

## Check Permissions in Templates

```html
{% load horilla_tags %}
{% has_perm "leads.can_convert_lead" as can_convert %}
{% if can_convert %}
    <button>Convert to Opportunity</button>
{% endif %}
```

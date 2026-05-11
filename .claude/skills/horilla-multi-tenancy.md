---
name: horilla-crm-multi-tenancy
description: >
  Horilla CRM multi-tenancy patterns including CompanyFilteredManager,
  four-layer permissions, OWNER_FIELDS, and cross-tenant prevention.
  Invoke when user says "company filter", "multi-tenant", "data isolation".
---

# Horilla CRM Multi-Tenancy

## How It Works

1. User logs in → middleware stores selected company in `request.session`
2. `CompanyFilteredManager.get_queryset()` reads session and filters by company
3. All queries via `objects.all()` / `objects.filter()` automatically filter by company
4. Users NEVER see data from other companies
5. `show_all_companies` session flag allows superusers to see across companies

## The Manager

```python
from horilla.contrib.core.models import CompanyFilteredManager

class MyModel(HorillaCoreModel):
    objects = CompanyFilteredManager()   # Default — auto-filters
    all_objects = models.Manager()       # Unfiltered — use sparingly
```

## Common Mistakes to Avoid

1. **NEVER use only `all_objects` for regular queries:**
   ```python
   # BAD — bypasses company filter
   qs = MyModel.all_objects.all()

   # GOOD — auto-filtered
   qs = MyModel.objects.all()
   ```

2. **NEVER pass company from URL parameters:**
   ```python
   # BAD — user can manipulate URL
   company = request.GET.get("company_id")
   qs = MyModel.objects.filter(company_id=company)

   # GOOD — company from session automatically
   qs = MyModel.objects.all()
   ```

3. **ALWAYS use the filtered manager in CBV `get_queryset()`:**
   ```python
   class MyModelListView(LoginRequiredMixin, HorillaListView):
       model = MyModel  # Uses CompanyFilteredManager automatically
   ```

## Four-Layer Permission Model

CRM has a more granular permission system than HR:

### Layer 1: Model Permissions
Standard Django: `view_X`, `add_X`, `change_X`, `delete_X`
Plus CRM additions: `view_own_X`, `change_own_X`

### Layer 2: Field Permissions
`FieldPermission` model controls per-field access:
- `readonly` — user can see but not edit
- `readwrite` — full access
- `hidden` — field not visible

### Layer 3: Row-Level Access (OWNER_FIELDS)
```python
class Lead(HorillaCoreModel):
    lead_owner = models.ForeignKey(settings.AUTH_USER_MODEL, ...)
    OWNER_FIELDS = ["lead_owner"]
```
Combined with `OwnerFiltersetMixin`, only the owner (or users with explicit view permission) can see the record.

### Layer 4: Role Hierarchy
```python
class Role(HorillaCoreModel):
    parent_role = models.ForeignKey("self", ...)
```
Permissions cascade from parent roles to child roles.

## Superuser Exception

Superusers see ALL data across companies. `show_all_companies` session flag extends this to see data across all companies without being superuser.

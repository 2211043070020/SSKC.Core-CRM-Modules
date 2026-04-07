---
name: horilla-crm-api
description: >
  Create a complete Horilla CRM DRF API endpoint: ModelViewSet with SearchFilterMixin,
  BulkOperationsMixin, Serializer, and URL Router. Invoke when user says "API",
  "ViewSet", "serializer", "DRF", or "REST" in CRM context.
---

# CRM API Endpoint Pattern

Always create all 3 files together: viewset + serializer + url router entry.

## MCP Tools to Call First

1. `get_api_endpoints` — check what endpoints already exist for this module
2. `get_model_schema` — exact field names before writing serializer
3. `search_codebase` with "{module} ViewSet" — find existing API patterns

## File Locations

```
horilla_crm/{module}/api/
├── views.py          ← ViewSet here
├── serializers.py    ← Serializer here
├── urls.py           ← Router here
└── docs.py           ← Swagger doc constants (optional)
```

Register in module's `apps.py` via `url_prefix` or in root `horilla_crm/api/urls.py`.

## ViewSet Pattern

```python
# horilla_crm/{module}/api/views.py
from drf_yasg.utils import swagger_auto_schema
from rest_framework import permissions, viewsets
from rest_framework.response import Response

from horilla_core.api.mixins import BulkOperationsMixin, SearchFilterMixin
from horilla_core.api.permissions import IsCompanyMember
from .serializers import MyModelSerializer
from ..models import MyModel


class MyModelViewSet(SearchFilterMixin, BulkOperationsMixin, viewsets.ModelViewSet):
    """ViewSet for MyModel."""

    queryset = MyModel.objects.all()
    serializer_class = MyModelSerializer
    permission_classes = [permissions.IsAuthenticated, IsCompanyMember]

    def get_queryset(self):
        """Apply owner-based filtering if model has OWNER_FIELDS."""
        qs = super().get_queryset()
        # Owner filtering (only if model has OWNER_FIELDS):
        # if not self.request.user.has_perm("module.view_all_mymodel"):
        #     qs = qs.filter(owner_field=self.request.user)
        return qs

    def perform_create(self, serializer):
        """Auto-set company from middleware."""
        from horilla_utils.middlewares import _thread_local
        company = getattr(getattr(_thread_local, "request", None), "active_company", None)
        serializer.save(company=company)
```

## SearchFilterMixin

Adds `?search=term` query param that searches across `search_fields` defined in the FilterSet:

```python
class MyModelViewSet(SearchFilterMixin, ...):
    # search_fields can be overridden here or comes from filter_class
    search_fields = ["name", "email", "title"]
```

## BulkOperationsMixin

Adds two extra actions automatically:
- `POST /my-model/bulk-update/` — `{"ids": [...], "data": {...}}`
- `POST /my-model/bulk-delete/` — `{"ids": [...]}`

No extra code needed — included via the mixin.

## Serializer Pattern

```python
# horilla_crm/{module}/api/serializers.py
from rest_framework import serializers
from ..models import MyModel


class MyModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MyModel
        fields = "__all__"
        read_only_fields = ["company", "created_at", "updated_at"]

    def validate(self, data):
        # Mirror model clean() logic
        return data
```

## URL Router

```python
# horilla_crm/{module}/api/urls.py
from rest_framework.routers import DefaultRouter
from .views import MyModelViewSet

router = DefaultRouter()
router.register(r"my-model", MyModelViewSet, basename="my-model")

urlpatterns = router.urls
```

Include in root CRM API urls:
```python
# horilla_crm/api/urls.py (or equivalent)
path("module/", include("horilla_crm.module.api.urls")),
```

## Swagger Documentation

```python
from horilla_core.api.docs import BULK_DELETE_DOCS, BULK_UPDATE_DOCS

class MyModelViewSet(...):
    @swagger_auto_schema(**BULK_UPDATE_DOCS)
    @action(detail=False, methods=["post"], url_path="bulk-update")
    def bulk_update(self, request):
        return super().bulk_update(request)
```

## IsCompanyMember

`IsCompanyMember` automatically verifies the requested object belongs to the user's
active company. Always include it alongside `IsAuthenticated`.

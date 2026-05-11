---
name: horilla-crm-tests
description: >
  Write Django test suites for Horilla CRM using CRMTestCase, FactoryBoy factories,
  multi-tenant isolation tests, and API tests. Invoke when user says "test",
  "TestCase", "write tests", "test coverage", or "unit test" in CRM context.
---

# CRM Test Patterns

## MCP Tools to Call First

1. `get_model_schema` — get required fields for factories
2. `get_view_permissions` — permission strings for permission tests
3. `search_codebase` with "{module} CRMTestCase" — find existing test patterns

## CRMTestCase (Always Use This — Not TestCase)

```python
from horilla.contrib.core.tests.base import CRMTestCase
```

`CRMTestCase` provides:
- `self.company` — Company A
- `self.company_b` — Company B (for isolation tests)
- `self.admin_user` — superuser
- `self.regular_user` — non-admin user
- `_thread_local.request` mocked with `active_company`

**Never use** `django.test.TestCase` directly for CRM model tests — `CompanyFilteredManager`
reads `_thread_local.request.active_company` which must be set up by `CRMTestCase`.

## Factory Pattern (Use FactoryBoy)

```python
# horilla_crm/{module}/tests/factories.py
import factory
from horilla.contrib.core.tests.factories import CompanyFactory, UserFactory
from ..models import MyModel


class MyModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = MyModel

    name = factory.Sequence(lambda n: f"My Model {n}")
    owner = factory.SubFactory(UserFactory)
    company = factory.SubFactory(CompanyFactory)
```

## Model Tests

```python
from django.test import SimpleTestCase
from horilla.contrib.core.tests.base import CRMTestCase
from horilla_crm.leads.tests.factories import LeadFactory, LeadStatusFactory


class MyModelCreateTests(CRMTestCase):
    def test_create(self):
        obj = MyModelFactory(company=self.company)
        self.assertIsNotNone(obj.pk)

    def test_str(self):
        obj = MyModelFactory(name="Test Object", company=self.company)
        self.assertEqual(str(obj), "Test Object")

    def test_defaults(self):
        obj = MyModelFactory(company=self.company)
        self.assertTrue(obj.is_active)   # HorillaCoreModel default
```

## Multi-Tenant Isolation Tests

```python
class MultiTenantIsolationTest(CRMTestCase):
    def test_company_a_cannot_see_company_b_records(self):
        """CompanyFilteredManager filters by active_company."""
        from horilla.contrib.utils.middlewares import _thread_local

        # Create record under company B
        obj_b = MyModelFactory(company=self.company_b)

        # Set active company to A
        _thread_local.request.active_company = self.company

        # CompanyFilteredManager should NOT return company B's records
        qs = MyModel.objects.all()
        self.assertNotIn(obj_b, qs)

    def test_all_objects_bypasses_company_filter(self):
        """all_objects manager returns cross-company records."""
        obj_b = MyModelFactory(company=self.company_b)
        all_qs = MyModel.all_objects.all()
        self.assertIn(obj_b, all_qs)
```

## View Tests

```python
class MyModelViewTest(CRMTestCase):
    def setUp(self):
        self.client.force_login(self.admin_user)

    def test_list_view_returns_200(self):
        response = self.client.get("/crm/module/list/")
        self.assertEqual(response.status_code, 200)

    def test_htmx_fragment_requires_htmx_header(self):
        # Without HX-Request header — should return 400
        response = self.client.get("/crm/module/fragment/")
        self.assertEqual(response.status_code, 400)

    def test_htmx_fragment_works_with_header(self):
        response = self.client.get(
            "/crm/module/fragment/",
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
```

## API Tests

```python
from rest_framework.test import APITestCase, APIClient

class MyModelAPITest(CRMTestCase):
    def setUp(self):
        self.api_client = APIClient()
        self.api_client.force_authenticate(user=self.admin_user)

    def test_list_returns_200(self):
        response = self.api_client.get("/api/crm/module/my-model/")
        self.assertEqual(response.status_code, 200)

    def test_create_returns_201(self):
        data = {"name": "Test", "company": self.company.id}
        response = self.api_client.post("/api/crm/module/my-model/", data)
        self.assertEqual(response.status_code, 201)

    def test_unauthenticated_returns_401(self):
        self.api_client.force_authenticate(user=None)
        response = self.api_client.get("/api/crm/module/my-model/")
        self.assertEqual(response.status_code, 401)
```

## Running Tests

```bash
# All CRM tests
python manage.py test --verbosity=2

# Single module
python manage.py test horilla_crm.leads --verbosity=2

# With coverage
coverage run manage.py test horilla_crm
coverage report --include="horilla_crm/*"
```

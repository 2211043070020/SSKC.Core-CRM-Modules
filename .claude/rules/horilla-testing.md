# Horilla CRM Testing Rules

- Write tests for all new features. Target 80%+ coverage for new code.
- Use Django `TestCase` for database tests, `SimpleTestCase` for logic-only tests.
- Test multi-tenancy: Verify company A's user cannot see company B's data via `CompanyFilteredManager`.
- Test permissions: Test all four layers — model perms, field perms, OWNER_FIELDS row access, role hierarchy.
- Test edge cases: Empty querysets, missing required fields, invalid currency conversions.
- For API tests, use DRF's `APITestCase` with `force_authenticate()`.
- Run tests before PR: `python manage.py test --verbosity=2`

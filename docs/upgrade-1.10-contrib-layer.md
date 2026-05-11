# Horilla CRM v1.10 — `horilla.contrib` Platform Layer

> Upstream commit `950a0080` (Apr–May 2026). **1,804 files changed, +12k / −22k lines.**
> Local merge commit: `0e9b0967` on `crm-index/main`.

This is a study of the upstream refactor and a practical upgrade
checklist for existing CRM installs.

---

## 1. What changed and why

Pre-1.10, fifteen platform/library apps sat at the project root as
`horilla_activity/`, `horilla_automations/`, `horilla_core/`, etc. Each
acted like a Django app, with its own `app_label` matching the
directory name (`horilla_activity`, `horilla_automations`, etc.).

Post-1.10, every one of those apps has moved into a single
`horilla.contrib.*` Python namespace, **and** had its Django
`app_label` shortened by dropping the `horilla_` prefix:

| Pre-1.10 (root)         | Post-1.10 (contrib)                  | New `app_label` |
| ----------------------- | ------------------------------------ | --------------- |
| `horilla_activity/`     | `horilla/contrib/activity/`          | `activity`      |
| `horilla_automations/`  | `horilla/contrib/automations/`       | `automations`   |
| `horilla_cadences/`     | `horilla/contrib/cadences/`          | `cadences`      |
| `horilla_calendar/`     | `horilla/contrib/calendar/`          | `calendar`      |
| `horilla_core/`         | `horilla/contrib/core/`              | `core`          |
| `horilla_dashboard/`    | `horilla/contrib/dashboard/`         | `dashboard`     |
| `horilla_duplicates/`   | `horilla/contrib/duplicates/`        | `duplicates`    |
| `horilla_generics/`     | `horilla/contrib/generics/`          | `generics`      |
| `horilla_keys/`         | `horilla/contrib/keys/`              | `keys`          |
| `horilla_mail/`         | `horilla/contrib/mail/`              | `mail`          |
| `horilla_notifications/`| `horilla/contrib/notifications/`     | `notifications` |
| `horilla_processes/`    | `horilla/contrib/process/{approvals,reviews}/` | `approvals`, `reviews` |
| `horilla_reports/`      | `horilla/contrib/reports/`           | `reports`       |
| `horilla_theme/`        | `horilla/contrib/theme/`             | `theme`         |
| `horilla_utils/`        | `horilla/contrib/utils/`             | `utils`         |

Each `AppConfig` now looks like:

```python
# horilla/contrib/core/apps.py
name  = "horilla.contrib.core"
label = "core"
```

The `name` is the Python module path; the `label` is what Django uses
in `django_migrations.app`, `django_content_type.app_label`, FK
references in `GenericForeignKey` content-type strings, permission
strings (`<app_label>.<codename>`), etc.

### Why this mattered to upstream

1. **Mirrors Django's own `django.contrib.*` convention** — `auth`,
   `admin`, `sessions`, `contenttypes` etc. live in `django.contrib`.
   Horilla now does the same for its platform-level support apps.
2. **Shortens permission strings.** `horilla_core.view_horillauser` →
   `core.view_horillauser`.
3. **Separates "platform" from "vertical/business" apps.** Business
   apps like `horilla_crm/`, `horilla_marketing/`, etc. stay at the
   root. Library apps get the contrib namespace.
4. **Makes the `horilla` package self-contained as a redistributable
   library** — everything a third-party project would need to depend
   on now sits under `horilla.*`.

### New supporting infrastructure

| File                                | Role                                                                                                                  |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| `horilla/__version__.py`            | Package metadata — `__version__ = "1.10.0"`, module name, release notes, icons                                        |
| `horilla/apps/__init__.py`          | Per-app config helpers used by AppLauncher                                                                            |
| `horilla/registry/asset_registry.py`| Static-asset registration (icons, themes, etc.) keyed by app_label                                                    |
| `horilla/registry/feature.py`       | 807-line feature registry (filters, columns, exports, kanban groupers, etc.) keyed by the new short labels            |
| `horilla/utils/version.py`          | Version comparison helpers used by the new migration tooling                                                          |
| `horilla/utils/decorators/wrapper.py`| New decorator helpers                                                                                                |
| `sync_db/`                          | One-shot management command that migrates existing DBs from `horilla_X` labels to `X`                                 |

### Settings changes

`horilla/settings/base.py` INSTALLED_APPS now references the new
dotted paths:

```python
INSTALLED_APPS = [
    "horilla.contrib.core",
    "horilla.contrib.generics",
    "horilla.contrib.reports",
    "horilla.contrib.dashboard",
    "horilla.contrib.utils",
    "horilla.contrib.notifications",
    "horilla.contrib.mail",
    "horilla.contrib.automations",
    "horilla.contrib.activity",
    "horilla.contrib.calendar",
    "horilla.contrib.keys",
    "horilla.contrib.theme",
    "horilla.contrib.duplicates",
    "horilla.contrib.process.approvals",
    "horilla.contrib.process.reviews",
    "horilla.contrib.cadences",
    # ...business apps unchanged...
]
```

Middleware paths and the email backend follow suit:

```python
"horilla.contrib.core.middlewares.TimezoneMiddleware",
"horilla.contrib.core.middlewares.ActiveCompanyMiddleware",
# ...
EMAIL_BACKEND = "horilla.contrib.mail.backends.HorillaDefaultMailBackend"
```

---

## 2. The upgrade path for existing installs

This is the **breaking part of the release**. An existing DB is full
of references that point at the old `horilla_*` labels — migration
records, ContentTypes, audit logs, custom string fields in models
like `KanbanGroupBy.app_label`. Without remediation, the post-merge
Django startup will fail because every migration in `django_migrations`
is recorded under an `app` value that no longer matches any installed
app.

The migration tool is **`python manage.py sync_db`**, defined at
[sync_db/management/commands/sync_db.py](../sync_db/management/commands/sync_db.py).

### What `sync_db` does, step by step

```
1. Update django_migrations records
   APP_REMAP = {
     "horilla_activity": "activity",
     "horilla_automations": "automations",
     "horilla_cadences": "cadences",
     "horilla_calendar": "calendar",
     "horilla_core": "core",
     "horilla_dashboard": "dashboard",
     "horilla_duplicates": "duplicates",
     "horilla_generics": "generics",
     "horilla_keys": "keys",
     "horilla_mail": "mail",
     "horilla_notifications": "notifications",
     "horilla_reports": "reports",
     "horilla_theme": "theme",
     "horilla_utils": "utils",
   }
   For each (old, new):
     MigrationRecorder.Migration.objects.filter(app=old).update(app=new)

2. call_command("migrate", "--fake", verbosity=0)
   Marks all migrations as applied without re-running them.
   The DB shape doesn't change — the labels did.

3. Clean stale sync_db migration records
   MigrationRecorder.Migration.objects.filter(app="sync_db").delete()

4. call_command("migrate", "sync_db", verbosity=1)
   Apply sync_db's own migrations (the placeholder app itself).

5. Remap ContentTypes
   ContentType.objects.filter(app_label="horilla_activity").update(app_label="activity")
   …and the same for every entry in APP_REMAP.
   Pre-existing rows with the NEW label are deleted first to avoid
   unique-constraint conflicts.

6. Update custom app_label string columns
   For models that store app_label as data (not Django metadata):
     core.KanbanGroupBy.app_label
     core.TimelineSpanBy.app_label
     core.QuickFilter.app_label
     core.ImportHistory.app_label
     core.ListColumnVisibility.app_label
     core.DetailFieldVisibility.app_label
   Replace any old-prefix value with its new short label.

7. Update RecycleBin.model_name
   Strings like "horilla_activity.activity" → "activity.activity".

8. Update audit logs
   Same string-replace pattern for django-auditlog model references.

9. clearsessions
   Sessions cache permission codenames keyed on the OLD app labels.
   Force everyone to re-log to repopulate them.
```

### Pre-upgrade checklist (BEFORE running `sync_db`)

1. **Take a backup.** Use the `horilla_db_backup` module
   (`python manage.py horilla_backup_run`) or
   `pg_dump`/`mysqldump` manually. `sync_db` is destructive on
   migration metadata; an aborted run mid-flight leaves the DB
   in a half-remapped state.
2. **Stop your application servers.** No requests should be in
   flight. Sessions get cleared at the end of `sync_db` anyway,
   but in-flight writes can race with the migration remap.
3. **Pin the encryption key** (if you use `horilla_db_backup`).
   The backup file is encrypted; you need the same key after
   the upgrade to restore from a v1.9 backup.

### Running the upgrade

```bash
# 1. Pull the new code
git fetch upstream
git merge upstream/master       # or rebase, depending on policy

# 2. Take a final pre-upgrade backup outside of Horilla
pg_dump -Fc -f pre_1_10_upgrade.dump horilla_crm   # PostgreSQL example

# 3. Install/upgrade Python deps (no new deps in 1.10, but always safe)
pip install -r requirements.txt

# 4. Run the one-shot remap
python manage.py sync_db

# 5. Restart application servers
systemctl restart gunicorn    # or your equivalent

# 6. Smoke test
python manage.py check
python manage.py shell -c "from horilla.contrib.core.models import Company; print(Company.objects.count())"
```

### Post-upgrade checklist

- All users will need to log in again (sessions cleared).
- Custom dashboards, saved filters, and column visibility settings
  should still work — `sync_db` step 6 specifically remaps the
  `app_label` string columns that store these.
- The `RecycleBin` should still show your soft-deleted items —
  step 7 remaps `model_name` strings.
- Audit log history is preserved — step 8 remaps the model
  references.
- Any third-party integration (webhooks, APIs, scripts) that hard-coded
  app labels (e.g. `permission_required("horilla_core.view_company")`)
  will break. Search your codebase for `horilla_` and update to the
  new short labels.

### Verification one-liner

```bash
python manage.py shell -c "
from django.db.migrations.recorder import MigrationRecorder
old = MigrationRecorder.Migration.objects.filter(app__startswith='horilla_').exclude(app='horilla_crm').count()
print(f'{old} stale migration records (should be 0)')"
```

If this returns 0, the migration remap is complete. Any non-zero
result indicates `sync_db` was either not run or only partially
succeeded — investigate before allowing user traffic.

---

## 3. Impact on our local custom code

Files we preserved through the merge by copying them to the new
contrib location:

| Old path                                                   | New path                                                        |
| ---------------------------------------------------------- | --------------------------------------------------------------- |
| `horilla_core/onboarding_wizard.py`                        | `horilla/contrib/core/onboarding_wizard.py`                     |
| `horilla_core/templates/onboarding_wizard/*.html`          | `horilla/contrib/core/templates/onboarding_wizard/*.html`       |
| `horilla_core/management/commands/horilla_create_superuser.py` | `horilla/contrib/core/management/commands/horilla_create_superuser.py` |
| `horilla_core/templates/settings/business_hour/business_hour_form_view.html` | same path under `horilla/contrib/core/templates/...`    |

The `onboarding_wizard.py` import line was updated from
`from horilla_core.models import Company` to
`from horilla.contrib.core.models import Company`.

The conflict in `horilla/contrib/core/urls.py` was resolved by
keeping our `from . import onboarding_wizard, views` line (which
re-enables the five `crm-onboarding-*` URL routes) instead of
upstream's `from . import views` alone.

No other local custom files clashed with the merge. The previous
`e80dddb1` fix for `RolePermissionTabView`/`GroupTab` was carried
forward cleanly because those classes are now at
`horilla/contrib/core/views/groups_and_permissions/base.py` and
upstream had already inlined our resolution.

---

## 4. Things to watch for downstream

Anywhere in our private code or third-party integrations that
references `horilla_*` as a string will need updating:

```bash
# Find every literal "horilla_" reference (excluding common false positives)
grep -rnE "['\"]horilla_(activity|automations|cadences|calendar|core|dashboard|duplicates|generics|keys|mail|notifications|process|reports|theme|utils)" \
   --include="*.py" --include="*.html" --include="*.json" \
   --exclude-dir=node_modules --exclude-dir=.git --exclude-dir=venv
```

Common offenders:

- `@permission_required("horilla_core.view_company")` → `"core.view_company"`
- `apps.get_model("horilla_core", "Company")` → `apps.get_model("core", "Company")`
- Hardcoded ContentType lookups by `app_label="horilla_*"`
- Template `{% url "horilla_core:..." %}` if anyone used namespaced reverses
- API consumer code that filtered on Django permissions by codename

### MCP knowledge base sync

The CRM MCP server at `13.202.101.41:8012/mcp` indexes the CRM
codebase. After this upgrade lands in production, reindex the MCP
server so semantic searches return paths to the new
`horilla.contrib.*` locations rather than the old `horilla_*` roots.

Use the `/mcp-reindex` skill or call the reindex endpoint directly.

---

## 5. Summary

- **Architectural intent**: namespace platform apps under
  `horilla.contrib.*`, mirroring Django's own conventions.
- **Mechanical scope**: 877 perfect renames + 76 new files + 138
  modifications + 149 deletes (mostly the now-empty old-location
  `__init__.py` and migration files).
- **Breaking surface for existing installs**: every `django_migrations`,
  `django_content_type`, custom `app_label` column, and audit-log
  reference is keyed on the OLD label.
- **Mitigation**: `python manage.py sync_db` — a 336-line one-shot
  command that remaps every reference. Run once, in a maintenance
  window, with a backup taken first.
- **Local merge**: clean, with one expected conflict in
  `core/urls.py` resolved in favor of preserving our onboarding
  wizard integration.

For any code that depends on old app labels, the search pattern in §4
will find every site that needs updating.

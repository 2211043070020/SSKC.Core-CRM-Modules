#!/usr/bin/env python3
"""
PreToolUse hook: Detects HR-specific import patterns in CRM codebase files.

Warns when HR patterns like HorillaModel, HorillaCompanyManager, or
`from django.db import models` appear in files being written to the CRM repo.
"""

import json
import sys

# Patterns that are WRONG in the CRM codebase (HR-flavored OR pre-1.10 paths).
# v1.10+ moved platform apps under `horilla.contrib.*` with short labels;
# imports using the old root-level paths still parse but reference modules
# that no longer exist.
HR_PATTERNS = [
    ("from horilla.models import HorillaModel", "Use HorillaCoreModel from horilla.contrib.core.models instead"),
    ("from horilla.models.base import HorillaModel", "Use HorillaCoreModel from horilla.contrib.core.models instead"),
    ("HorillaCompanyManager", "Use CompanyFilteredManager from horilla.contrib.core.models instead"),
    ("from django.db import models", "CRM uses `from horilla.db import models` (not django.db)"),
    ("objects.entire()", "CRM uses `all_objects` manager for unfiltered access, not objects.entire()"),
    ("from horilla_views.generic.cbv.views import", "CRM uses horilla.contrib.generics.views, not horilla_views.generic.cbv"),
    ("from base.horilla_company_manager import", "CRM uses CompanyFilteredManager from horilla.contrib.core.models"),
    # v1.10 contrib refactor — old root-level paths no longer exist
    ("from horilla_core", "Pre-1.10 path. Use `from horilla.contrib.core` (see docs/upgrade-1.10-contrib-layer.md)"),
    ("from horilla_generics", "Pre-1.10 path. Use `from horilla.contrib.generics`"),
    ("from horilla_activity", "Pre-1.10 path. Use `from horilla.contrib.activity`"),
    ("from horilla_automations", "Pre-1.10 path. Use `from horilla.contrib.automations`"),
    ("from horilla_calendar", "Pre-1.10 path. Use `from horilla.contrib.calendar`"),
    ("from horilla_dashboard", "Pre-1.10 path. Use `from horilla.contrib.dashboard`"),
    ("from horilla_duplicates", "Pre-1.10 path. Use `from horilla.contrib.duplicates`"),
    ("from horilla_keys", "Pre-1.10 path. Use `from horilla.contrib.keys`"),
    ("from horilla_mail", "Pre-1.10 path. Use `from horilla.contrib.mail`"),
    ("from horilla_notifications", "Pre-1.10 path. Use `from horilla.contrib.notifications`"),
    ("from horilla_reports", "Pre-1.10 path. Use `from horilla.contrib.reports`"),
    ("from horilla_theme", "Pre-1.10 path. Use `from horilla.contrib.theme`"),
    ("from horilla_utils", "Pre-1.10 path. Use `from horilla.contrib.utils`"),
    ("from horilla_cadences", "Pre-1.10 path. Use `from horilla.contrib.cadences`"),
]


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path.endswith(".py"):
        sys.exit(0)

    content = tool_input.get("content") or tool_input.get("new_string") or ""

    if not content:
        sys.exit(0)

    violations = []
    for pattern, fix in HR_PATTERNS:
        if pattern in content:
            violations.append((pattern, fix))

    if violations:
        print(f"\n[HOOK] ⚠️  HR pattern(s) detected in CRM file: {file_path}", file=sys.stderr)
        for pattern, fix in violations:
            print(f"  ✗ '{pattern}'", file=sys.stderr)
            print(f"    → {fix}", file=sys.stderr)
        print("  Check CLAUDE.md Two-Codebase Rule before proceeding.\n", file=sys.stderr)

    sys.exit(0)


if __name__ == "__main__":
    main()

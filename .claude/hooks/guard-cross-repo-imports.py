#!/usr/bin/env python3
"""
PreToolUse hook: Detects HR-specific import patterns in CRM codebase files.

Warns when HR patterns like HorillaModel, HorillaCompanyManager, or
`from django.db import models` appear in files being written to the CRM repo.
"""

import json
import sys

# HR patterns that are WRONG in the CRM codebase
HR_PATTERNS = [
    ("from horilla.models import HorillaModel", "Use HorillaCoreModel from horilla_core.models instead"),
    ("from horilla.models.base import HorillaModel", "Use HorillaCoreModel from horilla_core.models instead"),
    ("HorillaCompanyManager", "Use CompanyFilteredManager from horilla_core.models instead"),
    ("from django.db import models", "CRM uses `from horilla.db import models` (not django.db)"),
    ("objects.entire()", "CRM uses `all_objects` manager for unfiltered access, not objects.entire()"),
    ("from horilla_views.generic.cbv.views import", "CRM uses horilla_generics.views, not horilla_views.generic.cbv"),
    ("from base.horilla_company_manager import", "CRM uses CompanyFilteredManager from horilla_core.models"),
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

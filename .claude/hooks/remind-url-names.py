#!/usr/bin/env python3
"""
PreToolUse hook: Reminds to verify URL names with MCP before editing urls.py.

Fires when Write or Edit targets a urls.py file. Prints a one-line reminder
to check existing URL names via get_url_name before adding new patterns.
"""

import json
import sys


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    file_path = data.get("tool_input", {}).get("file_path", "")

    if file_path.endswith("urls.py"):
        print(
            f"\n[HOOK] ℹ️  Editing urls.py — call get_url_name MCP tool first "
            f"to check existing names and avoid conflicts.\n",
            file=sys.stderr,
        )

    sys.exit(0)


if __name__ == "__main__":
    main()

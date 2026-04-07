#!/usr/bin/env python3
"""
PreToolUse hook: Reminds to run makemigrations after editing model files.

Fires when Write or Edit targets a models.py file or a file under a models/
directory. Prints a reminder to create a migration after the model change.
"""

import json
import sys


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    file_path = data.get("tool_input", {}).get("file_path", "")

    is_model_file = (
        file_path.endswith("models.py")
        or "/models/" in file_path
    )

    if is_model_file:
        # Extract Django app name: the directory containing models.py
        # e.g. /project/leave/models.py → "leave"
        # e.g. /project/leave/models/base.py → "leave"
        parts = [p for p in file_path.split("/") if p]
        app_name = ""
        for i, part in enumerate(parts):
            if part == "models.py" and i >= 1:
                app_name = parts[i - 1]
                break
            elif part == "models" and i >= 1:
                app_name = parts[i - 1]
                break

        cmd = f"python manage.py makemigrations {app_name}".strip()
        print(
            f"\n[HOOK] ℹ️  Editing model file — remember to run:\n"
            f"  {cmd}\n"
            f"  Then review the generated migration before applying.\n",
            file=sys.stderr,
        )

    sys.exit(0)


if __name__ == "__main__":
    main()

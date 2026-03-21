# Horilla CRM Git Workflow

- Branch from `master` for new features.
- Feature branches: `feature/description` (e.g., `feature/lead-scoring`).
- Commit prefix: `[ADD]` new features, `[FIX]` bugs, `[UPDT]` enhancements, `[REMOVE]` deletions.
- Commit format: `[PREFIX] SECTION: Short description` (e.g., `[ADD] LEADS: Add lead scoring rules`).
- Never force push to `master`.
- Rebase feature branches on latest upstream before PR.
- Do not commit `.env`, credentials, `local_settings.py`, `__pycache__/`, or `.pyc` files.

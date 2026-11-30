# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Spendly is a small Flask expense-tracking application scaffold. The current implementation is primarily a public landing/auth UI; account, expense, and database behavior are placeholders or planned coursework steps.

## Common commands

Run these from the repository root. The checked-in `venv/` is local development state and should not be modified or committed.

```bash
# Install dependencies into the active environment
python -m pip install -r requirements.txt

# Start the development server (http://127.0.0.1:5001)
python app.py

# Equivalent Flask CLI invocation
python -m flask --app app run --port 5001 --debug

# Run the test suite (there are currently no repository tests)
python -m pytest

# Run one test file or one test
python -m pytest tests/test_app.py
python -m pytest tests/test_app.py::test_landing_page
```

On Windows PowerShell, activate the environment first with `.\venv\Scripts\Activate.ps1`. If activation is not needed, invoke the environment interpreter directly as `venv/Scripts/python.exe -m pytest` or `venv/Scripts/python.exe app.py`.

There is no configured lint, formatter, build, or frontend package-manager command. Frontend assets are plain CSS and JavaScript.

## Architecture

- `app.py` is the Flask application entry point. It creates the global `app`, defines routes, renders templates, and currently runs the debug server on port 5001 when executed directly.
- `templates/` contains Jinja views. `base.html` owns the shared navbar, footer, stylesheet/script includes, and the `{% block %}` layout contract. Public pages (`landing.html`, `terms.html`, `privacy.html`) and auth pages (`login.html`, `register.html`) extend it.
- `static/css/style.css` contains the single global visual system: CSS variables, typography, layout, responsive rules, and component styles. `static/js/main.js` is the shared script entry point; the landing page currently contains its own inline video-modal behavior.
- `database/` is reserved for the persistence layer. `database/db.py` is currently a teaching scaffold whose intended functions are `get_db()`, `init_db()`, and `seed_db()` using SQLite, row factories, and foreign keys. Keep database access separate from route/view code as this layer is implemented.
- The placeholder `/logout`, `/profile`, and `/expenses/...` routes in `app.py` mark future authentication and expense-management work. When implementing them, preserve the existing route names used by `url_for` in templates and move shared application setup/configuration into appropriate modules rather than growing one route file indefinitely.
- `requirements.txt` pins Flask/Werkzeug plus pytest and pytest-flask. SQLite is expected to be used through Python's standard library; the local `expense_tracker.db` file is ignored by Git.

## Existing routes

`/` renders the landing page; `/terms` and `/privacy` render legal pages; `/register` and `/login` render the auth forms. The auth forms currently submit to those paths but `app.py` only defines GET handlers, so POST handling and validation still need to be added.

## Repository conventions and constraints

- Use Jinja inheritance from `templates/base.html` for new pages and reuse the CSS variables/classes in `static/css/style.css` before adding new visual primitives.
- Use `url_for()` for internal links in templates; the shared footer currently has literal legal URLs that may be converted when route behavior changes.
- Keep generated SQLite files, virtual-environment contents, Python caches, `.env`, and Claude plan files out of commits according to `.gitignore`.
- `README.md` currently only identifies the project as Spendly; do not assume it documents additional setup or behavior.

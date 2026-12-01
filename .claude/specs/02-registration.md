# Spec: Registration

## Overview
Implement account registration so a visitor can submit their name, email address, and password, create a new user securely, and be redirected to the login page. This feature turns the existing registration page from a static form into the first usable authentication flow after the database foundation established in Step 1.

## Depends on
Step 1 — Database Setup, including the `users` table, `get_db()`, and application database initialization.

## Routes
- `GET /register` — render the registration form — public
- `POST /register` — validate the submitted registration details, create the user with a Werkzeug password hash, and redirect to login on success — public

## Database changes
No database changes. Use the existing `users` table in `database/db.py`, including its unique `email` constraint and required `name` and `password_hash` columns.

## Templates
- **Create:** None
- **Modify:**
  - `templates/register.html` — submit through `url_for()`, preserve entered non-password values after validation errors, and display clear validation or duplicate-email feedback.

## Files to change
- `app.py` — implement the POST registration flow and connect it to the existing database helper.
- `templates/register.html` — update the form action and error-state rendering.

## Files to create
- None

## New dependencies
No new dependencies.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Keep database queries and persistence logic in `database/db.py`; route functions should coordinate request validation, call database helpers, and render or redirect.
- Normalize the submitted email consistently before lookup and insertion, and handle the existing unique-email constraint without exposing a raw database error.
- Do not store or redisplay submitted passwords.
- Reject blank names and emails, invalid email input, and passwords shorter than the form's stated minimum of 8 characters.
- Use `url_for()` for all internal links and form actions.
- Do not implement the unrelated stub routes listed in `CLAUDE.md`.

## Definition of done
- [ ] `GET /register` responds successfully and renders the registration form.
- [ ] Submitting valid name, email, and an 8-or-more-character password to `POST /register` creates exactly one corresponding row in `users`.
- [ ] The stored password is a Werkzeug hash and is not equal to the submitted plaintext password.
- [ ] A successful registration redirects the visitor to the login page.
- [ ] Blank or invalid required fields return the registration page with a user-visible validation message and no user row is created.
- [ ] A password shorter than 8 characters is rejected with a user-visible validation message.
- [ ] Registering an email that already exists returns the form with a user-visible duplicate-email message and does not create a duplicate row.
- [ ] A validation error preserves the submitted name and email but never displays the submitted password.
- [ ] Registration uses parameterized SQL and works with the existing SQLite database without schema changes.
- [ ] All relevant tests pass, and the app starts without errors on port 5001.

# Spec: Login and Logout

## Overview
Implement session-based authentication so registered users can sign in with their email and password, access a logged-in state across requests, and sign out securely. This is the next authentication step after registration and provides the session foundation required by later profile and expense features.

## Depends on
Step 1 — Database Setup, including the `users` table and database helpers.

Step 2 — Registration, so users can create accounts with Werkzeug password hashes.

## Routes
- `GET /login` — render the login form — public
- `POST /login` — validate credentials, establish a session for the authenticated user, and redirect to the appropriate authenticated page — public
- `GET /logout` — clear the current session and redirect to the login or landing page — logged-in (must also be safe when no user is logged in)

## Database changes
No database changes. Use the existing `users` table and its `id`, `name`, `email`, and `password_hash` columns.

## Templates
- **Create:** None
- **Modify:**
  - `templates/login.html` — submit to the login route through `url_for()`, display invalid-credential or validation feedback, and preserve the submitted email without displaying a password.
  - `templates/base.html` — show authentication-aware navigation, including a logout link for logged-in users and login/register links for visitors, using `url_for()`.
  - `templates/landing.html` — update authentication-related calls to action or navigation if required by the implemented session state.

## Files to change
- `app.py` — configure the Flask secret key, implement credential lookup and password verification, establish and clear sessions, and handle login/logout redirects.
- `database/db.py` — add a parameterized helper for retrieving a user by normalized email, keeping database access out of route functions.
- `templates/login.html` — implement the POST form and login error state.
- `templates/base.html` — render navigation based on the current authentication session.
- `templates/landing.html` — adjust authentication links or logged-in state where needed.

## Files to create
- None

## New dependencies
No new dependencies. Use Flask sessions and `werkzeug.security.check_password_hash`, both already available.

## Rules for implementation
- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Keep database queries and persistence logic in `database/db.py`; route functions should coordinate request validation, authentication, and rendering or redirects.
- Normalize login email input consistently with registration before querying.
- Verify passwords with `check_password_hash`; never compare plaintext passwords or expose password hashes.
- Store only the minimum authenticated identity needed in the session, preferably the user ID; do not store passwords or password hashes.
- Configure a non-empty Flask secret key through application configuration, with an environment-based value suitable for deployment and a development fallback that keeps local startup working.
- On successful login, clear any previous session data before storing the authenticated user identity.
- On logout, clear the session completely and make repeated logout requests safe.
- Do not reveal whether a submitted email exists; invalid email and password combinations should receive the same user-visible authentication error.
- Preserve the submitted email after validation or authentication errors, but never redisplay the submitted password.
- Use `url_for()` for all internal links and form actions.
- Do not implement unrelated stub routes listed in `CLAUDE.md`; implement `/logout` because this step explicitly targets it.

## Definition of done
- [ ] `GET /login` responds successfully and renders a login form whose action uses `url_for()`.
- [ ] Submitting valid credentials for a registered user redirects successfully and stores only the user's ID, or an equivalent minimal identity, in the Flask session.
- [ ] A logged-in request can be distinguished from an anonymous request through the session state.
- [ ] Submitting an unknown email, an incorrect password, or both returns the login page with the same generic authentication error and does not create a logged-in session.
- [ ] Blank or malformed login input returns the login page with a user-visible validation message and preserves only the submitted email.
- [ ] Submitted passwords are never stored in the session, rendered back into the response, or included in user-visible error messages.
- [ ] `GET /logout` clears the complete session and redirects appropriately; repeated logout requests remain safe.
- [ ] Logged-in navigation exposes a logout link and anonymous navigation exposes login/register links, with internal URLs generated using `url_for()`.
- [ ] User lookup uses a parameterized SQLite query in `database/db.py`, and no database query is written inline in the route.
- [ ] No database schema changes or new pip dependencies are introduced.
- [ ] All relevant tests pass, and the app starts without errors on port 5001.

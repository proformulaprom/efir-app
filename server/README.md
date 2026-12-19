# EFIR Server 0.35.0 foundation

Requires Python 3.10+; no external dependencies. From repository root run `python server/app.py` (Windows: `py server/app.py`). Open http://127.0.0.1:8765/studio and enter the admin token printed in the terminal. Stop with Ctrl+C. Optional environment variables: EFIR_ADMIN_TOKEN, EFIR_DB. Keep the database and token private; never commit them.

Local loopback only. No public deployment, CORS, client chat endpoint, OpenAI calls, budget enforcement, voice providers or customer authentication yet. Studio settings are persisted and versioned, not applied to the public app yet. No paid requests are made.

Next: authenticated client API, usage limits, OpenAI adapter and client integration. Preserve browser voice adapter and define future streaming voice contract. Never put provider secrets in GitHub Pages.

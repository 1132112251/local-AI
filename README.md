# Personal AI Assistant — Cloud Edition

A private web-based AI assistant built with Python, Flask, and Ollama Cloud. The Flask application runs on Render; model inference runs on Ollama's hosted cloud API. Your laptop does not need to stay powered on.

## Architecture

```text
Browser
  |
  | HTTPS
  v
Render (Flask + Gunicorn)
  |
  | HTTPS + server-side API key
  v
Ollama Cloud API
  |
  v
Configured cloud model
```

## Deploy on Render

1. Create a Render Web Service and connect this GitHub repository.
2. Build command: `pip install -r requirements.txt`
3. Start command: `gunicorn app:app`
4. Health check path: `/health`
5. Add the environment variables listed below. The included `render.yaml` can prefill most settings when using a Blueprint.

## Required environment variables

| Variable | Value |
|---|---|
| `SECRET_KEY` | Long random secret; Render can generate this |
| `APP_PASSWORD` | Your own strong login password |
| `OLLAMA_BASE_URL` | `https://ollama.com` |
| `OLLAMA_API_KEY` | API key from https://ollama.com/settings/keys |
| `OLLAMA_MODEL` | `gemma4:31b` (change to a model enabled for your Ollama account) |
| `OLLAMA_TIMEOUT` | `180` |

**Never commit API keys or passwords to GitHub.** Add them only in Render's Environment settings. Do not put the Ollama API key in frontend JavaScript.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
``

Set the values from `.env` in your shell or use a local environment loader. Then run:

```bash
export SECRET_KEY="local-development-secret-change-me"
export APP_PASSWORD="set-a-private-password"
export OLLAMA_BASE_URL="https://ollama.com"
export OLLAMA_API_KEY="your-key"
export OLLAMA_MODEL="gemma4:31b"
python app.py
``

Open http://127.0.0.1:5000.

## Security notes

- Login is required before using the chat endpoint.
- Session cookies are HTTP-only, secure, and SameSite=Lax.
- CSRF tokens protect login, logout, and chat POST requests.
- User text is rendered with DOM text nodes, not HTML injection.
- The API key stays on the server and is never sent to the browser.
- Keep the Render service and dependencies updated. Consider adding rate limiting and stronger identity-based authentication before wider public use.
- Do not submit secrets or sensitive personal data to an AI model.

## Troubleshooting

- A setup page means `SECRET_KEY` or `APP_PASSWORD` is missing.
- An Ollama configuration message means `OLLAMA_API_KEY` is missing.
- A provider error can mean the API key is invalid, the selected model is unavailable to the account, or the provider is temporarily unavailable.
- Render free services may sleep when idle and take time to wake up.

import logging
import os
import secrets
from datetime import timedelta

import requests
from flask import Flask, jsonify, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY")
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=(os.environ.get("RENDER") == "true" or os.environ.get("FLASK_ENV") == "production"),
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "").rstrip("/")
OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY", "")
OLLAMA_AUTH_MODE = os.environ.get("OLLAMA_AUTH_MODE", "bearer").lower()
CF_ACCESS_CLIENT_ID = os.environ.get("CF_ACCESS_CLIENT_ID", "")
CF_ACCESS_CLIENT_SECRET = os.environ.get("CF_ACCESS_CLIENT_SECRET", "")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3:8b")
OLLAMA_TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", "180"))
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")

LOGIN_HTML = """
<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Personal AI Assistant - Login</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;background:#10141c;color:#eef4ff;font-family:Arial,sans-serif}
.card{width:min(420px,92vw);padding:30px;background:#1b2330;border:1px solid #2c3a4d;border-radius:16px}
h1{color:#50b7ff;margin-top:0}p{color:#b7c4d6;line-height:1.5}input,button{width:100%;padding:13px;border-radius:8px;font-size:16px;margin-top:12px}
input{background:#10141c;border:1px solid #40516a;color:white}button{border:0;background:#168cff;color:white;cursor:pointer;font-weight:bold}
.error{color:#ff9b9b}
</style></head><body><main class="card"><h1>Personal AI Assistant</h1><p>Sign in to access your private assistant.</p>
{% if error %}<p class="error">{{ error }}</p>{% endif %}
<form method="post" action="/login"><input type="hidden" name="csrf_token" value="{{ csrf_token }}">
<input type="password" name="password" placeholder="Access password" required autocomplete="current-password">
<button type="submit">Sign in</button></form></main></body></html>
"""

SETUP_HTML = """
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Assistant setup required</title><style>body{font-family:Arial;background:#10141c;color:#eef4ff;max-width:720px;margin:60px auto;padding:20px}h1{color:#50b7ff}code{color:#9cffb0}</style></head>
<body><h1>One-time cloud setup required</h1><p>The deployment is running, but its administrator must configure these environment variables in the hosting dashboard:</p>
<ul><li><code>SECRET_KEY</code> — a long random secret</li><li><code>APP_PASSWORD</code> — your private login password</li><li><code>OLLAMA_BASE_URL</code> — your secure Ollama endpoint URL</li><li><code>APP_PASSWORD</code> — your private login password</li></ul>
<p>Keep these values private. Never put them in GitHub or browser code.</p></body></html>
"""

CHAT_HTML = """
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Personal AI Assistant</title>
<style>
*{box-sizing:border-box}body{background:#10141c;color:#eef4ff;font-family:Arial,sans-serif;max-width:900px;margin:28px auto;padding:16px}
header{display:flex;justify-content:space-between;align-items:center;gap:12px}h1{color:#50b7ff;font-size:26px}
#chat{height:62vh;min-height:360px;overflow-y:auto;background:#1b2330;padding:18px;border:1px solid #2c3a4d;border-radius:12px}
.msg{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.55;margin:12px 0;padding:12px;border-radius:9px}
.user{background:#22374c;color:#d9efff}.ai{background:#182d27;color:#c8ffd6}.status{color:#b7c4d6}
textarea{width:100%;min-height:90px;margin-top:14px;background:#1b2330;color:white;border:1px solid #40516a;border-radius:9px;padding:12px;font:inherit}
button{background:#168cff;color:white;padding:12px 18px;border:0;border-radius:8px;cursor:pointer;font-weight:bold}
button:disabled{opacity:.55;cursor:wait}.actions{display:flex;gap:10px;margin-top:10px}.logout{background:#455468}
small{color:#9aaabe}
</style></head><body>
<header><div><h1>Personal AI Assistant</h1><small>Private Ollama inference · {{ model_name }}</small></div>
<form method="post" action="/logout"><input type="hidden" name="csrf_token" value="{{ csrf_token }}"><button class="logout">Log out</button></form></header>
<div id="chat" aria-live="polite"><div class="msg ai">Hello! I'm your Personal AI Assistant. What would you like to learn today?</div></div>
<textarea id="message" maxlength="12000" placeholder="Ask a question..."></textarea>
<div class="actions"><button id="send" onclick="sendMessage()">Send</button><button class="logout" onclick="clearChat()">Clear chat</button></div>
<p><small>Do not submit passwords, API keys, or sensitive personal information.</small></p>
<script>
const csrfToken = {{ csrf_token|tojson }};
const chat = document.getElementById("chat");
const input = document.getElementById("message");
const sendButton = document.getElementById("send");
function addMessage(role, text, className) {
  const node = document.createElement("div");
  node.className = "msg " + className;
  const label = document.createElement("strong");
  label.textContent = role + ": ";
  node.appendChild(label);
  node.appendChild(document.createTextNode(text));
  chat.appendChild(node);
  chat.scrollTop = chat.scrollHeight;
  return node;
}
function clearChat() { chat.replaceChildren(); }
async function sendMessage() {
  const message = input.value.trim();
  if (!message || sendButton.disabled) return;
  addMessage("You", message, "user");
  input.value = "";
  sendButton.disabled = true;
  const pending = addMessage("Assistant", "Thinking...", "ai");
  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: {"Content-Type": "application/json", "X-CSRF-Token": csrfToken},
      body: JSON.stringify({message})
    });
    const data = await response.json();
    pending.textContent = "Assistant: " + (data.reply || data.error || "No response received.");
    if (response.status === 401) window.location.href = "/";
  } catch (error) {
    pending.textContent = "Assistant: Unable to reach the service. Please try again.";
  } finally {
    sendButton.disabled = false;
    chat.scrollTop = chat.scrollHeight;
  }
}
input.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendMessage(); }
});
</script></body></html>
"""

def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]

def valid_csrf():
    supplied = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
    expected = session.get("csrf_token", "")
    return bool(expected) and secrets.compare_digest(supplied, expected)

@app.get("/health")
def health():
    return jsonify({"status": "ok", "service": "personal-ai-assistant"})

@app.get("/")
def home():
    if not APP_PASSWORD or not app.secret_key:
        return render_template_string(SETUP_HTML), 503
    if session.get("authenticated"):
        session.permanent = True
        return render_template_string(CHAT_HTML, csrf_token=csrf_token(), model_name=OLLAMA_MODEL)
    return render_template_string(LOGIN_HTML, csrf_token=csrf_token(), error=None)

@app.post("/login")
def login():
    if not APP_PASSWORD or not app.secret_key:
        return render_template_string(SETUP_HTML), 503
    if not valid_csrf():
        return "Invalid session. Refresh and try again.", 400
    password = request.form.get("password", "")
    if not secrets.compare_digest(password, APP_PASSWORD):
        return render_template_string(LOGIN_HTML, csrf_token=csrf_token(), error="Incorrect password."), 401
    session.clear()
    session["authenticated"] = True
    session["csrf_token"] = secrets.token_urlsafe(32)
    session.permanent = True
    return redirect(url_for("home"))

@app.post("/logout")
def logout():
    if not valid_csrf():
        return "Invalid session. Refresh and try again.", 400
    session.clear()
    return redirect(url_for("home"))

@app.post("/chat")
def chat():
    if not session.get("authenticated"):
        return jsonify({"error": "Please sign in again."}), 401
    if not valid_csrf():
        return jsonify({"error": "Invalid session. Refresh the page and try again."}), 400
    if not OLLAMA_BASE_URL:
        return jsonify({"error": "Ollama endpoint is not configured. Set OLLAMA_BASE_URL in Render."}), 503
    if OLLAMA_AUTH_MODE == "bearer" and not OLLAMA_API_KEY:
        return jsonify({"error": "Ollama bearer authentication is selected, but OLLAMA_API_KEY is missing."}), 503
    if OLLAMA_AUTH_MODE == "cloudflare_access" and not (CF_ACCESS_CLIENT_ID and CF_ACCESS_CLIENT_SECRET):
        return jsonify({"error": "Cloudflare Access service credentials are not configured in Render."}), 503
    data = request.get_json(silent=True) or {}
    message = data.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"error": "Please enter a message."}), 400
    if len(message) > 12000:
        return jsonify({"error": "Message is too long. Maximum length is 12,000 characters."}), 413

    headers = {"Content-Type": "application/json"}
    if OLLAMA_AUTH_MODE == "bearer":
        headers["Authorization"] = f"Bearer {OLLAMA_API_KEY}"
    elif OLLAMA_AUTH_MODE == "cloudflare_access":
        headers["CF-Access-Client-Id"] = CF_ACCESS_CLIENT_ID
        headers["CF-Access-Client-Secret"] = CF_ACCESS_CLIENT_SECRET
    else:
        return jsonify({"error": "Unsupported OLLAMA_AUTH_MODE. Use bearer or cloudflare_access."}), 500
    payload = {
        "model": OLLAMA_MODEL,
        "messages": [
            {"role": "system", "content": "You are a precise personal AI assistant. Teach AI + Security Engineering in simple English, step by step. Explain what, why, how, and where. Use safe, authorised cybersecurity lab examples."},
            {"role": "user", "content": message.strip()},
        ],
        "stream": False,
    }
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            headers=headers,
            json=payload,
            timeout=OLLAMA_TIMEOUT,
        )
        if not response.ok:
            logger.error("Ollama endpoint returned HTTP %s.", response.status_code)
            return jsonify({"error": f"Ollama endpoint returned HTTP {response.status_code}. Check the tunnel, Access policy, and model configuration."}), 502
        answer = response.json().get("message", {}).get("content")
        if not answer:
            logger.error("Ollama returned an empty or unexpected response.")
            return jsonify({"error": "The AI provider returned an empty response."}), 502
        return jsonify({"reply": answer})
    except requests.Timeout:
        return jsonify({"error": "The AI request timed out. Please try again."}), 504
    except requests.RequestException:
        logger.exception("Request to configured Ollama endpoint failed.")
        return jsonify({"error": "The AI provider could not complete the request. Check cloud configuration and model availability."}), 502
    except (ValueError, KeyError):
        logger.exception("Unexpected response from configured Ollama endpoint.")
        return jsonify({"error": "The AI provider returned an invalid response."}), 502

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)

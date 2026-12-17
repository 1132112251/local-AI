
from flask import Flask, request, jsonify, render_template_string
import requests

app = Flask(__name__)

OLLAMA_API = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen3:8b"

HTML = """
<!DOCTYPE html>
<html>
<head>
<title>My Local AI Assistant</title>
<style>
body {
    background: #10141c;
    color: white;
    font-family: Arial;
    max-width: 850px;
    margin: 40px auto;
    padding: 20px;
}
h1 { color: #50b7ff; }
#chat {
    height: 450px;
    overflow-y: auto;
    background: #1b2330;
    padding: 20px;
    border-radius: 10px;
}
.user { color: #50b7ff; margin: 15px 0; }
.ai { color: #9cffb0; margin: 15px 0; }
textarea {
    width: 75%;
    height: 60px;
    background: #1b2330;
    color: white;
    padding: 10px;
}
button {
    background: #168cff;
    color: white;
    padding: 15px;
    border: none;
    cursor: pointer;
}
</style>
</head>

<body>

<h1>My Local AI Assistant</h1>
<p>Powered by Kali Linux + Ollama + Qwen3</p>

<div id="chat"></div>

<textarea id="message"
placeholder="Ask your AI anything..."></textarea>

<button onclick="sendMessage()">Send</button>

<script>
async function sendMessage() {

    const input = document.getElementById("message");
    const chat = document.getElementById("chat");
    const message = input.value.trim();

    if (!message) return;

    chat.innerHTML +=
        '<div class="user"><b>You:</b> ' +
        message.replace(/</g, "&lt;") +
        '</div>';

    input.value = "";

    const loading = document.createElement("div");
    loading.className = "ai";
    loading.textContent = "AI is thinking...";
    chat.appendChild(loading);

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({message: message})
        });

        const data = await response.json();

        loading.textContent = "AI: " + data.reply;
    } catch (error) {
        loading.textContent = "Error connecting to AI.";
    }

    chat.scrollTop = chat.scrollHeight;
}
</script>

</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():

    message = request.json.get("message", "")

    try:
        response = requests.post(
            OLLAMA_API,
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are my personal AI assistant. "
                            "Teach AI + Security Engineering "
                            "step by step using simple English. "
                            "Explain concepts, commands, and "
                            "authorised security lab practices."
                        )
                    },
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "stream": False
            },
            timeout=300
        )

        response.raise_for_status()
        answer = response.json()["message"]["content"]

        return jsonify({"reply": answer})

    except requests.RequestException as error:
        return jsonify({"reply": str(error)}), 500

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

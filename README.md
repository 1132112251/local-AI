# Personal AI Assistant using Ollama

A locally hosted AI assistant built with **Python, Flask, and Ollama**. This project provides a simple web-based chat interface that connects to a locally running Large Language Model (LLM).

## 🚀 Project Overview

The goal of this project is to build and deploy a personal AI assistant using open-source AI models.

The application uses Flask as the backend and Ollama to run the AI model locally.

## 🛠️ Technologies Used

- **Python** – Backend programming
- **Flask** – Web application framework
- **Ollama** – Local LLM execution
- **Qwen3 8B** – AI language model
- **HTML, CSS, JavaScript** – Frontend
- **Kali Linux** – Development environment
- **VMware** – Virtualization

## 🏗️ Architecture

```text
                 User
                   |
                   v
             Web Interface
              HTML/CSS/JS
                   |
                   v
              Flask Server
              Port 5000
                   |
                   v
              Ollama API
             Port 11434
                   |
                   v
                Qwen3 8B
                   |
                   v
              AI Response
```

## 💻 Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd my-ai-assistant
```

### 2. Create a Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Ollama

```bash
sudo systemctl start ollama
```

### 5. Download the AI model

```bash
ollama pull qwen3:8b
```

### 6. Run the application

```bash
python app.py
```

### 7. Open the application

Visit:

http://127.0.0.1:5000

## 📁 Project Structure

```text
my-ai-assistant/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
└── venv/
```

## ✨ Current Features

- Web-based chat interface
- Local AI model integration
- Flask backend
- Ollama API communication
- Custom AI assistant system prompt

## 🔮 Future Improvements

- Conversation history and memory
- User authentication
- RAG-based document understanding
- AI-powered cybersecurity learning assistant
- Secure API integration
- Cloud deployment
- Responsive user interface

## 🔐 Security Considerations

- Never expose API keys or passwords in public repositories.
- Use environment variables for secrets.
- Implement authentication before allowing public access.
- Add request limits and input validation.
- Do not expose the Ollama API directly to the public internet.

## ☁️ Deployment

The web application can be deployed using a cloud hosting platform such as Render.


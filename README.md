# 🚀 AI Career Connect

Welcome to **AI Career Connect**! This is a beginner-friendly, full-stack Web Application built using Python's **Flask** framework, **SQLite** database, **Mistral AI API**, and interactive voice features (Speech-to-Text & Text-to-Speech).

---

## 📌 Project Features

1. **🔒 User Authentication**: Secure User Registration and Login with password hashing using `Flask-Login`.
2. **🤖 Mistral AI Career Advisor**: Real-time AI chat for personalized career guidance and skill advice.
3. **🎙️ Speech-to-Text (STT)**: Record your voice in the browser and convert speech directly into text questions.
4. **🔊 Text-to-Speech (TTS)**: Click on any AI response to listen to it read out loud in natural audio.
5. **📊 Dynamic Analytics Dashboard**: Track session activity, message history, and recommended skills using interactive **Plotly** charts.
6. **💾 SQLite Database**: Store users, chat sessions, messages, and skills locally with zero setup required.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.10+, Flask, Flask-SQLAlchemy, Flask-Login
- **Frontend**: HTML5, Vanilla CSS3 (Modern Dark Theme), JavaScript (Fetch API & MediaRecorder)
- **AI & ML**: Mistral AI (`mistralai` SDK)
- **Audio Processing**: `SpeechRecognition` (Google STT API), `gTTS` (Google Text-to-Speech)
- **Data Visualization**: Plotly.js & Python Plotly

---

## 📁 Project Structure Explained

```text
aicareerconnect/
├── run.py                        # Entry point: starts the Flask dev server
├── config.py                     # Central configuration settings
├── requirements.txt              # Project dependencies list
├── .env.example                  # Environment variables template file
├── .gitignore                    # Tells Git which files/folders to ignore
├── README.md                     # Project documentation (this file)
├── explanation.txt               # In-depth architectural explanation
│
├── app/                          # Core Application Package
│   ├── __init__.py               # Flask app factory (initializes extensions)
│   ├── models.py                 # SQLite database tables (User, ChatMessage, etc.)
│   │
│   ├── routes/                   # Handles URL endpoints (Blueprints)
│   │   ├── main.py               # Landing page & info pages
│   │   ├── auth.py               # Signup, Login, & Logout logic
│   │   ├── career.py             # Chat sessions & AI interaction
│   │   ├── dashboard.py          # Analytics & charts data generator
│   │   └── speech.py             # STT & TTS audio processing API
│   │
│   ├── services/                 # Business logic & External API adapters
│   │   ├── mistral_service.py    # Sends prompts to Mistral AI API
│   │   └── speech_service.py     # Performs Speech-to-Text & Text-to-Speech
│   │
│   ├── static/                   # CSS stylesheets & JS scripts
│   │   ├── css/style.css         # Modern dark theme styles
│   │   └── js/app.js             # General frontend utilities
│   │
│   └── templates/                # HTML files (Jinja2 templates)
│       ├── base.html             # Common navbar & footer layout
│       ├── main/                 # Home and About templates
│       ├── auth/                 # Login & Register forms
│       ├── career/               # Chat & Session list views
│       └── dashboard/            # Dynamic metrics overview
│
└── tests/                        # Automated tests (pytest)
    └── test_app.py               # Basic route verification tests
```

---

## 🚀 Quick Start Guide (Beginner Friendly)

Follow these easy steps to get the app running on your computer!

### Step 1: Open Terminal / Command Prompt
Navigate into your project folder:
```bash
cd c:\Users\sravy\OneDrive\Desktop\aicareerconnect
```

### Step 2: Create & Activate Virtual Environment
Virtual environments keep your project libraries isolated.

- **Windows (PowerShell/CMD)**:
  ```bash
  python -m venv venv
  .\venv\Scripts\activate
  ```
- **macOS / Linux**:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Step 3: Install Required Packages
Install all dependencies listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Step 4: Setup Environment Variables
1. Copy `.env.example` to create a new `.env` file:
   - **Windows**: `copy .env.example .env`
   - **macOS/Linux**: `cp .env.example .env`
2. Open `.env` in your code editor and add your **Mistral AI API Key**:
   ```env
   SECRET_KEY=your-custom-secret-key
   MISTRAL_API_KEY=your_actual_mistral_api_key_here
   MISTRAL_MODEL=mistral-large-latest
   DATABASE_URL=sqlite:///aicareerconnect.db
   ```

### Step 5: Run the Flask Application!
Start your web app server:
```bash
python run.py
```

Open your browser and navigate to:  
👉 **`http://127.0.0.1:5000`** or **`http://localhost:5000`**

---

## 💡 How the Features Work

### 1. 🤖 AI Career Chat
- You ask career-related questions in the Chat window.
- `app/routes/career.py` sends your conversation history to `app/services/mistral_service.py`.
- Mistral AI acts as your advisor, returning personalized recommendations and extracting key skills you mention or need.

### 2. 🎙️ Voice Input (Speech-to-Text)
- Click the **🎙️ Mic icon** in the chat bar to record your voice.
- Audio is sent to `/speech/stt` endpoint, converted to text via Google Speech Recognition, and populated into your input field automatically.

### 3. 🔊 Listen to Answers (Text-to-Speech)
- Click on any **AI response bubble** in the chat window.
- The `/speech/tts` endpoint converts the response text to an MP3 file using Google TTS (`gTTS`) and plays the audio directly in your browser.

### 4. 📊 Dashboard Analytics
- The Dashboard (`/dashboard`) queries your conversation history and extracted skills from SQLite.
- It generates interactive bar charts and line charts using **Plotly.js**, giving you real-time visual progress of your career development.

---

## 🧪 Running Automated Tests

To check if all routes are functioning properly, run `pytest`:
```bash
pytest
```

---

## ❓ Frequently Asked Questions & Troubleshooting

1. **`MISTRAL_API_KEY is not set` Error**:
   - Make sure you created a `.env` file in the main folder and added `MISTRAL_API_KEY=your_key`.
2. **Microphone Permission Denied**:
   - Ensure your web browser allows microphone access for `localhost`.
3. **Database not creating**:
   - SQLite auto-creates `instance/aicareerconnect.db` when you start the server using `python run.py`.

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).

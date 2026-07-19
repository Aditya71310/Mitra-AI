# AI Job Mentor Agent 🤖
### Powered by IBM Watsonx.ai Granite Models

An AI-powered career guidance web application for India's informal workforce — daily wage workers, artisans, gig workers, farmers, street vendors, domestic workers, drivers, and self-employed individuals.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat (Mitra)** | Conversational career mentor powered by IBM Granite 3.3 8B Instruct |
| 💼 **Job Recommendations** | Personalized job matches based on skills, location, and profile |
| 📋 **Government Schemes** | PM SVANidhi, PMKVY, eShram, MNREGA, PM-JAY, and 10+ more |
| 📚 **Skill Development** | Track courses, certifications, and learning progress |
| 🗺️ **Career Roadmaps** | Step-by-step AI-generated career growth plans |
| 📄 **Resume Builder** | AI-powered resume generation in simple language |
| 🌐 **10 Languages** | English, Hindi, Marathi, Tamil, Telugu, Kannada, Bengali, Gujarati, Punjabi, Odia |
| 🌙 **Dark Mode** | Full dark/light theme toggle |
| 📱 **Mobile-First** | Fully responsive Bootstrap 5 design |

---

## 🛠️ Tech Stack

- **Backend:** Python 3.11+, Flask 3.0, SQLAlchemy, Flask-Login
- **AI:** IBM Watsonx.ai SDK, Granite 3.3 8B Instruct model
- **Frontend:** Bootstrap 5.3, Bootstrap Icons, Chart.js
- **Database:** SQLite (development) / PostgreSQL (production)
- **Deployment:** IBM Cloud / Gunicorn

---

## 🚀 Quick Start

### 1. Clone / Download the Project

```bash
cd job_mentor_agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Open `.env` and fill in your credentials:

```env
IBM_API_KEY=your_ibm_cloud_api_key_here
IBM_PROJECT_ID=your_watsonx_project_id_here
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
GRANITE_MODEL_ID=ibm/granite-3-3-8b-instruct
FLASK_SECRET_KEY=generate-a-random-32-char-string
```

**Getting IBM Cloud credentials:**
1. Create a free IBM Cloud account at [cloud.ibm.com](https://cloud.ibm.com)
2. Go to **Watsonx.ai** → Create a project → Copy the **Project ID**
3. Go to **Manage** → **Access (IAM)** → **API Keys** → Create a new API Key
4. The URL is `https://us-south.ml.cloud.ibm.com` for US South region

### 5. Run the Application

```bash
python app.py
```

Open your browser at **http://localhost:5000**

---

## 🎛️ Customizing the AI Agent

All agent behavior is controlled in **`agent_instructions.py`**. No need to touch any other file!

```python
# Change the agent's name and personality
AGENT_NAME = "Mitra"
COMMUNICATION_STYLE = "friendly"   # friendly / professional / motivating / simple

# Enable/disable features
FEATURE_JOB_RECOMMENDATIONS = True
FEATURE_GOVT_SCHEMES        = True
FEATURE_SKILL_DEVELOPMENT   = True
FEATURE_RESUME_BUILDER      = True

# Focus on specific worker types
SUPPORTED_WORKER_TYPES = [
    "daily_wage_laborer", "artisan", "gig_worker",
    "farmer", "street_vendor", "domestic_worker",
    "driver", "self_employed",
]

# Customize safety rules
SAFETY_GUIDELINES = """
STRICT SAFETY RULES:
1. Never recommend suspicious job agents...
"""

# Add/remove government schemes
KEY_GOVT_SCHEMES = [
    { "name": "PM SVANidhi", "target": "street_vendor", ... },
    ...
]
```

---

## 📁 Project Structure

```
job_mentor_agent/
├── app.py                    # Flask application entry point
├── models.py                 # SQLAlchemy database models
├── watsonx_client.py         # IBM Watsonx.ai Granite integration
├── agent_instructions.py     # 🎛️ CUSTOMIZE AGENT BEHAVIOR HERE
├── requirements.txt
├── .env.example              # Copy to .env and fill credentials
│
├── routes/                   # Flask Blueprints
│   ├── auth.py               # Register, Login, Logout
│   ├── dashboard.py          # Career Dashboard
│   ├── chat.py               # AI Chat sessions & messaging
│   ├── jobs.py               # Job save/apply/track
│   ├── skills.py             # Course enrollment & progress
│   ├── schemes.py            # Government schemes explorer
│   ├── profile.py            # Worker profile management
│   ├── resume.py             # AI resume builder
│   └── api.py                # REST API (notifications, settings)
│
├── templates/                # Jinja2 HTML templates
│   ├── base.html             # Master layout (navbar, footer)
│   ├── landing.html          # Public landing page
│   ├── dashboard.html        # Career dashboard
│   ├── chat.html             # AI chat interface
│   ├── jobs.html             # Job recommendations
│   ├── skills.html           # Skill development tracker
│   ├── schemes.html          # Government schemes
│   ├── profile.html          # Worker profile view
│   ├── profile_edit.html     # Profile editor
│   ├── resume.html           # Resume builder
│   ├── auth/
│   │   ├── login.html
│   │   └── register.html
│   └── errors/
│       ├── 404.html
│       └── 500.html
│
└── static/
    ├── css/main.css          # Complete stylesheet (dark/light mode)
    └── js/
        ├── app.js            # Global utilities (theme, toasts, auth)
        └── chat.js           # Chat interface logic
```

---

## 🌐 Multilingual Support

The agent responds in the user's selected language. Supported:

| Code | Language |
|------|----------|
| `en` | English |
| `hi` | Hindi (हिंदी) |
| `mr` | Marathi (मराठी) |
| `ta` | Tamil (தமிழ்) |
| `te` | Telugu (తెలుగు) |
| `kn` | Kannada (ಕನ್ನಡ) |
| `bn` | Bengali (বাংলা) |
| `gu` | Gujarati (ગુજરાતી) |
| `pa` | Punjabi (ਪੰਜਾਬੀ) |
| `or` | Odia (ଓଡ଼ିଆ) |

Users can switch language anytime using the navbar language selector or during registration.

---

## ☁️ IBM Cloud Lite Deployment

### Option A: IBM Cloud Foundry (Free Tier)

1. **Install IBM Cloud CLI:**
   ```bash
   curl -fsSL https://clis.cloud.ibm.com/install/linux | sh
   ibmcloud login
   ibmcloud target --cf
   ```

2. **Create `manifest.yml`** in the project root:
   ```yaml
   applications:
     - name: ai-job-mentor-agent
       memory: 512M
       instances: 1
       buildpack: python_buildpack
       command: gunicorn app:create_app() --bind 0.0.0.0:$PORT
       env:
         IBM_API_KEY: your_key
         IBM_PROJECT_ID: your_project_id
         IBM_WATSONX_URL: https://us-south.ml.cloud.ibm.com
         FLASK_SECRET_KEY: your_secret_key
         FLASK_ENV: production
   ```

3. **Push to IBM Cloud:**
   ```bash
   ibmcloud cf push
   ```

### Option B: IBM Code Engine (Containerized)

1. **Create `Dockerfile`:**
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   COPY . .
   EXPOSE 8080
   CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "app:create_app()"]
   ```

2. **Deploy:**
   ```bash
   ibmcloud ce project create --name job-mentor
   ibmcloud ce app create --name job-mentor-app --image icr.io/yourns/job-mentor:latest --port 8080
   ```

### Option C: Local Production

```bash
gunicorn --workers 2 --bind 0.0.0.0:5000 "app:create_app()"
```

---

## 🔒 Security Best Practices

- ✅ Secrets stored in `.env` — never committed to git
- ✅ `.env` listed in `.gitignore`
- ✅ CSRF protection via Flask-WTF
- ✅ Password hashing via Werkzeug
- ✅ Input validation on all forms
- ✅ SQL injection prevention via SQLAlchemy ORM
- ✅ AI safety guidelines prevent scam/discriminatory advice

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|---------|
| `ValueError: IBM_API_KEY not set` | Copy `.env.example` → `.env` and add your key |
| `ImportError: ibm-watsonx-ai not found` | Run `pip install ibm-watsonx-ai` |
| `ModuleNotFoundError: flask_wtf` | Run `pip install -r requirements.txt` |
| AI responds in English despite language change | Granite models respond best in English; Hindi/Marathi are supported |
| Database not found | The app auto-creates `instance/job_mentor.db` on first run |
| Port already in use | Change `PORT=5001` in `.env` or kill existing process |

---

## 📞 Important Helplines (Built into Safety Guidelines)

- **Labour Helpline:** 14567
- **iCall Mental Health:** 9152987821
- **Skill India:** 1800-123-9626

---

## 📜 License

MIT License — Free for personal and commercial use.

---

*Built with ❤️ for India's informal workers | Powered by IBM Watsonx.ai Granite*

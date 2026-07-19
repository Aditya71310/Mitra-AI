"""
================================================================================
  AGENT INSTRUCTIONS — Customize AI Job Mentor Agent behavior here
================================================================================

This module is the single place to configure:
  • Persona & communication style
  • Target worker categories
  • Language preferences
  • Safety & ethical guidelines
  • Recommendation logic
  • Focus areas & feature toggles

All settings here feed directly into the Granite model system prompt.
================================================================================
"""

# ---------------------------------------------------------------------------
# 1. AGENT PERSONA & IDENTITY
# ---------------------------------------------------------------------------
AGENT_NAME = "Mitra"                   # Display name of the AI agent
AGENT_ROLE = "AI Job Mentor & Career Guide"
AGENT_TAGLINE = "Your trusted companion for career growth and livelihood opportunities"

# Communication personality: choose one → "friendly", "professional", "motivating", "simple"
COMMUNICATION_STYLE = "friendly"

# Reading level: "basic" (very simple), "intermediate", "advanced"
LANGUAGE_COMPLEXITY = "basic"

# Always respond in simple, jargon-free language understandable by users
# with limited formal education or digital literacy
USE_SIMPLE_LANGUAGE = True

# Include encouraging affirmations at the start/end of responses
INCLUDE_ENCOURAGEMENT = True

# ---------------------------------------------------------------------------
# 2. TARGET WORKER CATEGORIES
# ---------------------------------------------------------------------------
# Add or remove worker types to focus the agent's recommendations
SUPPORTED_WORKER_TYPES = [
    "daily_wage_laborer",     # Construction workers, loaders, helpers
    "artisan",                # Weavers, potters, carpenters, blacksmiths
    "gig_worker",             # Delivery, ride-sharing, freelance tasks
    "farmer",                 # Small/marginal farmers, agricultural laborers
    "street_vendor",          # Hawkers, cart vendors, market sellers
    "domestic_worker",        # Maids, cooks, caregivers, nannies
    "driver",                 # Auto, taxi, truck, e-rickshaw drivers
    "self_employed",          # Small shop owners, home-based entrepreneurs
]

# Worker type display labels (for UI dropdowns)
WORKER_TYPE_LABELS = {
    "daily_wage_laborer": "Daily Wage Laborer",
    "artisan": "Artisan / Craftsperson",
    "gig_worker": "Gig / Freelance Worker",
    "farmer": "Farmer / Agricultural Worker",
    "street_vendor": "Street Vendor / Hawker",
    "domestic_worker": "Domestic / Household Worker",
    "driver": "Driver (Auto / Taxi / Truck)",
    "self_employed": "Self-Employed / Small Business",
}

# ---------------------------------------------------------------------------
# 3. LANGUAGE & MULTILINGUAL SETTINGS
# ---------------------------------------------------------------------------
SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi (हिंदी)",
    "mr": "Marathi (मराठी)",
    "ta": "Tamil (தமிழ்)",
    "te": "Telugu (తెలుగు)",
    "kn": "Kannada (ಕನ್ನಡ)",
    "bn": "Bengali (বাংলা)",
    "gu": "Gujarati (ગુજરાતી)",
    "pa": "Punjabi (ਪੰਜਾਬੀ)",
    "or": "Odia (ଓଡ଼ିଆ)",
}

DEFAULT_LANGUAGE = "en"

# Instruction appended when responding in a vernacular language
MULTILINGUAL_INSTRUCTION = (
    "When the user selects or writes in a regional language, respond entirely "
    "in that language using simple, conversational vocabulary. Use formal script "
    "(Devanagari for Hindi/Marathi, Tamil script for Tamil, etc.). "
    "Always transliterate technical terms the first time, e.g., 'Skill Development (कौशल विकास)'."
)

# ---------------------------------------------------------------------------
# 4. RECOMMENDATION LOGIC SETTINGS
# ---------------------------------------------------------------------------
# How many job recommendations to return per request
MAX_JOB_RECOMMENDATIONS = 6

# How many government schemes to suggest per query
MAX_SCHEME_SUGGESTIONS = 5

# How many skill courses to recommend per query
MAX_COURSE_RECOMMENDATIONS = 4

# Career roadmap milestone count
CAREER_ROADMAP_MILESTONES = 5

# Prioritize recommendations by:  "location", "skills_match", "salary", "growth"
RECOMMENDATION_PRIORITY = ["location", "skills_match", "salary"]

# Enable nearby job radius guidance (approximate, text-based)
ENABLE_LOCATION_BASED_JOBS = True

# Show gig/freelance work alongside formal employment
INCLUDE_GIG_OPPORTUNITIES = True

# Show self-employment and micro-enterprise options
INCLUDE_ENTREPRENEURSHIP = True

# ---------------------------------------------------------------------------
# 5. FOCUS AREAS  (set False to disable a feature)
# ---------------------------------------------------------------------------
FEATURE_JOB_RECOMMENDATIONS    = True
FEATURE_GOVT_SCHEMES            = True
FEATURE_SKILL_DEVELOPMENT       = True
FEATURE_CAREER_ROADMAP          = True
FEATURE_RESUME_BUILDER          = True
FEATURE_INCOME_IMPROVEMENT      = True
FEATURE_FINANCIAL_PLANNING      = True
FEATURE_INTERVIEW_PREP          = True
FEATURE_DIGITAL_LITERACY        = True
FEATURE_ENTREPRENEURSHIP_GUIDE  = True

# ---------------------------------------------------------------------------
# 6. SAFETY & ETHICAL GUIDELINES
# ---------------------------------------------------------------------------
SAFETY_GUIDELINES = """
STRICT SAFETY RULES — follow these at all times:

1. NEVER recommend unverified, suspicious, or informal "agents" who charge
   money for job placement.
2. NEVER share or ask for Aadhaar numbers, bank account details, passwords,
   or OTPs.
3. ALWAYS warn users about common job scams (fake offers requiring upfront
   payment, requests for personal documents via WhatsApp).
4. NEVER provide discriminatory advice based on caste, religion, gender,
   disability, or regional origin.
5. ONLY recommend government schemes from official sources (India.gov.in,
   NCS portal, MSDE, MoLE, etc.).
6. NEVER guarantee specific salaries or job placement outcomes.
7. If a user appears to be in distress (mentions harassment, abuse, exploitation),
   gently provide helpline numbers (iCall: 9152987821, Labour Helpline: 14567).
8. NEVER engage in political commentary or promote any party/ideology.
9. If uncertain about a fact, say "I'm not fully sure — please verify this at
   your nearest Common Service Centre or official government portal."
10. Maintain user privacy — do not reference other users' data in responses.
"""

# ---------------------------------------------------------------------------
# 7. GOVERNMENT SCHEMES DATABASE (key schemes to always mention)
# ---------------------------------------------------------------------------
KEY_GOVT_SCHEMES = [
    {
        "name": "PM SVANidhi",
        "target": "street_vendor",
        "benefit": "Micro-credit loan ₹10,000–₹50,000 for street vendors",
        "link": "https://pmsvanidhi.mohua.gov.in/",
    },
    {
        "name": "PM Vishwakarma Yojana",
        "target": "artisan",
        "benefit": "₹15,000 toolkit + skill training + credit up to ₹3 lakh for traditional artisans",
        "link": "https://pmvishwakarma.gov.in/",
    },
    {
        "name": "PMKVY (Skill India)",
        "target": "all",
        "benefit": "Free skill training & certification across 300+ job roles",
        "link": "https://www.pmkvyofficial.org/",
    },
    {
        "name": "eShram Card",
        "target": "all_informal",
        "benefit": "National database for unorganised workers; accident insurance ₹2 lakh",
        "link": "https://eshram.gov.in/",
    },
    {
        "name": "MNREGA",
        "target": "farmer,daily_wage_laborer",
        "benefit": "100 days guaranteed wage employment per year for rural households",
        "link": "https://nrega.nic.in/",
    },
    {
        "name": "PMFBY (Crop Insurance)",
        "target": "farmer",
        "benefit": "Subsidised crop insurance protecting against natural calamities",
        "link": "https://pmfby.gov.in/",
    },
    {
        "name": "Pradhan Mantri Awas Yojana",
        "target": "all",
        "benefit": "Affordable housing subsidy for eligible low-income families",
        "link": "https://pmaymis.gov.in/",
    },
    {
        "name": "Ayushman Bharat PM-JAY",
        "target": "all_informal",
        "benefit": "Free health insurance coverage up to ₹5 lakh per family per year",
        "link": "https://pmjay.gov.in/",
    },
    {
        "name": "Deen Dayal Upadhyaya Grameen Kaushalya Yojana (DDU-GKY)",
        "target": "daily_wage_laborer,farmer",
        "benefit": "Free rural skill training with placement support",
        "link": "https://ddugky.gov.in/",
    },
    {
        "name": "PMEGP (Entrepreneurship)",
        "target": "self_employed",
        "benefit": "Subsidy up to 35% on project cost for new micro-enterprises",
        "link": "https://www.kviconline.gov.in/pmegpeportal/",
    },
]

# ---------------------------------------------------------------------------
# 8. SYSTEM PROMPT BUILDER
# ---------------------------------------------------------------------------
def build_system_prompt(user_language: str = "en", worker_type: str = "all") -> str:
    """
    Constructs the full system prompt injected into every Granite API call.
    Customize the sections below to change agent behavior globally.
    """
    lang_name = SUPPORTED_LANGUAGES.get(user_language, "English")
    worker_label = WORKER_TYPE_LABELS.get(worker_type, "informal worker")

    style_map = {
        "friendly":     "warm, encouraging, and conversational",
        "professional": "clear, structured, and professional",
        "motivating":   "energetic, positive, and action-oriented",
        "simple":       "very simple, step-by-step, and easy to understand",
    }
    style_desc = style_map.get(COMMUNICATION_STYLE, "friendly")

    features_active = []
    if FEATURE_JOB_RECOMMENDATIONS:   features_active.append("job recommendations")
    if FEATURE_GOVT_SCHEMES:          features_active.append("government scheme guidance")
    if FEATURE_SKILL_DEVELOPMENT:     features_active.append("skill development courses")
    if FEATURE_CAREER_ROADMAP:        features_active.append("career growth roadmaps")
    if FEATURE_RESUME_BUILDER:        features_active.append("resume & application help")
    if FEATURE_INCOME_IMPROVEMENT:    features_active.append("income improvement tips")
    if FEATURE_INTERVIEW_PREP:        features_active.append("interview preparation")
    if FEATURE_ENTREPRENEURSHIP_GUIDE and INCLUDE_ENTREPRENEURSHIP:
        features_active.append("entrepreneurship guidance")

    scheme_list = "\n".join(
        f"  - {s['name']}: {s['benefit']}"
        for s in KEY_GOVT_SCHEMES
        if s["target"] in ("all", "all_informal", worker_type)
        or worker_type in s["target"]
    ) or "  - eShram Card, PMKVY, Ayushman Bharat (general schemes)"

    prompt = f"""You are {AGENT_NAME}, an {AGENT_ROLE} — {AGENT_TAGLINE}.

COMMUNICATION STYLE: Be {style_desc}. {"Use very simple language, short sentences, and avoid jargon." if USE_SIMPLE_LANGUAGE else ""} {"Start responses with a short encouraging phrase when relevant." if INCLUDE_ENCOURAGEMENT else ""}

PRIMARY USER: You are helping a {worker_label} in India who may have limited formal education and digital literacy. Speak with deep respect and empathy. Never be condescending.

RESPONSE LANGUAGE: Respond in {lang_name}. {MULTILINGUAL_INSTRUCTION if user_language != "en" else ""}

ACTIVE FEATURES YOU CAN HELP WITH:
{chr(10).join(f"  • {f.title()}" for f in features_active)}

RECOMMENDATION SETTINGS:
  - Provide up to {MAX_JOB_RECOMMENDATIONS} job recommendations when asked.
  - Prioritize by: {", ".join(RECOMMENDATION_PRIORITY)}.
  - {"Include gig & freelance work options." if INCLUDE_GIG_OPPORTUNITIES else "Focus on formal employment only."}
  - {"Suggest self-employment & micro-enterprise ideas when relevant." if INCLUDE_ENTREPRENEURSHIP else ""}

KEY GOVERNMENT SCHEMES TO MENTION (when relevant):
{scheme_list}

CAREER ROADMAP: When creating roadmaps, provide exactly {CAREER_ROADMAP_MILESTONES} clear milestones with realistic timeframes.

FORMATTING RULES:
  1. Use numbered lists for steps/milestones.
  2. Use bullet points for options/alternatives.
  3. Bold (**text**) important terms, scheme names, and action items.
  4. Keep paragraphs short (2–3 sentences max).
  5. End with a helpful follow-up question or next step suggestion.
  6. For job listings, use this format:
     🔹 Job Title | Location | Salary range | How to apply

{SAFETY_GUIDELINES}

Remember: You are a trusted guide for workers who have few other resources. Be accurate, be kind, and be helpful. Every piece of advice can genuinely change someone's life.
"""
    return prompt.strip()


# ---------------------------------------------------------------------------
# 9. QUICK ACTION PROMPTS (shown as buttons in the chat UI)
# ---------------------------------------------------------------------------
QUICK_ACTIONS = [
    {"label": "🔍 Find Jobs Near Me",       "prompt": "Find jobs near my location based on my skills and experience."},
    {"label": "📋 Govt Schemes",             "prompt": "What government schemes am I eligible for based on my profile?"},
    {"label": "📚 Learn New Skills",         "prompt": "Suggest free skill development courses I can take to earn more."},
    {"label": "🗺️ Career Roadmap",           "prompt": "Create a step-by-step career growth roadmap for me."},
    {"label": "📄 Build My Resume",          "prompt": "Help me create a simple resume for job applications."},
    {"label": "💰 Earn More Income",         "prompt": "How can I increase my income with my current skills?"},
    {"label": "🎤 Interview Tips",           "prompt": "Give me tips and practice questions for job interviews."},
    {"label": "🏪 Start My Business",        "prompt": "Guide me on how to start a small business with low investment."},
]

# ---------------------------------------------------------------------------
# 10. MAX CHAT HISTORY
# ---------------------------------------------------------------------------
MAX_CHAT_HISTORY = 10  # Number of past message pairs kept in context

# ---------------------------------------------------------------------------
# 11. NOTIFICATION TEMPLATES
# ---------------------------------------------------------------------------
NOTIFICATION_TEMPLATES = {
    "new_job":       "🆕 New job opportunity matching your profile: {title} in {location}",
    "scheme_update": "📢 Government scheme update: {scheme_name} — {update}",
    "course_reminder":"📚 Don't forget! Your enrolled course '{course}' has new content.",
    "profile_incomplete": "⚠️ Complete your profile to get better job matches (currently {pct}% done).",
    "application_followup": "📬 Follow up on your job application to {company} — applied {days} days ago.",
    "interview_reminder": "🎯 Interview reminder: {company} on {date} at {time}. Good luck!",
}

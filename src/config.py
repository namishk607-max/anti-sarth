"""Application configuration, constants, and supported languages."""

APP_NAME = "Anti-Sarth"
APP_TAGLINE = "Understand official documents. Take the right action."
HACKATHON_BADGE = "Edvinci AI Hackathon 2026 · PS-03"

NAV_PAGES = [
    "Home",
    "Understand Document",
    "Ask AI",
    "My Documents",
    "Settings",
]

LANGUAGES = {
    "English": {
        "native": "English",
        "code": "en",
        "description": "Plain, everyday English",
    },
    "Hindi": {
        "native": "हिन्दी",
        "code": "hi",
        "description": "सरल और स्पष्ट हिन्दी",
    },
    "Punjabi": {
        "native": "ਪੰਜਾਬੀ",
        "code": "pa",
        "description": "ਸਧਾਰਨ ਅਤੇ ਸਪਸ਼ਟ ਪੰਜਾਬੀ",
    },
}

DEFAULT_LANGUAGE = "English"

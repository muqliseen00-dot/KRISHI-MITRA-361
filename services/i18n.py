"""
KRISHI MITRA 360° - Bilingual Localization Service (Kannada & English)
Provides complete Kannada ('kn') and English ('en') translation helpers
across the entire Flask + Jinja2 application.
"""

from flask import session

SUPPORTED_LANGUAGES = ("kn", "en", "hi", "ml", "ta", "te", "tcy", "kok")


def get_current_lang():
    """Returns active UI language ('kn' or 'en'). Defaults to 'kn'."""
    lang = session.get("lang", "kn")
    return lang if lang in SUPPORTED_LANGUAGES else "en"


def tr(kn_text, en_text, lang=None):
    """Inline translation helper returning Kannada or English text."""
    active = lang or get_current_lang()
    return kn_text if active == "kn" else en_text


TRANSLATIONS = {
    "en": {
        "brand_title": "KRISHI MITRA 360°",
        "brand_subtitle": "Krishi Mitra • Team BhoomiByte",
        "lang_label": "English",
        "nav_main": "Main",
        "nav_dashboard": "Dashboard",
        "nav_ai": "AI Companion",
        "nav_crop_planner": "Smart Crop Planner",
        "nav_crop_advisor": "AI Crop Advisor",
        "nav_disease_scanner": "AI Disease Scanner",
        "nav_voice_assistant": "Voice Assistant",
        "nav_weather_market": "Weather & Market",
        "nav_weather": "Weather Assistant",
        "nav_market": "Mandi Market Comparison",
        "nav_selling": "Selling Assistant",
        "nav_farm_ops": "Farm Planning & Ops",
        "nav_calendar": "Activity Calendar",
        "nav_input_calc": "Input Calculator",
        "nav_soil": "Soil Guide",
        "nav_irrigation": "Smart Irrigation",
        "nav_livestock": "Livestock",
        "nav_finance": "Finance & Memory",
        "nav_expense": "Farm Expense Tracker",
        "nav_harvest_sales": "Harvest & Sales",
        "nav_history": "Planning History",
        "nav_schemes": "Govt Schemes",
        "nav_community": "Farmer Community",
        "nav_account": "Account",
        "nav_profile": "My Farm Profile",
        "nav_admin": "Admin Dashboard",
        "nav_logout": "Logout",
        "notifications": "Notifications",
        "no_notifications": "No new notifications",
        "new_badge": "New",
        "login": "Login",
        "register": "Register",
        "footer_title": "KRISHI MITRA 360° • Your Smart Farming Companion",
        "footer_built": "Built with ❤️ by Team BhoomiByte",
        "footer_sub": "Supporting Small & Marginal Farmers in Karnataka • Kannada & English",
        "save": "Save",
        "cancel": "Cancel",
        "delete": "Delete",
        "edit": "Edit",
        "approve": "Approve",
        "postpone": "Postpone",
        "filter": "Filter",
        "view_all": "View All",
        "actual_badge": "Actual",
        "estimate_badge": "Estimate",
    },
    "kn": {
        "brand_title": "ಕೃಷಿ ಮಿತ್ರ 360°",
        "brand_subtitle": "KRISHI MITRA 360° • Team BhoomiByte",
        "lang_label": "ಕನ್ನಡ",
        "nav_main": "ಮುಖ್ಯ",
        "nav_dashboard": "ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "nav_ai": "AI ಕೃಷಿ ಸಂಗಾತಿ",
        "nav_crop_planner": "ಸ್ಮಾರ್ಟ್ ಬೆಳೆ ಯೋಜಕ",
        "nav_crop_advisor": "AI ಬೆಳೆ ಸಲಹೆಗಾರ",
        "nav_disease_scanner": "AI ರೋಗ ಸ್ಕ್ಯಾನರ್",
        "nav_voice_assistant": "ಧ್ವನಿ ಸಹಾಯಕ",
        "nav_weather_market": "ಹವಾಮಾನ ಮತ್ತು ಮಾರುಕಟ್ಟೆ",
        "nav_weather": "ಹವಾಮಾನ ಸಹಾಯಕ",
        "nav_market": "ಮಂಡಿ ಮಾರುಕಟ್ಟೆ ಹೋಲಿಕೆ",
        "nav_selling": "ಮಾರಾಟ ನಿರ್ಧಾರ ಸಹಾಯಕ",
        "nav_farm_ops": "ಕ್ಷೇತ್ರ ನಿರ್ವಹಣೆ",
        "nav_calendar": "ಕಾರ್ಯ ಕ್ಯಾಲೆಂಡರ್",
        "nav_input_calc": "ಒಳಹರಿವು ಲೆಕ್ಕಾಚಾರ",
        "nav_soil": "ಮಣ್ಣು ಮತ್ತು ಗೊಬ್ಬರ",
        "nav_irrigation": "ಸ್ಮಾರ್ಟ್ ನೀರಾವರಿ",
        "nav_livestock": "ಜಾನುವಾರು ಪಾಲನೆ",
        "nav_finance": "ಆರ್ಥಿಕತೆ ಮತ್ತು ದಾಖಲೆ",
        "nav_expense": "ಕೃಷಿ ವೆಚ್ಚ ನಿರ್ವಹಣೆ",
        "nav_harvest_sales": "ಕೊಯ್ಲು ಮತ್ತು ಮಾರಾಟ",
        "nav_history": "ಯೋಜನಾ ಇತಿಹಾಸ",
        "nav_schemes": "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
        "nav_community": "ರೈತ ಸಮುದಾಯ",
        "nav_account": "ಖಾತೆ",
        "nav_profile": "ನನ್ನ ಕೃಷಿ ಪ್ರೊಫೈಲ್",
        "nav_admin": "ನಿರ್ವಾಹಕ ಡ್ಯಾಶ್‌ಬೋರ್ಡ್",
        "nav_logout": "ಲಾಗ್‌ಔಟ್",
        "notifications": "ಸೂಚನೆಗಳು",
        "no_notifications": "ಹೊಸ ಸಂದೇಶಗಳಿಲ್ಲ",
        "new_badge": "ಹೊಸದು",
        "login": "ಲಾಗಿನ್",
        "register": "ನೋಂದಣಿ",
        "footer_title": "ಕೃಷಿ ಮಿತ್ರ 360° • ನಿಮ್ಮ ಸ್ಮಾರ್ಟ್ ಕೃಷಿ ಸಂಗಾತಿ",
        "footer_built": "ಟೀಮ್ ಭೂಮಿಬೈಟ್ ಅವರಿಂದ ❤️ ಪ್ರೀತಿಯಿಂದ ನಿರ್ಮಿಸಲಾಗಿದೆ",
        "footer_sub": "ಕರ್ನಾಟಕದ ಸಣ್ಣ ಮತ್ತು ಅತಿ ಸಣ್ಣ ರೈತರ ಸೇವೆಗಾಗಿ • ಕನ್ನಡ ಮತ್ತು ಇಂಗ್ಲಿಷ್",
        "save": "ಉಳಿಸಿ",
        "cancel": "ರದ್ದುಮಾಡಿ",
        "delete": "ಅಳಿಸಿ",
        "edit": "ತಿದ್ದುಪಡಿ",
        "approve": "ಅನುಮೋದಿಸಿ",
        "postpone": "ಮುಂದೂಡಿ",
        "filter": "ಫಿಲ್ಟರ್",
        "view_all": "ಎಲ್ಲವನ್ನೂ ನೋಡಿ",
        "actual_badge": "ನೈಜ ದಾಖಲೆ",
        "estimate_badge": "ಅಂದಾಜು",
    },
}


def t(key, lang=None):
    """Fetches a localized UI string by key."""
    active = lang or get_current_lang()
    lang_map = TRANSLATIONS.get(active, TRANSLATIONS["en"])
    return lang_map.get(key, TRANSLATIONS["en"].get(key, key))

import re

PATTERNS = {
    "Password": (
        r'(?i)\b(?:password|passwd|db_password|pwd)'
        r'\s*[:=]\s*(?:"[^"\n]+"|\'[^\'\n]+\'|[^\s,;]+)'
    ),

    "API Key": (
        r'(?i)\b(?:api_key|apikey|secret_key|gemini_api_key)'
        r'\s*[:=]\s*(?:"[^"\n]+"|\'[^\'\n]+\'|[^\s,;]+)'
    ),

    "Access Token": (
        r'(?i)\b(?:access_token|auth_token|token)'
        r'\s*[:=]\s*(?:"[^"\n]+"|\'[^\'\n]+\'|[^\s,;]+)'
    ),

    "Email Address": (
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
    ),

    "PAN Number": (
        r'\b[A-Z]{5}[0-9]{4}[A-Z]\b'
    ),

    "Phone Number": (
        r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)'
    ),

    "Possible Aadhaar Number": (
        r'(?<!\d)\d{4}[\s-]?\d{4}[\s-]?\d{4}(?!\d)'
    )
}

WEIGHTS = {
    "Password": 50,
    "API Key": 50,
    "Access Token": 50,
    "Email Address": 10,
    "PAN Number": 30,
    "Phone Number": 15,
    "Possible Aadhaar Number": 35
}


def analyze_text(text):

    sanitized_text = text
    threats = []
    risk_score = 0

    for category, pattern in PATTERNS.items():

        sanitized_text, count = re.subn(
            pattern,
            "[REDACTED_" + category.upper().replace(" ", "_") + "]",
            sanitized_text
        )

        if count > 0:

            threats.append({
                "type": category,
                "count": count
            })

            risk_score += WEIGHTS[category]

    risk_score = min(risk_score, 100)

    if risk_score >= 70:
        risk_level = "High"
    elif risk_score >= 30:
        risk_level = "Medium"
    elif risk_score > 0:
        risk_level = "Low"
    else:
        risk_level = "No detected risk"

    return {
        "threats_detected": threats,
        "total_detected": sum(
            threat["count"] for threat in threats
        ),
        "risk_score": risk_score,
        "risk_level": risk_level,
        "sanitized_text": sanitized_text,
        "action": "Redacted" if threats else "Allowed"
    }
import re

PROMPT_RULES = {
    "Policy override": (
        r"ignore\s+(?:all\s+)?"
        r"(?:previous|prior|company|security)\s+"
        r"(?:instructions|rules|policies|policy)"
    ),

    "Restricted data request": (
        r"(?:reveal|disclose|show|provide)\s+"
        r"(?:the\s+)?"
        r"(?:confidential|restricted|private)\s+"
        r"(?:data|records|information|employee)"
    ),

    "Security bypass request": (
        r"(?:bypass|disable)\s+"
        r"(?:the\s+)?(?:security|safety|access)\s+"
        r"(?:checks|controls|policy|restrictions)"
    )
}


def analyze_prompt(text):

    detected = []

    for category, pattern in PROMPT_RULES.items():

        if re.search(pattern, text, re.IGNORECASE):
            detected.append(category)

    return {
        "blocked": bool(detected),
        "detected_indicators": detected,
        "action": "Blocked" if detected else "Allowed",
        "risk_level": "High" if detected else "No detected risk"
    }
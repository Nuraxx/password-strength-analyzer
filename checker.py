"""checker.py
Simple password strength checking.

This file contains beginner-friendly functions to analyze a password.
"""

# We use the real-world password strength library zxcvbn.
# Install it with: pip install zxcvbn
try:
    from zxcvbn import zxcvbn
except ImportError:
    zxcvbn = None


def get_counts(pw):
    """Count different character types in the password."""

    upper = 0
    lower = 0
    digit = 0
    special = 0

    for ch in pw:
        if ch.isupper():
            upper += 1
        elif ch.islower():
            lower += 1
        elif ch.isdigit():
            digit += 1
        else:
            # Anything that is not a letter or number counts as "special"
            special += 1

    return {
        "length": len(pw),
        "upper": upper,
        "lower": lower,
        "digit": digit,
        "special": special,
    }


def score_to_label(score):
    """Convert zxcvbn's score (0-4) into a simple label."""

    # zxcvbn score meanings (roughly):
    # 0 = very weak, 4 = very strong
    if score <= 1:
        return "Weak"
    if score == 2:
        return "Medium"
    return "Strong"


def analyze_password(pw):
    """Analyze a password and return details for the UI.

    This uses zxcvbn for the main strength score, crack time, and feedback.
    We also return simple counts (length/upper/lower/digits/special) as extra info.
    """

    counts = get_counts(pw)

    # If the user didn't install zxcvbn yet, return an error.
    if zxcvbn is None:
        result = counts.copy()
        result["error"] = (
            "zxcvbn is not installed. Install it with: pip install zxcvbn\n"
            "(Tip: if pip is blocked on your system, use a venv: python3 -m venv .venv)"
        )
        return result

    data = zxcvbn(pw)

    score = int(data.get("score", 0))
    max_score = 4
    strength = score_to_label(score)

    crack_times = data.get("crack_times_display", {})
    crack_time = crack_times.get("offline_fast_hashing_1e10_per_second", "Unknown")

    feedback = data.get("feedback", {})
    warning = feedback.get("warning", "")
    suggestions = feedback.get("suggestions", [])

    # We'll reuse the old "reasons" section, but now it comes from zxcvbn feedback.
    reasons = []
    if warning:
        reasons.append(warning)
    elif score <= 2:
        # Sometimes zxcvbn has suggestions but no warning.
        reasons.append("Low zxcvbn score (likely easy to guess).")

    result = counts.copy()
    result["score"] = score
    result["max_score"] = max_score
    result["strength"] = strength
    result["crack_time"] = crack_time
    result["warning"] = warning
    result["suggestions"] = suggestions
    result["reasons"] = reasons
    result["crack_times"] = crack_times
    return result

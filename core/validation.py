"""Input validation shared by UI forms and persistence operations."""
import math
from .calculations import DEFAULT_GRADES


def validate_subject(name, credits, grade, grading_scheme=None):
    if not str(name).strip():
        raise ValueError("Subject name cannot be empty.")
    try:
        credit_value = float(credits)
    except (TypeError, ValueError):
        raise ValueError("Credits must be a positive number.") from None
    if not math.isfinite(credit_value) or credit_value <= 0:
        raise ValueError("Credits must be greater than zero.")
    scheme = grading_scheme or DEFAULT_GRADES
    normalized = str(grade).strip().upper()
    if normalized not in scheme:
        raise ValueError(f"Invalid grade. Choose from: {', '.join(scheme)}.")
    return str(name).strip(), credit_value, normalized

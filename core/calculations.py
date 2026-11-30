"""Pure academic calculations used by both the interface and tests."""
import math

DEFAULT_GRADES = {"O": 10, "A+": 9, "A": 8, "B+": 7, "B": 6, "C": 5, "P": 4, "F": 0}


def grade_points(grade, grading_scheme=None):
    scheme = grading_scheme or DEFAULT_GRADES
    key = str(grade).strip().upper()
    if key not in scheme:
        raise ValueError(f"Invalid grade '{grade}'. Choose from: {', '.join(scheme)}.")
    return float(scheme[key])


def calculate_sgpa(subjects, grading_scheme=None):
    """Return (credits, weighted grade points, SGPA) from subject mappings."""
    credits = weighted = 0.0
    for subject in subjects:
        credit = float(subject["credits"])
        if not math.isfinite(credit) or credit <= 0:
            raise ValueError("Credits must be greater than zero.")
        points = grade_points(subject["grade"], grading_scheme)
        credits += credit
        weighted += credit * points
    if credits == 0:
        raise ValueError("Add at least one valid subject before calculating SGPA.")
    return credits, weighted, weighted / credits


def calculate_cgpa(semesters, grading_scheme=None):
    """Calculate directly from all subjects to avoid rounded SGPA errors."""
    all_subjects = [subject for semester in semesters for subject in semester.get("subjects", [])]
    credits, weighted, cgpa = calculate_sgpa(all_subjects, grading_scheme)
    return credits, weighted, cgpa


def percentage_from_cgpa(cgpa, multiplier=9.5):
    multiplier = float(multiplier)
    if not math.isfinite(multiplier) or multiplier <= 0:
        raise ValueError("The percentage multiplier must be greater than zero.")
    return float(cgpa) * multiplier


def find_backlogs(semesters):
    return [dict(subject, semester=semester["name"]) for semester in semesters
            for subject in semester.get("subjects", []) if str(subject["grade"]).strip().upper() == "F"]

"""CSV and PDF report generation."""
import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from .calculations import calculate_cgpa, calculate_sgpa, percentage_from_cgpa, find_backlogs


def export_csv(path, student_name, semesters, scheme, multiplier):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["GradePoint Academic Results", student_name])
        writer.writerow(["Semester", "Subject", "Credits", "Grade", "Grade Points"])
        for semester in semesters:
            for subject in semester["subjects"]:
                writer.writerow([semester["name"], subject["name"], subject["credits"], subject["grade"], scheme[subject["grade"]]])
        included = [semester for semester in semesters if semester["subjects"]]
        if included:
            credits, weighted, cgpa = calculate_cgpa(included, scheme)
            writer.writerow([]); writer.writerow(["Cumulative Credits", credits]); writer.writerow(["Weighted Grade Points", weighted])
            writer.writerow(["CGPA", f"{cgpa:.2f}"]); writer.writerow(["Percentage", f"{percentage_from_cgpa(cgpa,multiplier):.2f}%"])
            writer.writerow(["Backlogs", len(find_backlogs(semesters))])


def export_pdf(path, student_name, semesters, scheme, multiplier):
    styles = getSampleStyleSheet()
    story = [Paragraph("GradePoint · Academic Report", styles["Title"]), Paragraph(f"Student: {student_name}", styles["Normal"]), Spacer(1, 16)]
    data = [["Semester", "Subject", "Credits", "Grade", "Points"]]
    for semester in semesters:
        for subject in semester["subjects"]:
            data.append([semester["name"], subject["name"], f"{subject['credits']:g}", subject["grade"], f"{scheme[subject['grade']]:g}"])
    table = Table(data, repeatRows=1, colWidths=[100, 205, 55, 50, 55])
    table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#202B3B")),("TEXTCOLOR",(0,0),(-1,0),colors.white),
                               ("GRID",(0,0),(-1,-1),.4,colors.HexColor("#D7DEE8")),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F3F6FA")]),
                               ("PADDING",(0,0),(-1,-1),7)]))
    story.extend([table, Spacer(1, 18)])
    included = [semester for semester in semesters if semester["subjects"]]
    if included:
        credits, weighted, cgpa = calculate_cgpa(included, scheme)
        story.append(Paragraph(f"Cumulative credits: {credits:g} &nbsp; · &nbsp; CGPA: {cgpa:.2f} &nbsp; · &nbsp; Percentage: {percentage_from_cgpa(cgpa,multiplier):.2f}%", styles["Heading2"]))
    story.append(Paragraph(f"Backlogs: {len(find_backlogs(semesters))} &nbsp; · &nbsp; Percentage formula: CGPA × {multiplier:g}", styles["Normal"]))
    SimpleDocTemplate(path, pagesize=letter, rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42).build(story)

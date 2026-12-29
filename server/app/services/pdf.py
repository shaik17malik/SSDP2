from datetime import datetime, timezone
from io import BytesIO
from typing import Any, Dict, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_student_pdf_report(
    student: Dict[str, Any],
    metrics: Dict[str, Any],
    recent_assessments: List[Dict[str, Any]],
    homework_records: List[Dict[str, Any]],
) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "SSDPTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "SSDPSubtitle",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#475569"),
        spaceAfter=14,
    )
    section_style = ParagraphStyle(
        "SSDPSection",
        parent=styles["Heading2"],
        fontSize=12.5,
        textColor=colors.HexColor("#312e81"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "SSDPBody",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#1e293b"),
        leading=13,
    )

    elements = []
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    elements.append(Paragraph("Student Skill Development Platform (SSDP)", title_style))
    elements.append(Paragraph(f"Official Student Progress & Assessment Report • Generated {now_str}", subtitle_style))

    meta_rows = [
        ["Student Name", student.get("full_name", "—"), "USN", student.get("usn", "—")],
        ["Email", student.get("email", "—"), "Branch / Sem", f"{student.get('branch', '—')} • Sem {student.get('semester', '—')}"],
        ["Institute", student.get("institute_name", "—"), "XP / Streak", f"{student.get('points', 0)} XP • {student.get('streak_days', 1)} days"],
    ]
    meta_table = Table(meta_rows, colWidths=[1.2 * inch, 2.5 * inch, 1.15 * inch, 2.35 * inch])
    meta_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#eef2ff")),
                ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#eef2ff")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1e293b")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(meta_table)

    elements.append(Paragraph("Overall Learning & Assessment Summary", section_style))
    summary_rows = [
        ["Metric", "Actual Performance"],
        ["Overall Learning Progress", f"{metrics.get('overall_progress', 0)}% ({metrics.get('completed_modules', 0)}/{metrics.get('total_modules', 0)} modules)"],
        ["Practice Accuracy", f"{metrics.get('practice_accuracy', 0)}% ({metrics.get('practice_attempts_count', 0)} practice attempts)"],
        ["Homework Completion", f"{metrics.get('homework_completed', 0)}/{metrics.get('homework_total', 0)} submitted (Avg: {metrics.get('homework_average', 0)}%)"],
        ["Assessments Average", f"{metrics.get('assessment_score', 0)}% ({metrics.get('assessments_taken', 0)} assessments completed)"],
    ]
    summary_table = Table(summary_rows, colWidths=[3.0 * inch, 4.2 * inch])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#312e81")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(summary_table)

    elements.append(Paragraph("Section-Wise Performance", section_style))
    sec_rows = [["Section", "Modules Completed", "Learning Progress", "Practice Accuracy", "Assessment Avg"]]
    for s in metrics.get("section_stats", []):
        sec_rows.append(
            [
                s["section"],
                f"{s['completed_modules']} / {s['total_modules']}",
                f"{s['learning_progress']}%",
                f"{s['practice_accuracy']}%",
                f"{s['assessment_score']}%",
            ]
        )
    sec_table = Table(sec_rows, colWidths=[2.2 * inch, 1.3 * inch, 1.3 * inch, 1.2 * inch, 1.2 * inch])
    sec_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(sec_table)

    elements.append(Paragraph("Recent Assessment Attempts", section_style))
    if not recent_assessments:
        elements.append(Paragraph("No independent assessments completed yet.", body_style))
    else:
        for a in recent_assessments[:6]:
            elements.append(
                Paragraph(
                    f"<b>{a.get('assessment_title', 'Assessment')}</b> ({a.get('category', '')}) — "
                    f"Score: {a.get('marks_obtained', 0)}/{a.get('total_marks', 0)} ({a.get('accuracy_percent', 0)}%) • "
                    f"Time: {a.get('time_taken_seconds', 0)}s",
                    body_style,
                )
            )
            elements.append(Spacer(1, 3))

    elements.append(Paragraph("Homework Evaluations", section_style))
    if not homework_records:
        elements.append(Paragraph("No homework submissions recorded yet.", body_style))
    else:
        for h in homework_records[:6]:
            elements.append(
                Paragraph(
                    f"<b>{h.get('homework_title', 'Homework')}</b> — Status: {h.get('status', 'submitted')} | "
                    f"Marks: {h.get('marks_awarded', 'Pending')} | Feedback: {h.get('feedback', 'Awaiting review')}",
                    body_style,
                )
            )
            elements.append(Spacer(1, 3))

    doc.build(elements)
    return buffer.getvalue()

"""Downloadable PDF Career Advisory Report generator."""
from __future__ import annotations

import io
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_advisory_pdf(
    candidate_name: str,
    resume_filename: str,
    eval_score: float,
    eval_details: Dict[str, Any],
    recommendations: List[Dict[str, Any]],
) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4, leftMargin=1.8 * cm, rightMargin=1.8 * cm, topMargin=1.8 * cm, bottomMargin=1.8 * cm
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleCustom", parent=styles["Heading1"], fontSize=18, textColor=colors.HexColor("#0f172a"), spaceAfter=6
    )
    sub_style = ParagraphStyle(
        "SubCustom", parent=styles["Normal"], fontSize=9.5, textColor=colors.HexColor("#475569"), spaceAfter=14
    )
    h2_style = ParagraphStyle(
        "H2Custom", parent=styles["Heading2"], fontSize=13, textColor=colors.HexColor("#1e293b"), spaceBefore=12, spaceAfter=6
    )
    body_style = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontSize=9.5, leading=13.5, textColor=colors.HexColor("#334155"))

    story = [
        Paragraph("CareerPath AI — Career Advisory Report", title_style),
        Paragraph(
            f"Candidate: <b>{candidate_name}</b> &nbsp;|&nbsp; Resume: <b>{resume_filename}</b> &nbsp;|&nbsp; "
            f"Completeness Score: <b>{eval_score}/100</b>",
            sub_style,
        ),
        Paragraph(
            "Note: This report is a career decision-support summary. Semantic match scores reflect profile-to-role text "
            "similarity and are not hiring probability estimates.",
            ParagraphStyle("Note", parent=body_style, fontSize=8, textColor=colors.HexColor("#64748b"), spaceAfter=10),
        ),
        Paragraph("1. Resume Evaluation Highlights", h2_style),
    ]

    for suggestion in (eval_details.get("suggestions") or [])[:6]:
        story.append(Paragraph(f"• {suggestion}", body_style))

    story.append(Spacer(1, 0.35 * cm))
    story.append(Paragraph("2. Top Career Recommendations", h2_style))

    if recommendations:
        table_data = [["Role Title", "Domain", "Semantic Match", "Readiness", "Matched / Missing"]]
        for rec in recommendations[:8]:
            gap = rec.get("gap_summary") or {}
            table_data.append(
                [
                    rec.get("role_title", ""),
                    rec.get("domain", ""),
                    f"{rec.get('match_percentage', 0)}%",
                    f"{gap.get('weighted_readiness_pct', 0)}%",
                    f"{gap.get('matched_count', 0)} / {gap.get('missing_count', 0)}",
                ]
            )
        tbl = Table(table_data, colWidths=[4.8 * cm, 3.6 * cm, 2.8 * cm, 2.5 * cm, 3.2 * cm])
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
                    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(tbl)
        story.append(Spacer(1, 0.35 * cm))

        top = recommendations[0]
        gap = top.get("gap_summary") or {}
        missing = gap.get("missing") or []
        story.append(Paragraph(f"3. Priority Skill Gaps for {top.get('role_title', 'Top Role')}", h2_style))
        if missing:
            story.append(Paragraph("Focus skills to acquire: " + ", ".join(missing[:10]), body_style))
        else:
            story.append(Paragraph("No missing skills identified for this target role.", body_style))

    doc.build(story)
    return buf.getvalue()

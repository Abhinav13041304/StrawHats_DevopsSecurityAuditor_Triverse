"""
SecureShip — PDF Report Generator
Generates professional PDF security audit reports using reportlab.
"""

from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import time


# Colors
DARK_BG = colors.HexColor("#09090b")
ACCENT = colors.HexColor("#3b82f6")
CRITICAL_COLOR = colors.HexColor("#ef4444")
HIGH_COLOR = colors.HexColor("#f97316")
MEDIUM_COLOR = colors.HexColor("#eab308")
LOW_COLOR = colors.HexColor("#22c55e")
TEXT_GRAY = colors.HexColor("#71717a")
WHITE = colors.HexColor("#fafafa")

SEVERITY_COLORS = {
    "CRITICAL": CRITICAL_COLOR,
    "HIGH": HIGH_COLOR,
    "MEDIUM": MEDIUM_COLOR,
    "LOW": LOW_COLOR,
}


def generate_pdf(scan_data: dict) -> bytes:
    """Generate a styled PDF report from scan results."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
    )

    styles = getSampleStyleSheet()

    # Custom styles
    styles.add(ParagraphStyle(
        "ReportTitle", parent=styles["Title"],
        fontSize=28, textColor=colors.HexColor("#111827"),
        spaceAfter=4 * mm, fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "ReportSubtitle", parent=styles["Normal"],
        fontSize=12, textColor=TEXT_GRAY,
        spaceAfter=8 * mm
    ))
    styles.add(ParagraphStyle(
        "SectionHeader", parent=styles["Heading2"],
        fontSize=16, textColor=colors.HexColor("#111827"),
        spaceBefore=10 * mm, spaceAfter=4 * mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "SubSection", parent=styles["Heading3"],
        fontSize=12, textColor=colors.HexColor("#374151"),
        spaceBefore=6 * mm, spaceAfter=3 * mm,
        fontName="Helvetica-Bold"
    ))
    styles.add(ParagraphStyle(
        "BodyText2", parent=styles["Normal"],
        fontSize=10, textColor=colors.HexColor("#4b5563"),
        spaceAfter=2 * mm, leading=14
    ))
    styles.add(ParagraphStyle(
        "SmallGray", parent=styles["Normal"],
        fontSize=8, textColor=TEXT_GRAY
    ))

    elements = []

    # ===== COVER / HEADER =====
    elements.append(Paragraph("🛡️ SecureShip", styles["ReportTitle"]))
    elements.append(Paragraph("DevSecOps Security Audit Report", styles["ReportSubtitle"]))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e5e7eb")))
    elements.append(Spacer(1, 6 * mm))

    # Meta info table
    repo_name = scan_data.get("repo_name", "N/A")
    scan_time = scan_data.get("scan_timestamp", time.strftime("%Y-%m-%dT%H:%M:%SZ"))
    duration = scan_data.get("scan_duration_seconds", "N/A")
    scan_id = scan_data.get("scan_id", "N/A")[:8]

    meta_data = [
        ["Repository", repo_name],
        ["Scan Date", scan_time],
        ["Duration", f"{duration}s"],
        ["Scan ID", scan_id],
    ]
    meta_table = Table(meta_data, colWidths=[35 * mm, 130 * mm])
    meta_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TEXTCOLOR", (0, 0), (0, -1), TEXT_GRAY),
        ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#111827")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 8 * mm))

    # ===== EXECUTIVE SUMMARY =====
    elements.append(Paragraph("Executive Summary", styles["SectionHeader"]))

    risk_score = scan_data.get("risk_score", 0)
    risk_level = scan_data.get("risk_level", "UNKNOWN")
    summary = scan_data.get("summary", {})
    total = summary.get("total_findings", 0)
    critical = summary.get("critical", 0)
    high = summary.get("high", 0)
    medium = summary.get("medium", 0)
    low = summary.get("low", 0)

    exec_text = f"SecureShip identified <b>{total} security findings</b> with an overall risk score of <b>{risk_score}/100 ({risk_level})</b>. "
    if critical > 0:
        exec_text += f"<font color='#ef4444'><b>{critical} critical</b></font> issues require immediate remediation. "
    exec_text += f"The scan covered secrets detection, static code analysis, CI/CD configuration, dependency vulnerabilities, and git history analysis."
    elements.append(Paragraph(exec_text, styles["BodyText2"]))
    elements.append(Spacer(1, 4 * mm))

    # Summary table
    summary_data = [
        ["Severity", "Count"],
        ["Critical", str(critical)],
        ["High", str(high)],
        ["Medium", str(medium)],
        ["Low", str(low)],
        ["Total", str(total)],
    ]
    summary_table = Table(summary_data, colWidths=[50 * mm, 30 * mm])
    summary_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3f4f6")),
        ("TEXTCOLOR", (0, 1), (0, 1), CRITICAL_COLOR),
        ("TEXTCOLOR", (0, 2), (0, 2), HIGH_COLOR),
        ("TEXTCOLOR", (0, 3), (0, 3), MEDIUM_COLOR),
        ("TEXTCOLOR", (0, 4), (0, 4), LOW_COLOR),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 6 * mm))

    # ===== OWASP TOP 10 =====
    owasp = scan_data.get("owasp_top_10", {})
    if owasp:
        elements.append(Paragraph("OWASP Top 10 Coverage", styles["SectionHeader"]))
        owasp_data = [["ID", "Category", "Status", "Findings"]]
        for oid, info in owasp.items():
            status = "⚠ FAIL" if info["status"] == "fail" else "✅ PASS"
            owasp_data.append([oid, info["name"], status, str(info["count"])])

        owasp_table = Table(owasp_data, colWidths=[16 * mm, 80 * mm, 25 * mm, 25 * mm])
        owasp_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f3f4f6")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(owasp_table)

    # ===== FINDINGS =====
    elements.append(PageBreak())
    elements.append(Paragraph("Detailed Findings", styles["SectionHeader"]))

    findings = scan_data.get("findings", [])
    severity_order = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
    sorted_findings = sorted(findings, key=lambda f: severity_order.get(f.get("severity", "LOW"), 9))

    for i, finding in enumerate(sorted_findings[:40]):  # Cap at 40 for PDF size
        severity = finding.get("severity", "MEDIUM")
        color_hex = {"CRITICAL": "#ef4444", "HIGH": "#f97316", "MEDIUM": "#eab308", "LOW": "#22c55e"}.get(severity, "#6b7280")

        title_text = f"<font color='{color_hex}'>[{severity}]</font> {finding.get('title', 'Finding')}"
        elements.append(Paragraph(title_text, styles["SubSection"]))

        file_path = finding.get("file_path", "")
        line_num = finding.get("line_number", 0)
        location = f"{file_path}:{line_num}" if line_num else file_path
        elements.append(Paragraph(f"<font color='#6b7280'>📄 {location}</font>", styles["SmallGray"]))

        desc = finding.get("description", "")
        elements.append(Paragraph(desc, styles["BodyText2"]))

        remediation = finding.get("remediation", "")
        if remediation:
            elements.append(Paragraph(f"<b>Remediation:</b> {remediation}", styles["BodyText2"]))

        elements.append(Spacer(1, 3 * mm))

    # Footer
    elements.append(Spacer(1, 10 * mm))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#e5e7eb")))
    elements.append(Paragraph(f"Generated by SecureShip • {scan_time}", styles["SmallGray"]))

    doc.build(elements)
    return buffer.getvalue()

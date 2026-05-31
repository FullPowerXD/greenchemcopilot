from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether,
)
from reportlab.lib import colors
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
from app.config import REPORT_DIR

GREEN_PRIMARY = "#16a34a"
GREEN_LIGHT = "#dcfce7"
GREEN_DARK = "#14532d"
AMBER = "#d97706"
RED = "#dc2626"
BLUE = "#2563eb"
GRAY_BORDER = "#e5e7eb"


class ReportGenerator:
    @staticmethod
    def generate_report(
        analysis_title: str,
        chemicals: List[Dict],
        recommendations: List[Dict],
        overall_score: float,
        human_decision: str | None,
        timestamp: str,
        decision_trace: Optional[List[Dict]] = None,
        advanced_metrics: Optional[Dict] = None,
        human_notes: Optional[str] = None,
    ) -> str:
        filename = f"report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = REPORT_DIR / filename

        doc = SimpleDocTemplate(
            str(filepath), pagesize=A4,
            leftMargin=60, rightMargin=60,
            topMargin=50, bottomMargin=50,
        )

        styles = getSampleStyleSheet()

        s_title = ParagraphStyle("RTitle", fontSize=24, textColor=colors.HexColor(GREEN_DARK),
                                 spaceAfter=4, spaceBefore=0, alignment=TA_LEFT)
        s_subtitle = ParagraphStyle("RSub", fontSize=9, textColor=colors.gray, spaceAfter=18)
        s_h1 = ParagraphStyle("RH1", fontSize=14, textColor=colors.HexColor(GREEN_DARK),
                              spaceBefore=16, spaceAfter=8)
        s_h2 = ParagraphStyle("RH2", fontSize=11, textColor=colors.HexColor("#374151"),
                              spaceBefore=12, spaceAfter=6)
        s_body = ParagraphStyle("RBody", fontSize=9.5, leading=14, textColor=colors.HexColor("#4b5563"),
                                spaceAfter=4)
        s_small = ParagraphStyle("RSmall", fontSize=8, leading=11, textColor=colors.HexColor("#6b7280"),
                                 spaceAfter=2)
        s_label = ParagraphStyle("RLabel", fontSize=8, textColor=colors.HexColor("#6b7280"),
                                 spaceAfter=1, spaceBefore=4)

        def h1(text):
            return Paragraph(f"<b>{text}</b>", s_h1)

        def h2(text):
            return Paragraph(f"<b>{text}</b>", s_h2)

        def body(text):
            return Paragraph(text, s_body)

        def small(text):
            return Paragraph(text, s_small)

        elements = []

        # === HEADER ===
        elements.append(Paragraph("<b>Analysis Report</b>", s_title))
        elements.append(Paragraph(
            f"Title: {analysis_title} | Date: {timestamp} | Status: {human_decision or 'Pending Review'}",
            s_subtitle
        ))
        elements.append(Spacer(1, 6))

        # === OVERALL SCORE ===
        elements.append(Paragraph(
            f'<font size="30" color="{GREEN_PRIMARY}"><b>{overall_score:.1f}</b></font>'
            f'<font size="12" color="{GREEN_PRIMARY}"> / 100</font>',
            ParagraphStyle("ScoreBig", alignment=TA_CENTER, spaceAfter=2, spaceBefore=4)
        ))
        elements.append(Spacer(1, 10))

        # === 1. DETECTED CHEMICALS ===
        elements.append(h1("1. Detected Chemicals"))

        chem_header = ["Compound", "Formula", "Risk", "Green Score", "Toxicity", "LogP"]
        chem_data = [chem_header]
        for c in chemicals:
            risk = c.get("risk_level", "").upper()
            risk_color = RED if risk == "HIGH" else (AMBER if risk == "MEDIUM" else GREEN_PRIMARY)
            chem_data.append([
                c.get("name", ""),
                c.get("formula", "—"),
                Paragraph(f'<font color="{risk_color}"><b>{risk}</b></font>', s_small),
                f'{c.get("green_score", 0):.1f}',
                f'{c.get("toxicity_score", 0):.1f}',
                f'{c.get("log_p", "—")}' if c.get("log_p") is not None else "—",
            ])

        chem_table = Table(chem_data, colWidths=[100, 60, 50, 70, 60, 50])
        chem_style = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(GREEN_DARK)),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor(GRAY_BORDER)),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ]
        for i in range(1, len(chem_data)):
            bg = colors.HexColor("#f0fdf4") if i % 2 == 0 else colors.white
            chem_style.append(("BACKGROUND", (0, i), (-1, i), bg))

        chem_table.setStyle(TableStyle(chem_style))
        elements.append(chem_table)
        elements.append(Spacer(1, 12))

        # === 2. ADVANCED METRICS ===
        if advanced_metrics:
            elements.append(h1("2. Advanced Green Metrics"))
            am = advanced_metrics
            metrics_rows = [["Metric", "Value", "Rating"]]
            metric_pairs = [
                ("E-Factor", str(am.get("e_factor", "—")), "lower is better"),
                ("Atom Economy", f'{am.get("atom_economy", "—")}%', "higher is better"),
                ("Waste Score", f'{am.get("waste_score", "—")}/100', "higher is better"),
                ("Energy Score", f'{am.get("energy_score", "—")}/100', "higher is better"),
                ("Yield Score", f'{am.get("yield_score", "—")}%', "higher is better"),
            ]
            for name, val, rating in metric_pairs:
                metrics_rows.append([name, val, rating])

            mt = Table(metrics_rows, colWidths=[130, 100, 130])
            m_style = [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(GREEN_DARK)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor(GRAY_BORDER)),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
            for i in range(1, len(metrics_rows)):
                bg = colors.HexColor("#f0fdf4") if i % 2 == 0 else colors.white
                m_style.append(("BACKGROUND", (0, i), (-1, i), bg))
            mt.setStyle(TableStyle(m_style))
            elements.append(mt)
            elements.append(Spacer(1, 12))

        # === 3. AI RECOMMENDATIONS ===
        elements.append(h1("3. AI Recommendations"))

        by_chemical: Dict[str, List[Dict]] = {}
        for rec in recommendations:
            chem_name = rec.get("chemical_name", "General")
            by_chemical.setdefault(chem_name, []).append(rec)

        rec_num = 1
        for chem_name, recs in by_chemical.items():
            pill_color = GREEN_PRIMARY
            pill_bg = GREEN_LIGHT
            elements.append(h2(f"\u2606  {chem_name}"))
            for rec in recs:
                title = rec.get("title") or rec.get("alternative", "Recommendation")
                rec_type = rec.get("recommendation_type", "Recommendation")
                exp = rec.get("scientific_explanation") or rec.get("explanation", "")
                source = rec.get("scientific_source") or rec.get("source", "")
                conf = rec.get("confidence_score") or rec.get("confidence", "MEDIUM")
                conf_str = f"{conf*100:.0f}%" if isinstance(conf, float) else str(conf)
                uncertainty = rec.get("uncertainty_level", "")

                lines = []
                lines.append(
                    f'<font size="10" color="#374151"><b>{rec_num}. [{rec_type.upper()}]</b></font>'
                    f'<font size="10" color="#111827"> {title}</font>'
                )
                lines.append(
                    f'<font size="9" color="#059669">\u2713</font>'
                    f'<font size="9" color="#4b5563"> {exp[:300]}{"..." if len(exp) > 300 else ""}</font>'
                )
                details = []
                if source:
                    details.append(f'<font color="#6b7280">Source:</font> <font color="#374151">{source}</font>')
                details.append(f'<font color="#6b7280">Confidence:</font> <font color="#374151">{conf_str}</font>')
                if uncertainty:
                    details.append(f'<font color="#6b7280">Uncertainty:</font> <font color="#374151">{uncertainty}</font>')
                lines.append('<font size="8"> | </font>'.join(details))

                rec_block = [
                    [Paragraph(l, ParagraphStyle(f"rec_{rec_num}_{i}", fontSize=9.5, leading=15,
                                                  spaceAfter=3, spaceBefore=2))]
                    for i, l in enumerate(lines)
                ]
                rt = Table(rec_block, colWidths=[440])
                rt.setStyle(TableStyle([
                    ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor(GRAY_BORDER)),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#ffffff")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]))
                elements.append(rt)
                elements.append(Spacer(1, 4))
                rec_num += 1

        # === 4. DECISION TRACE ===
        if decision_trace:
            elements.append(PageBreak())
            elements.append(h1("4. Decision Trace"))
            for entry in decision_trace:
                step_name = entry.get("step_name", "Unknown")
                step_order = entry.get("step_order", "?")
                created = entry.get("created_at", "")
                elements.append(Paragraph(
                    f'<font size="10" color="{GREEN_PRIMARY}"><b>Step {step_order}:</b></font>'
                    f'<font size="10" color="#374151"> {step_name}</font>',
                    s_body
                ))
                if created:
                    elements.append(small(created))
                elements.append(Spacer(1, 4))

        # === 5. HUMAN VALIDATION ===
        if human_decision:
            elements.append(Spacer(1, 8))
            elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor(GRAY_BORDER),
                                        spaceAfter=8))
            elements.append(h1("5. Human Validation"))
            decision_color = GREEN_PRIMARY if human_decision == "approved" else RED
            elements.append(Paragraph(
                f'Decision: <font color="{decision_color}"><b>{human_decision.upper()}</b></font>',
                ParagraphStyle("dec", fontSize=12, textColor=colors.HexColor("#374151"), spaceAfter=6)
            ))
            if human_notes:
                elements.append(Paragraph(
                    f'<font color="#6b7280">Reviewer Notes:</font> '
                    f'<font color="#374151">{human_notes}</font>',
                    s_body
                ))

        # === FOOTER ===
        elements.append(Spacer(1, 30))
        elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor(GRAY_BORDER),
                                    spaceAfter=8))
        elements.append(Paragraph(
            "<i>This report was generated by GreenChem Copilot — AI-Powered Green Chemistry Assistant. "
            "Recommendations should be reviewed by a qualified chemist before implementation.</i>",
            ParagraphStyle("footer", fontSize=7.5, textColor=colors.HexColor("#9ca3af"),
                           alignment=TA_CENTER, spaceBefore=4)
        ))

        doc.build(elements)
        return str(filepath)

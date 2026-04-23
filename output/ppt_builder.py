# =============================================================================
# ppt_builder.py
# Builds a structured PowerPoint file using python-pptx.
# No styling is applied — content scaffolding only.
# Each page maps to one or more slides.
# =============================================================================
 
from pptx import Presentation
from pptx.util import Inches, Pt
from utils.logger import logger
import os
 
os.makedirs("output_files", exist_ok=True)
 
 
class PPTBuilder:
    """
    Converts report page content into a PowerPoint file.
 
    One PPT per run — saved to output_files/etrm_report.pptx
    """
 
    def __init__(self, pages: dict, client_name: str):
        self.pages = pages
        self.client_name = client_name
        self.prs = Presentation()
        # Use blank layout (index 6) for all slides
        self.blank_layout = self.prs.slide_layouts[6]
 
    def build(self) -> str:
        """
        Builds all slides. Returns path to saved .pptx file.
        """
        logger.info("PPTBuilder: Building PowerPoint presentation...")
 
        self._add_title_slide()
        self._add_page1_slides()
        self._add_page2_slides()
        self._add_page3_slides()
        self._add_page4_slides()
 
        output_path = f"output_files/{self.client_name.replace(' ', '_')}_ETRM_Report.pptx"
        self.prs.save(output_path)
        logger.info(f"PPTBuilder: Saved presentation to {output_path}")
        return output_path
 
    # ------------------------------------------------------------------
    # INTERNAL HELPERS
    # ------------------------------------------------------------------
    def _add_slide(self, title: str, body_lines: list) -> None:
        """Add a blank slide with a title text box and a body text box."""
        slide = self.prs.slides.add_slide(self.blank_layout)
 
        # Title box
        txBox = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3), Inches(9), Inches(0.8)
        )
        tf = txBox.text_frame
        tf.text = title
        tf.paragraphs[0].runs[0].font.size = Pt(24)
        tf.paragraphs[0].runs[0].font.bold = True
 
        # Body box
        body_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(1.2), Inches(9), Inches(5.5)
        )
        tf2 = body_box.text_frame
        tf2.word_wrap = True
        for i, line in enumerate(body_lines):
            if i == 0:
                tf2.text = line
            else:
                p = tf2.add_paragraph()
                p.text = line
                p.font.size = Pt(11)
 
    def _add_title_slide(self):
        p1 = self.pages.get("page1", {})
        self._add_slide(
            title=f"ETRM Selection Report — {self.client_name}",
            body_lines=[
                p1.get("subtitle", ""),
                "",
                "Contents:",
                "  Page 1 — Requirements Summary",
                "  Page 2 — Solution Analysis & Shortlist",
                "  Page 3 — Competitor Benchmarking",
                "  Page 4 — Executive Summary",
            ]
        )
 
    def _add_page1_slides(self):
        p1 = self.pages.get("page1", {})
        # Slide 1: Overview
        self._add_slide(
            title="Requirements Overview",
            body_lines=[p1.get("overview", "")] +
            ["", "Priority Distribution:"] +
            [f"  {k}: {v}" for k, v in p1.get("priority_dist", {}).items()]
        )
        # Slide 2: Functional Area Breakdown
        cat_lines = ["Functional Area Breakdown:", ""]
        for row in p1.get("category_table", []):
            cat_lines.append(
                f"  {row['functional_area']}: {row['total']} requirements "
                f"({row['critical']} Critical, {row['high']} High)"
            )
        self._add_slide(title="Requirements by Functional Area", body_lines=cat_lines)
 
    def _add_page2_slides(self):
        p2 = self.pages.get("page2", {})
        for s in p2.get("shortlist", []):
            lines = [
                f"Rank #{s['rank']} — {s['tier']}",
                f"System: {s['system']} | Vendor: {s['vendor']}",
                f"Composite Score: {s['total_score']:.1f}/100",
                "",
                "Dimension Scores:",
            ] + s.get("score_lines", []) + [
                "",
                f"Strengths: {s['strengths']}",
                f"Considerations: {s['limitations']}",
            ]
            self._add_slide(
                title=f"Shortlist — {s['system']}",
                body_lines=lines
            )
 
        # Disqualified systems slide
        if p2.get("disqualified"):
            disq_lines = ["Systems Disqualified by Eligibility Rules:", ""]
            for d in p2["disqualified"]:
                disq_lines.append(f"  ✗ {d['system']}: {d['reason']}")
            self._add_slide(title="Disqualified Systems", body_lines=disq_lines)
 
    def _add_page3_slides(self):
        p3 = self.pages.get("page3", {})
        # Competitor overview slide
        comp_lines = ["Top Competitors & ETRM Systems in Use:", ""]
        for c in p3.get("competitors", []):
            comp_lines += [
                f"  {c['competitor_name']} ({c['industry']})",
                f"    ETRM: {c['etrm_system']} | Duration: {c['impl_duration_months']}mo | Cost: {c['cost_range_usd']}",
                f"    Strengths: {c['strengths']}",
                f"    Pain Points: {c['pain_points']}",
                "",
            ]
        self._add_slide(title="Competitor ETRM Landscape", body_lines=comp_lines)
 
        # Why shortlist wins slide
        wins_lines = ["Why Our Shortlist Outperforms Competitor Systems:", ""]
        for w in p3.get("why_shortlist_wins", []):
            wins_lines.append(f"  {w['system_name']} (Rank #{w['rank']}):")
            for adv in w["advantages"]:
                wins_lines.append(f"    • {adv}")
            wins_lines.append("")
        self._add_slide(title="Why Shortlist Wins", body_lines=wins_lines)
 
    def _add_page4_slides(self):
        p4 = self.pages.get("page4", {})
        # Overview + rationale
        self._add_slide(
            title="Executive Summary — Overview",
            body_lines=[
                p4.get("overview", ""),
                "",
                "Recommendation Rationale:",
                p4.get("rationale", ""),
            ]
        )
        # Shortlist narrative
        self._add_slide(
            title="Executive Summary — Shortlisted Systems",
            body_lines=p4.get("shortlist_narrative", "").split("\n")
        )
        # Risks slide
        risk_lines = ["Key Risks & Considerations:", ""]
        for i, r in enumerate(p4.get("risks", []), 1):
            risk_lines.append(f"  {i}. {r}")
        self._add_slide(title="Risks & Considerations", body_lines=risk_lines)
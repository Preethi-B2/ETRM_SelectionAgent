# =============================================================================
# report_generator.py
# Generates structured text content for all 4 report pages.
# Output is a dict of page content — consumed by ppt_builder.py
# Tone: Non-technical, executive, consulting-grade.
# =============================================================================
 
from datetime import datetime
from utils.logger import logger
 
 
class ReportGenerator:
    """
    Assembles all 4 pages of the ETRM Selection Report.
 
    Pages:
        Page 1 — Requirements Summary (from RTM)
        Page 2 — Solution Analysis (eligibility + scoring + shortlist)
        Page 3 — Competitor Benchmarking
        Page 4 — Executive Summary
    """
 
    def __init__(
        self,
        client_profile: dict,
        rtm_summary: dict,
        shortlist: list,
        disqualified: list,
        benchmark_report: dict,
    ):
        self.client = client_profile
        self.rtm = rtm_summary
        self.shortlist = shortlist
        self.disqualified = disqualified
        self.benchmark = benchmark_report
        self.pages = {}
 
    def generate_all(self) -> dict:
        """Generate all 4 pages. Returns dict of page content."""
        logger.info("ReportGenerator: Generating all pages...")
        self.pages["page1"] = self._page1_requirements()
        self.pages["page2"] = self._page2_solution_analysis()
        self.pages["page3"] = self._page3_benchmarking()
        self.pages["page4"] = self._page4_executive_summary()
        logger.info("ReportGenerator: All pages generated.")
        return self.pages
 
    # -------------------------------------------------------------------------
    # PAGE 1 — Requirements Gathering
    # -------------------------------------------------------------------------
    def _page1_requirements(self) -> dict:
        client = self.client
        rtm = self.rtm
        date_str = datetime.today().strftime("%B %d, %Y")
 
        title = f"ETRM Requirements Summary — {client['company_name']}"
        subtitle = f"Prepared: {date_str}"
 
        # Build category table rows
        category_rows = []
        for area, reqs in rtm["categories"].items():
            critical = sum(1 for r in reqs if r["priority"] == "Critical")
            high = sum(1 for r in reqs if r["priority"] == "High")
            category_rows.append({
                "functional_area": area,
                "total":           len(reqs),
                "critical":        critical,
                "high":            high,
            })
 
        overview_text = (
            f"{client['company_name']} is a {client['industry_segment']} energy company "
            f"operating across {', '.join(client['regions'])}. "
            f"The organization requires a replacement ETRM system to support "
            f"{len(client['required_products'])} commodity types and "
            f"{len(client['required_instruments'])} instrument classes, "
            f"with deployment on a {client['deployment_model']} model. "
            f"A total of {rtm['total_requirements']} functional requirements were "
            f"identified across {len(rtm['categories'])} functional areas, "
            f"of which {rtm['priority_distribution'].get('Critical', 0)} are Critical."
        )
 
        return {
            "title":          title,
            "subtitle":       subtitle,
            "overview":       overview_text,
            "category_table": category_rows,
            "priority_dist":  rtm["priority_distribution"],
            "critical_reqs":  rtm["critical_requirements"],
        }
 
    # -------------------------------------------------------------------------
    # PAGE 2 — Solution Analysis
    # -------------------------------------------------------------------------
    def _page2_solution_analysis(self) -> dict:
        shortlist_rows = []
        for s in self.shortlist:
            dim_lines = []
            for dim, expl in s["explanations"].items():
                raw = s["scores"][dim]
                dim_lines.append(
                    f"  • {dim.replace('_', ' ').title()}: {raw:.0f}/100 — {expl}"
                )
            shortlist_rows.append({
                "rank":        s["rank"],
                "tier":        s["tier"],
                "system":      s["system_name"],
                "vendor":      s["vendor"],
                "total_score": s["final_score"],
                "score_lines": dim_lines,
                "strengths":   s["strengths"],
                "limitations": s["limitations"],
            })
 
        disq_rows = [
            {"system": d["system_name"], "reason": d["reason"]}
            for d in self.disqualified
        ]
 
        return {
            "title":       "ETRM Solution Analysis & Shortlist",
            "shortlist":   shortlist_rows,
            "disqualified": disq_rows,
        }
 
    # -------------------------------------------------------------------------
    # PAGE 3 — Competitor Benchmarking
    # -------------------------------------------------------------------------
    def _page3_benchmarking(self) -> dict:
        competitors = self.benchmark.get("competitors", [])
        why_wins = self.benchmark.get("why_shortlist_wins", [])
 
        return {
            "title":       "Competitor Benchmarking",
            "competitors": competitors,
            "why_shortlist_wins": why_wins,
        }
 
    # -------------------------------------------------------------------------
    # PAGE 4 — Executive Summary
    # -------------------------------------------------------------------------
    def _page4_executive_summary(self) -> dict:
        client = self.client
        top = self.shortlist[0] if self.shortlist else {}
        second = self.shortlist[1] if len(self.shortlist) > 1 else {}
        third = self.shortlist[2] if len(self.shortlist) > 2 else {}
 
        overview = (
            f"{client['company_name']} initiated a structured ETRM selection process "
            f"to identify a replacement for {client['current_etrm']}. "
            f"The evaluation was conducted across {len(self.shortlist)} shortlisted "
            f"systems using a weighted scoring model aligned to the organization's "
            f"functional requirements, integration landscape, and deployment constraints."
        )
 
        shortlist_narrative = ""
        for s in self.shortlist:
            shortlist_narrative += (
                f"\n{s['rank']}. {s['system_name']} ({s['vendor']}) — "
                f"Score: {s['final_score']:.1f}/100 [{s['tier']}]\n"
                f"   Strengths: {s['strengths']}\n"
                f"   Considerations: {s['limitations']}\n"
            )
 
        rationale = (
            f"The primary recommendation, {top.get('system_name', 'N/A')}, "
            f"achieved the highest composite score based on broad commodity coverage, "
            f"instrument depth, and strong SAP S/4HANA integration — "
            f"the three highest-weighted criteria for {client['company_name']}. "
            f"All shortlisted systems support {client['deployment_model']} deployment "
            f"and scale to {client['user_count_max']} users."
        )
 
        risks = [
            "Implementation timelines for Tier-1 ETRM systems typically range 18–30 months; "
            "executive sponsorship and data migration planning are critical path items.",
            "SAP S/4HANA integration depth should be validated via vendor proof-of-concept "
            "prior to contract execution.",
            "Renewables and LNG modules may require separate licensing in some systems — "
            "confirm scope during RFP response evaluation.",
            "Total Cost of Ownership (TCO) should include licensing, implementation, "
            "data migration, training, and ongoing support — not license fees alone.",
        ]
 
        return {
            "title":               "Executive Summary",
            "client":              client["company_name"],
            "overview":            overview,
            "shortlist_narrative": shortlist_narrative.strip(),
            "rationale":           rationale,
            "risks":               risks,
        }
 
    def get_pages(self) -> dict:
        """Returns the generated pages dict."""
        return self.pages
# =============================================================================
# benchmarking_engine.py
# PAGE 3 — Competitor Benchmarking
#
# Loads competitor data from file.
# Generates "Why Shortlist Wins" rationale by comparing shortlisted
# systems against each competitor's ETRM on objective criteria.
# ⚠️ No data is invented — all competitor data comes from Excel.
# =============================================================================
 
import pandas as pd
from utils.logger import logger
 
 
class BenchmarkingEngine:
    """
    Compares shortlisted ETRM systems against competitor benchmarks.
 
    Inputs:
        competitor_df:  DataFrame loaded from competitor_benchmarking.xlsx
        shortlist:      List of shortlisted system dicts (from ShortlistingEngine)
        client_profile: Client requirements dict
 
    Output:
        benchmark_report: Structured dict for Page 3 narrative
    """
 
    def __init__(
        self,
        competitor_df: pd.DataFrame,
        shortlist: list,
        client_profile: dict
    ):
        self.comp_df = competitor_df
        self.shortlist = shortlist
        self.client = client_profile
        self.benchmark_report = {}
 
    def run(self) -> "BenchmarkingEngine":
        """
        Builds the benchmark report. Returns self for method chaining.
        """
        logger.info("BenchmarkingEngine: Building competitor benchmarking report...")
 
        competitors = self._parse_competitors()
        why_wins = self._generate_why_wins(competitors)
 
        self.benchmark_report = {
            "competitors":    competitors,
            "why_shortlist_wins": why_wins,
        }
 
        logger.info(
            f"BenchmarkingEngine: Benchmarked {len(competitors)} competitors."
        )
        return self
 
    def _parse_competitors(self) -> list:
        """
        Parses competitor rows into structured dicts.
        Data is read directly from file — no fabrication.
        """
        competitors = []
        for _, row in self.comp_df.iterrows():
            competitors.append({
                "competitor_name":     str(row.get("competitor_name", "")),
                "industry":           str(row.get("industry", "")),
                "etrm_system":        str(row.get("etrm_system", "")),
                "impl_duration_months": int(row.get("impl_duration_months", 0)),
                "cost_range_usd":     str(row.get("cost_range_usd", "")),
                "strengths":          str(row.get("strengths", "")),
                "pain_points":        str(row.get("pain_points", "")),
            })
        return competitors
 
    def _generate_why_wins(self, competitors: list) -> list:
        """
        For each shortlisted system, generates a deterministic rationale
        explaining why it is better suited for this client vs. what
        competitors are using.
 
        Logic:
          - Compare shortlisted system's scores vs competitor pain points
          - Map pain points to scoring dimensions
          - If shortlisted system scores high in that dimension → claim advantage
        """
        PAIN_POINT_KEYWORDS = {
            "integration": "erp_integration_strength",
            "sap":         "erp_integration_strength",
            "scale":       "size_and_scalability",
            "users":       "size_and_scalability",
            "renewables":  "tradable_products_coverage",
            "commodity":   "tradable_products_coverage",
            "deployment":  "deployment_fit",
            "cloud":       "deployment_fit",
            "region":      "regional_coverage",
            "global":      "regional_coverage",
        }
 
        why_wins = []
        for system in self.shortlist:
            advantages = []
            system_scores = system.get("scores", {})
 
            for comp in competitors:
                pain_pts = comp["pain_points"].lower()
                etrm_used = comp["etrm_system"]
 
                for keyword, dimension in PAIN_POINT_KEYWORDS.items():
                    if keyword in pain_pts:
                        dim_score = system_scores.get(dimension, 0)
                        if dim_score >= 80:
                            adv = (
                                f"Unlike {etrm_used} (used by {comp['competitor_name']}), "
                                f"{system['system_name']} scores {dim_score:.0f}/100 "
                                f"on {dimension.replace('_', ' ')} — "
                                f"directly addressing the '{keyword}' pain point."
                            )
                            advantages.append(adv)
 
            # De-duplicate advantages
            unique_advantages = list(dict.fromkeys(advantages))
 
            why_wins.append({
                "system_name": system["system_name"],
                "rank":        system["rank"],
                "advantages":  unique_advantages,
            })
 
        return why_wins
 
    def get_report(self) -> dict:
        """Returns the full benchmarking report dict."""
        return self.benchmark_report
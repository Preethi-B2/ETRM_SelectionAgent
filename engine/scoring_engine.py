# =============================================================================
# scoring_engine.py
# PAGE 2 — Weighted Scoring Engine
#
# Scores each eligible ETRM system across 6 dimensions.
# All scores are 0–100. Each dimension score is explained in plain English.
# RTM-derived dimension boosts are applied where applicable.
# =============================================================================
 
import pandas as pd
from utils.logger import logger, log_score
from config import SCORING_WEIGHTS, ERP_INTEGRATION_SCORES
 
 
class ScoringEngine:
    """
    Computes weighted scores for each eligible ETRM system.
 
    Scoring Dimensions:
        1. Tradable Products Coverage  — 30%
        2. Instruments Coverage        — 20%
        3. ERP Integration Strength    — 20%
        4. Size & Scalability          — 15%
        5. Deployment Fit              — 10%
        6. Regional Coverage           —  5%
 
    All raw scores: 0–100
    Final score = sum of (raw_score × weight × rtm_boost) per dimension
    """
 
    def __init__(
        self,
        eligible_df: pd.DataFrame,
        client_profile: dict,
        dimension_boosts: dict = None
    ):
        self.df = eligible_df.copy()
        self.client = client_profile
        # RTM-derived boosts per dimension (default 1.0 if not provided)
        self.boosts = dimension_boosts or {}
        self.scored_systems = []  # List of scored result dicts
 
    def run(self) -> "ScoringEngine":
        """
        Scores every eligible system across all 6 dimensions.
        Returns self for method chaining.
        """
        logger.info("ScoringEngine: Starting weighted scoring...")
 
        for _, row in self.df.iterrows():
            system = row["system_name"]
            scores = {}
            explanations = {}
 
            # ------------------------------------------------------------
            # DIMENSION 1: Tradable Products Coverage (30%)
            # Logic: count how many of client's required products the
            #        system supports, compute % coverage, scale to 0–100
            # ------------------------------------------------------------
            dim = "tradable_products_coverage"
            system_products = [
                p.strip()
                for p in str(row.get("supported_products", "")).split(",")
            ]
            client_products = self.client["required_products"]
            matched = [p for p in client_products if p in system_products]
            raw = (len(matched) / len(client_products)) * 100
            explanation = (
                f"{row['system_name']} covers {len(matched)}/{len(client_products)} "
                f"required products ({raw:.0f}%): {matched}"
            )
            scores[dim] = raw
            explanations[dim] = explanation
            log_score(system, dim, raw, SCORING_WEIGHTS[dim],
                      raw * SCORING_WEIGHTS[dim], explanation)
 
            # ------------------------------------------------------------
            # DIMENSION 2: Instruments Coverage (20%)
            # Logic: % of required instruments supported
            # ------------------------------------------------------------
            dim = "instruments_coverage"
            system_instr = [
                i.strip()
                for i in str(row.get("supported_instruments", "")).split(",")
            ]
            client_instr = self.client["required_instruments"]
            matched_instr = [i for i in client_instr if i in system_instr]
            raw = (len(matched_instr) / len(client_instr)) * 100
            explanation = (
                f"{row['system_name']} supports {len(matched_instr)}/{len(client_instr)} "
                f"required instruments ({raw:.0f}%): {matched_instr}"
            )
            scores[dim] = raw
            explanations[dim] = explanation
            log_score(system, dim, raw, SCORING_WEIGHTS[dim],
                      raw * SCORING_WEIGHTS[dim], explanation)
 
            # ------------------------------------------------------------
            # DIMENSION 3: ERP Integration Strength (20%)
            # Logic: direct lookup from ERP_INTEGRATION_SCORES map
            # ------------------------------------------------------------
            dim = "erp_integration_strength"
            sap_level = str(row.get("sap_integration", "None")).strip()
            raw = ERP_INTEGRATION_SCORES.get(sap_level, 0)
            explanation = (
                f"{row['system_name']} SAP S/4HANA integration is '{sap_level}' "
                f"→ score {raw}/100"
            )
            scores[dim] = raw
            explanations[dim] = explanation
            log_score(system, dim, raw, SCORING_WEIGHTS[dim],
                      raw * SCORING_WEIGHTS[dim], explanation)
 
            # ------------------------------------------------------------
            # DIMENSION 4: Size & Scalability (15%)
            # Logic: scale max_users to 0–100 relative to 500-user ceiling
            # Score = min(max_users / 500, 1.0) * 100
            # 500 users = 100 score (ceiling), linear below
            # ------------------------------------------------------------
            dim = "size_and_scalability"
            max_users = int(row.get("max_users", 0))
            USER_CEILING = 500
            raw = min(max_users / USER_CEILING, 1.0) * 100
            explanation = (
                f"{row['system_name']} supports up to {max_users} users "
                f"(ceiling={USER_CEILING}) → scalability score {raw:.0f}/100"
            )
            scores[dim] = raw
            explanations[dim] = explanation
            log_score(system, dim, raw, SCORING_WEIGHTS[dim],
                      raw * SCORING_WEIGHTS[dim], explanation)
 
            # ------------------------------------------------------------
            # DIMENSION 5: Deployment Fit (10%)
            # Logic: +50 for Hybrid, +30 for Cloud, +20 for On-Premise
            # Scores are additive up to 100 (max one match needed)
            # Since client needs Hybrid, exact match = 100
            # ------------------------------------------------------------
            dim = "deployment_fit"
            deployment_modes = [
                d.strip()
                for d in str(row.get("deployment_models", "")).split(",")
            ]
            client_deploy = self.client["deployment_model"]
            if client_deploy in deployment_modes:
                raw = 100.0
                explanation = (
                    f"{row['system_name']} exactly matches client's "
                    f"'{client_deploy}' deployment requirement"
                )
            else:
                # Partial credit: supports at least one compatible mode
                overlap = [m for m in deployment_modes if m in ["Cloud", "On-Premise"]]
                raw = 40.0 if overlap else 0.0
                explanation = (
                    f"{row['system_name']} does NOT support '{client_deploy}' "
                    f"— partial overlap: {overlap}"
                )
            scores[dim] = raw
            explanations[dim] = explanation
            log_score(system, dim, raw, SCORING_WEIGHTS[dim],
                      raw * SCORING_WEIGHTS[dim], explanation)
 
            # ------------------------------------------------------------
            # DIMENSION 6: Regional Coverage (5%)
            # Logic: % of client's required regions the system supports
            # ------------------------------------------------------------
            dim = "regional_coverage"
            system_regions = [
                r.strip()
                for r in str(row.get("regions", "")).split(",")
            ]
            client_regions = self.client["regions"]
            matched_regions = [r for r in client_regions if r in system_regions]
            raw = (len(matched_regions) / len(client_regions)) * 100
            explanation = (
                f"{row['system_name']} covers {len(matched_regions)}/{len(client_regions)} "
                f"client regions ({raw:.0f}%): {matched_regions}"
            )
            scores[dim] = raw
            explanations[dim] = explanation
            log_score(system, dim, raw, SCORING_WEIGHTS[dim],
                      raw * SCORING_WEIGHTS[dim], explanation)
 
            # ------------------------------------------------------------
            # FINAL SCORE CALCULATION
            # Weighted sum with RTM boosts applied per dimension
            # Capped at 100 to prevent boost inflation exceeding scale
            # ------------------------------------------------------------
            final_score = 0.0
            for d, raw_s in scores.items():
                boost = self.boosts.get(d, 1.0)
                weight = SCORING_WEIGHTS[d]
                contribution = raw_s * weight * boost
                final_score += contribution
 
            final_score = min(round(final_score, 2), 100.0)
 
            self.scored_systems.append({
                "system_name":   system,
                "vendor":        row.get("vendor", ""),
                "final_score":   final_score,
                "scores":        scores,
                "explanations":  explanations,
                "strengths":     str(row.get("strengths", "")),
                "limitations":   str(row.get("limitations", "")),
            })
 
            logger.info(
                f"ScoringEngine: {system} — Final Score: {final_score:.2f}/100"
            )
 
        # Sort descending by final_score
        self.scored_systems.sort(key=lambda x: x["final_score"], reverse=True)
        return self
 
    def get_scored_systems(self) -> list:
        """Returns list of all scored systems sorted by final_score desc."""
        return self.scored_systems
# =============================================================================
# eligibility_engine.py
# PAGE 2 — Eligibility Rules (Hard Disqualifiers)
#
# Applies binary pass/fail rules to each ETRM system.
# Any system failing one or more rules is removed from consideration.
# All decisions are logged with reasoning strings.
# =============================================================================
 
import pandas as pd
from utils.logger import logger, log_rule, log_disqualified
from config import ELIGIBILITY_RULES
 
 
class EligibilityEngine:
    """
    Applies hard disqualification rules to the ETRM master dataset.
 
    Rules applied (from config.ELIGIBILITY_RULES):
      1. Must support Hybrid deployment
      2. Must support SAP integration (any strength above 'None')
      3. Must support Physical trading instruments
      4. Must scale to minimum user capacity (200 users)
 
    Output:
        eligible_df:      DataFrame of systems that passed all rules
        disqualified_df:  DataFrame of systems that failed, with reason
    """
 
    def __init__(self, etrm_df: pd.DataFrame, client_profile: dict):
        self.df = etrm_df.copy()
        self.client = client_profile
        self.eligible_df = pd.DataFrame()
        self.disqualified = []   # List of {system_name, reason}
 
    def run(self) -> "EligibilityEngine":
        """
        Applies all eligibility rules sequentially.
        Systems are removed after first failing rule (fail-fast).
 
        Returns self for method chaining.
        """
        logger.info("EligibilityEngine: Starting eligibility evaluation...")
        results = []
 
        for _, row in self.df.iterrows():
            system = row["system_name"]
            passed_all, reasons = True, []
 
            # ----------------------------------------------------------------
            # RULE 1: Hybrid deployment support
            # ----------------------------------------------------------------
            if ELIGIBILITY_RULES["must_support_hybrid_deployment"]:
                deployment_modes = [
                    d.strip()
                    for d in str(row.get("deployment_models", "")).split(",")
                ]
                rule_pass = "Hybrid" in deployment_modes
                reason_str = (
                    f"Supports Hybrid: {deployment_modes}"
                    if rule_pass
                    else f"Does NOT support Hybrid — supported modes: {deployment_modes}"
                )
                log_rule(system, "hybrid_deployment", rule_pass, reason_str)
                if not rule_pass:
                    passed_all = False
                    reasons.append(f"FAIL: Hybrid deployment not supported")
 
            # ----------------------------------------------------------------
            # RULE 2: SAP integration (must not be 'None')
            # ----------------------------------------------------------------
            if ELIGIBILITY_RULES["must_support_sap_integration"] and passed_all:
                sap_val = str(row.get("sap_integration", "None")).strip()
                rule_pass = sap_val.lower() not in ("none", "n/a", "")
                reason_str = (
                    f"SAP integration level: {sap_val}"
                    if rule_pass
                    else "SAP integration is None/unavailable"
                )
                log_rule(system, "sap_integration", rule_pass, reason_str)
                if not rule_pass:
                    passed_all = False
                    reasons.append(f"FAIL: No SAP integration")
 
            # ----------------------------------------------------------------
            # RULE 3: Physical trading support
            # ----------------------------------------------------------------
            if ELIGIBILITY_RULES["must_support_physical_trading"] and passed_all:
                instruments = [
                    i.strip().lower()
                    for i in str(row.get("supported_instruments", "")).split(",")
                ]
                rule_pass = "physicals" in instruments
                reason_str = (
                    f"Physicals instrument found in: {instruments}"
                    if rule_pass
                    else f"Physicals NOT in supported instruments: {instruments}"
                )
                log_rule(system, "physical_trading", rule_pass, reason_str)
                if not rule_pass:
                    passed_all = False
                    reasons.append("FAIL: Physical trading not supported")
 
            # ----------------------------------------------------------------
            # RULE 4: User capacity
            # ----------------------------------------------------------------
            if passed_all:
                min_cap = ELIGIBILITY_RULES["min_user_capacity"]
                max_users = int(row.get("max_users", 0))
                rule_pass = max_users >= min_cap
                reason_str = (
                    f"Supports {max_users} users — requirement is {min_cap}"
                    if rule_pass
                    else f"Max users {max_users} < required {min_cap}"
                )
                log_rule(system, "user_capacity", rule_pass, reason_str)
                if not rule_pass:
                    passed_all = False
                    reasons.append(f"FAIL: Max users {max_users} < {min_cap}")
 
            # ----------------------------------------------------------------
            # Record outcome
            # ----------------------------------------------------------------
            if passed_all:
                results.append(row)
                logger.info(f"EligibilityEngine: {system} — ELIGIBLE ✓")
            else:
                combined_reason = " | ".join(reasons)
                self.disqualified.append({
                    "system_name": system,
                    "reason":      combined_reason,
                })
                log_disqualified(system, combined_reason)
 
        self.eligible_df = pd.DataFrame(results).reset_index(drop=True)
        logger.info(
            f"EligibilityEngine: {len(self.eligible_df)} systems eligible, "
            f"{len(self.disqualified)} disqualified."
        )
        return self
 
    def get_eligible_systems(self) -> pd.DataFrame:
        """Returns DataFrame of systems that passed all eligibility rules."""
        return self.eligible_df
 
    def get_disqualified_systems(self) -> list:
        """Returns list of dicts: {system_name, reason}."""
        return self.disqualified
# =============================================================================
# config.py
# ETRM Selection Agent — Global Configuration
# All weights, thresholds, and constants live here.
# Change weights here to recalibrate scoring without touching engine code.
# =============================================================================
 
# ---------------------------------------------------------------------------
# SCORING WEIGHTS
# Must sum to exactly 1.0 (100%)
# ---------------------------------------------------------------------------
SCORING_WEIGHTS = {
    "tradable_products_coverage": 0.30,   # 30% — largest driver
    "instruments_coverage":       0.20,   # 20%
    "erp_integration_strength":   0.20,   # 20%
    "size_and_scalability":       0.15,   # 15%
    "deployment_fit":             0.10,   # 10%
    "regional_coverage":          0.05,   #  5%
}
 
# Validate weights sum to 1.0 at import time
_weight_sum = round(sum(SCORING_WEIGHTS.values()), 10)
assert _weight_sum == 1.0, (
    f"SCORING_WEIGHTS must sum to 1.0 — current sum: {_weight_sum}"
)
 
# ---------------------------------------------------------------------------
# ERP INTEGRATION STRENGTH MAPPING
# Maps free-text values in master data to numeric scores (0–100)
# ---------------------------------------------------------------------------
ERP_INTEGRATION_SCORES = {
    "Strong":   100,
    "Moderate":  60,
    "Weak":      20,
    "None":       0,
}
 
# ---------------------------------------------------------------------------
# ELIGIBILITY HARD RULES
# Any system failing ANY of these rules is immediately disqualified.
# Disqualification reason is logged for auditability.
# ---------------------------------------------------------------------------
ELIGIBILITY_RULES = {
    "must_support_hybrid_deployment": True,
    "must_support_sap_integration":   True,   # Any non-None integration
    "must_support_physical_trading":  True,
    "min_user_capacity":              200,     # Must scale to 200 users
}
 
# ---------------------------------------------------------------------------
# SHORTLIST CONFIG
# ---------------------------------------------------------------------------
SHORTLIST_COUNT = 3  # Always produce exactly 3 shortlisted ETRMs
 
# ---------------------------------------------------------------------------
# DATA FILE PATHS
# ---------------------------------------------------------------------------
DATA_PATHS = {
    "etrm_master":    "data/etrm_master_data.xlsx",
    "competitors":    "data/competitor_benchmarking.xlsx",
    "rtm":            "data/sample_rtm.xlsx",
}
 
# ---------------------------------------------------------------------------
# RTM PRIORITY MULTIPLIERS
# Used to boost scoring dimensions tied to Critical requirements
# ---------------------------------------------------------------------------
RTM_PRIORITY_MULTIPLIERS = {
    "Critical": 1.20,
    "High":     1.10,
    "Medium":   1.00,
    "Low":      0.90,
}
 
# ---------------------------------------------------------------------------
# FUNCTIONAL AREA → SCORING DIMENSION MAPPING
# Maps RTM functional areas to the scoring dimension they influence
# ---------------------------------------------------------------------------
RTM_DIMENSION_MAP = {
    "Trading":        "tradable_products_coverage",
    "Risk":           "instruments_coverage",
    "Settlement":     "erp_integration_strength",
    "Integration":    "erp_integration_strength",
    "Infrastructure": "deployment_fit",
}
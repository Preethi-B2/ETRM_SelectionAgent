# =============================================================================
# logger.py
# Audit trail logger — every rule applied, score computed, and decision made
# is recorded with a timestamp and reasoning string.
# This ensures the agent is fully auditable for consulting use.
# =============================================================================
 
import logging
import os
from datetime import datetime
 
# Create logs directory if not present
os.makedirs("logs", exist_ok=True)
 
# Timestamp for this run
_run_ts = datetime.now().strftime("%Y%m%d_%H%M%S")
 
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(f"logs/etrm_run_{_run_ts}.log"),
        logging.StreamHandler(),  # Also print to VS Code terminal
    ]
)
 
logger = logging.getLogger("etrm_agent")
 
 
def log_rule(system_name: str, rule_name: str, passed: bool, reason: str):
    """
    Log the outcome of a single eligibility rule for one ETRM system.
 
    Args:
        system_name: Name of the ETRM being evaluated
        rule_name:   Name of the eligibility rule
        passed:      True = rule passed, False = system disqualified
        reason:      Human-readable explanation
    """
    status = "PASS" if passed else "FAIL"
    logger.info(f"[ELIGIBILITY] {system_name} | {rule_name} | {status} | {reason}")
 
 
def log_score(system_name: str, dimension: str, raw_score: float,
              weight: float, weighted_score: float, explanation: str):
    """
    Log a single dimension score for one ETRM system.
 
    Args:
        system_name:     ETRM system name
        dimension:       Scoring dimension (e.g., tradable_products_coverage)
        raw_score:       0–100 score before weighting
        weight:          Weight for this dimension (0.0–1.0)
        weighted_score:  raw_score * weight
        explanation:     Plain-English explanation of how score was derived
    """
    logger.info(
        f"[SCORE] {system_name} | {dimension} | "
        f"Raw={raw_score:.1f} | Weight={weight:.0%} | "
        f"Weighted={weighted_score:.2f} | {explanation}"
    )
 
 
def log_shortlist(rank: int, system_name: str, total_score: float):
    """Log a shortlisted system with its rank and total score."""
    logger.info(
        f"[SHORTLIST] Rank #{rank} | {system_name} | Total Score={total_score:.2f}"
    )
 
 
def log_disqualified(system_name: str, reason: str):
    """Log a system that was disqualified by eligibility rules."""
    logger.warning(f"[DISQUALIFIED] {system_name} | Reason: {reason}")
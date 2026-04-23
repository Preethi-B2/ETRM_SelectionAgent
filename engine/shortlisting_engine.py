# =============================================================================
# shortlisting_engine.py
# PAGE 2 — Shortlisting Logic
#
# Selects exactly 3 systems from the scored list.
# Adds rank, tier label, and selection rationale for each.
# =============================================================================
 
from utils.logger import logger, log_shortlist
from config import SHORTLIST_COUNT
 
 
class ShortlistingEngine:
    """
    Selects the top-N ETRM systems from the scored list.
 
    Rules:
        - Always selects exactly SHORTLIST_COUNT (3) systems
        - Systems ranked by final_score descending
        - If fewer than 3 eligible systems exist, all are shortlisted
          with a warning flagged in the output
        - Each shortlisted system receives a tier label:
            Rank 1 → "Primary Recommendation"
            Rank 2 → "Strong Contender"
            Rank 3 → "Viable Alternative"
    """
 
    TIER_LABELS = {
        1: "Primary Recommendation",
        2: "Strong Contender",
        3: "Viable Alternative",
    }
 
    def __init__(self, scored_systems: list):
        self.scored_systems = scored_systems   # Already sorted desc
        self.shortlist = []
        self.warning = None
 
    def run(self) -> "ShortlistingEngine":
        """
        Selects top-N systems. Returns self for method chaining.
        """
        logger.info("ShortlistingEngine: Selecting shortlist...")
 
        available = len(self.scored_systems)
 
        if available < SHORTLIST_COUNT:
            self.warning = (
                f"Only {available} systems passed eligibility — "
                f"fewer than the required {SHORTLIST_COUNT} shortlist slots."
            )
            logger.warning(f"ShortlistingEngine: {self.warning}")
 
        selected = self.scored_systems[:SHORTLIST_COUNT]
 
        for rank, system in enumerate(selected, start=1):
            tier = self.TIER_LABELS.get(rank, f"Option {rank}")
            entry = {
                **system,
                "rank":  rank,
                "tier":  tier,
            }
            self.shortlist.append(entry)
            log_shortlist(rank, system["system_name"], system["final_score"])
 
        return self
 
    def get_shortlist(self) -> list:
        """Returns shortlisted systems with rank and tier label."""
        return self.shortlist
 
    def get_warning(self) -> str | None:
        """Returns a warning string if fewer than 3 systems were available."""
        return self.warning
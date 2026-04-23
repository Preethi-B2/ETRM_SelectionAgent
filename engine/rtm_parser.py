# =============================================================================
# rtm_parser.py
# PAGE 1 — Requirements Gathering
#
# Parses the RTM Excel file, categorizes each requirement by functional area,
# computes priority distribution, and generates a structured summary.
# No recommendations are made at this stage.
# =============================================================================
 
import pandas as pd
from collections import defaultdict
from utils.logger import logger
from config import RTM_PRIORITY_MULTIPLIERS, RTM_DIMENSION_MAP
 
 
class RTMParser:
    """
    Parses and categorizes the Requirements Traceability Matrix.
 
    Outputs:
        - requirements_summary: dict of {functional_area: [requirements]}
        - priority_counts:      dict of {priority_level: count}
        - dimension_boosts:     dict of {scoring_dimension: boost_multiplier}
          (Used downstream by the scoring engine to amplify scores
           in dimensions where client has Critical requirements)
    """
 
    def __init__(self, rtm_df: pd.DataFrame):
        self.df = rtm_df
        self.requirements_summary = defaultdict(list)
        self.priority_counts = defaultdict(int)
        self.dimension_boosts = {}  # Populated by analyze()
 
    def parse(self) -> "RTMParser":
        """
        Main parse method. Categorizes every requirement and computes
        dimension boost multipliers based on priority distribution.
 
        Returns self for method chaining.
        """
        logger.info("RTMParser: Starting requirement parsing...")
 
        for _, row in self.df.iterrows():
            area = str(row.get("functional_area", "Unknown")).strip()
            priority = str(row.get("priority", "Medium")).strip()
            rtm_id = str(row.get("rtm_id", "")).strip()
            requirement = str(row.get("requirement", "")).strip()
 
            # Bucket by functional area
            self.requirements_summary[area].append({
                "rtm_id":    rtm_id,
                "priority":  priority,
                "requirement": requirement,
                "effort":    str(row.get("effort", "")).strip(),
            })
 
            # Count priorities
            self.priority_counts[priority] += 1
 
        # Compute dimension boosts
        self._compute_dimension_boosts()
 
        logger.info(
            f"RTMParser: Parsed {len(self.df)} requirements across "
            f"{len(self.requirements_summary)} functional areas."
        )
        return self
 
    def _compute_dimension_boosts(self):
        """
        For each scoring dimension, compute a boost multiplier based on
        the highest-priority requirement mapped to that dimension.
 
        Logic:
          - If any Critical requirement maps to a dimension → boost = 1.20
          - If any High requirement maps to that dimension → boost = 1.10
          - Otherwise → boost = 1.00 (no amplification)
 
        This lets RTM data influence scoring without changing architecture.
        """
        # Track highest priority seen per dimension
        dim_priority_seen = {}
 
        for _, row in self.df.iterrows():
            area = str(row.get("functional_area", "")).strip()
            priority = str(row.get("priority", "Medium")).strip()
            dimension = RTM_DIMENSION_MAP.get(area)
 
            if dimension is None:
                continue  # No mapping defined — skip
 
            # Keep the "highest" priority per dimension
            current = dim_priority_seen.get(dimension)
            if current is None:
                dim_priority_seen[dimension] = priority
            elif (
                priority == "Critical" or
                (priority == "High" and current not in ("Critical",))
            ):
                dim_priority_seen[dimension] = priority
 
        # Convert priority label to multiplier
        for dimension, priority in dim_priority_seen.items():
            multiplier = RTM_PRIORITY_MULTIPLIERS.get(priority, 1.00)
            self.dimension_boosts[dimension] = multiplier
            logger.info(
                f"RTMParser: Dimension '{dimension}' boost = {multiplier} "
                f"(driven by '{priority}' priority requirement)"
            )
 
    def get_page1_summary(self) -> dict:
        """
        Returns a structured dict suitable for Page 1 narrative generation.
 
        Returns:
            {
              "total_requirements": int,
              "priority_distribution": {"Critical": N, "High": N, ...},
              "categories": {"Trading": [...], "Risk": [...], ...},
              "critical_requirements": [list of Critical RTM rows]
            }
        """
        critical_reqs = []
        for area, reqs in self.requirements_summary.items():
            for r in reqs:
                if r["priority"] == "Critical":
                    critical_reqs.append({**r, "functional_area": area})
 
        return {
            "total_requirements":    len(self.df),
            "priority_distribution": dict(self.priority_counts),
            "categories":            dict(self.requirements_summary),
            "critical_requirements": critical_reqs,
        }
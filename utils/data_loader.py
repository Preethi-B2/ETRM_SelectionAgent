# =============================================================================
# data_loader.py
# Loads all Excel/CSV data files into pandas DataFrames.
# No data is hardcoded in engine modules — all data flows from here.
# =============================================================================
 
import pandas as pd
from utils.logger import logger
from config import DATA_PATHS
 
 
def load_etrm_master() -> pd.DataFrame:
    """
    Load the ETRM master data file.
    Each row = one ETRM system with its capabilities.
 
    Returns:
        DataFrame with columns: system_name, vendor, supported_products,
        supported_instruments, sap_integration, regions, deployment_models,
        max_users, strengths, limitations
    """
    path = DATA_PATHS["etrm_master"]
    logger.info(f"Loading ETRM master data from: {path}")
    df = pd.read_excel(path)
 
    # Normalize column names: lowercase, replace spaces with underscores
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
 
    # Validate required columns exist
    required_cols = [
        "system_name", "vendor", "supported_products",
        "supported_instruments", "sap_integration", "regions",
        "deployment_models", "max_users", "strengths", "limitations"
    ]
    _validate_columns(df, required_cols, path)
 
    logger.info(f"Loaded {len(df)} ETRM systems from master data.")
    return df
 
 
def load_competitor_data() -> pd.DataFrame:
    """
    Load competitor benchmarking data.
    ⚠️ This data must come from file — never fabricated.
 
    Returns:
        DataFrame with columns: competitor_name, industry, etrm_system,
        impl_duration_months, cost_range_usd, strengths, pain_points
    """
    path = DATA_PATHS["competitors"]
    logger.info(f"Loading competitor benchmarking data from: {path}")
    df = pd.read_excel(path)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
 
    required_cols = [
        "competitor_name", "industry", "etrm_system",
        "impl_duration_months", "cost_range_usd", "strengths", "pain_points"
    ]
    _validate_columns(df, required_cols, path)
 
    logger.info(f"Loaded {len(df)} competitor records.")
    return df
 
 
def load_rtm() -> pd.DataFrame:
    """
    Load the Requirements Traceability Matrix (RTM).
 
    Returns:
        DataFrame with columns: rtm_id, requirement, description,
        acceptance_criteria, priority, functional_area, owner, effort
    """
    path = DATA_PATHS["rtm"]
    logger.info(f"Loading RTM from: {path}")
    df = pd.read_excel(path)
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
 
    required_cols = [
        "rtm_id", "requirement", "description",
        "acceptance_criteria", "priority", "functional_area",
        "owner", "effort"
    ]
    _validate_columns(df, required_cols, path)
 
    logger.info(f"Loaded {len(df)} RTM requirements.")
    return df
 
 
def _validate_columns(df: pd.DataFrame, required: list, path: str):
    """
    Check that all required columns are present in a DataFrame.
    Raises ValueError with actionable message if any are missing.
    """
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(
            f"File '{path}' is missing required columns: {missing}\n"
            f"Found columns: {list(df.columns)}"
        )
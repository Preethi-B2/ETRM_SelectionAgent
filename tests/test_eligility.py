# =============================================================================
# test_eligibility.py
# Unit tests for EligibilityEngine
# Run: python -m pytest tests/ -v
# =============================================================================
 
import pytest
import pandas as pd
from engine.eligibility_engine import EligibilityEngine
 
CLIENT = {
    "deployment_model": "Hybrid",
    "erp_system": "SAP S/4HANA",
    "user_count_max": 200,
}
 
def _make_row(**kwargs):
    """Helper to create a single-row DataFrame for testing."""
    defaults = {
        "system_name": "TestSystem",
        "deployment_models": "Cloud,On-Premise,Hybrid",
        "sap_integration": "Strong",
        "supported_instruments": "Futures,Options,Swaps,Physicals",
        "max_users": 300,
    }
    defaults.update(kwargs)
    return pd.DataFrame([defaults])
 
 
def test_eligible_system_passes_all_rules():
    df = _make_row()
    engine = EligibilityEngine(df, CLIENT).run()
    assert len(engine.get_eligible_systems()) == 1
    assert len(engine.get_disqualified_systems()) == 0
 
 
def test_no_hybrid_disqualifies():
    df = _make_row(deployment_models="Cloud,On-Premise")
    engine = EligibilityEngine(df, CLIENT).run()
    assert len(engine.get_eligible_systems()) == 0
    assert "Hybrid" in engine.get_disqualified_systems()[0]["reason"]
 
 
def test_no_sap_disqualifies():
    df = _make_row(sap_integration="None")
    engine = EligibilityEngine(df, CLIENT).run()
    assert len(engine.get_eligible_systems()) == 0
 
 
def test_no_physicals_disqualifies():
    df = _make_row(supported_instruments="Futures,Options,Swaps")
    engine = EligibilityEngine(df, CLIENT).run()
    assert len(engine.get_eligible_systems()) == 0
 
 
def test_insufficient_users_disqualifies():
    df = _make_row(max_users=100)
    engine = EligibilityEngine(df, CLIENT).run()
    assert len(engine.get_eligible_systems()) == 0
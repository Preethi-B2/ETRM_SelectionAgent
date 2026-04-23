# =============================================================================
# test_scoring.py
# Unit tests for ScoringEngine
# =============================================================================
 
import pytest
import pandas as pd
from engine.scoring_engine import ScoringEngine
 
CLIENT = {
    "required_products": ["Crude Oil", "LNG", "Renewables"],
    "required_instruments": ["Futures", "Options", "Physicals"],
    "deployment_model": "Hybrid",
    "regions": ["North America", "Europe"],
}
 
def _make_system(**kwargs):
    defaults = {
        "system_name": "TestSystem",
        "vendor": "TestVendor",
        "supported_products": "Crude Oil,LNG,Renewables",
        "supported_instruments": "Futures,Options,Physicals",
        "sap_integration": "Strong",
        "max_users": 500,
        "deployment_models": "Cloud,Hybrid",
        "regions": "North America,Europe",
        "strengths": "Good",
        "limitations": "None",
    }
    defaults.update(kwargs)
    return pd.DataFrame([defaults])
 
 
def test_perfect_score_possible():
    """A system matching all criteria should score 100."""
    df = _make_system()
    engine = ScoringEngine(df, CLIENT).run()
    result = engine.get_scored_systems()[0]
    assert result["final_score"] == 100.0
    print(result)
 
 
def test_partial_product_coverage_reduces_score():
    """System missing 1 of 3 products should score < 100."""
    df = _make_system(supported_products="Crude Oil,LNG")  # Missing Renewables
    engine = ScoringEngine(df, CLIENT).run()
    result = engine.get_scored_systems()[0]
    assert result["final_score"] < 100.0
 
 
def test_weak_sap_reduces_erp_score():
    df = _make_system(sap_integration="Weak")
    engine = ScoringEngine(df, CLIENT).run()
    scores = engine.get_scored_systems()[0]["scores"]
    assert scores["erp_integration_strength"] == 20
 
 
def test_scores_are_0_to_100():
    """All dimension raw scores must be within 0–100."""
    df = _make_system()
    engine = ScoringEngine(df, CLIENT).run()
    for s in engine.get_scored_systems():
        for dim, val in s["scores"].items():
            assert 0 <= val <= 100, f"{dim} score {val} out of range"
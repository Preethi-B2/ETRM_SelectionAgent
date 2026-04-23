# =============================================================================
# test_rtm_parser.py
# Unit tests for RTMParser
# =============================================================================
 
import pytest
import pandas as pd
from engine.rtm_parser import RTMParser
 
 
def _make_rtm():
    return pd.DataFrame([
        {"rtm_id": "RTM-001", "requirement": "Req A", "description": "Desc",
         "acceptance_criteria": "AC", "priority": "Critical",
         "functional_area": "Trading", "owner": "FO", "effort": "High"},
        {"rtm_id": "RTM-002", "requirement": "Req B", "description": "Desc",
         "acceptance_criteria": "AC", "priority": "High",
         "functional_area": "Integration", "owner": "IT", "effort": "Medium"},
        {"rtm_id": "RTM-003", "requirement": "Req C", "description": "Desc",
         "acceptance_criteria": "AC", "priority": "Medium",
         "functional_area": "Risk", "owner": "MO", "effort": "Low"},
    ])
 
 
def test_parse_returns_self():
    parser = RTMParser(_make_rtm())
    result = parser.parse()
    assert result is parser
 
 
def test_correct_requirement_count():
    parser = RTMParser(_make_rtm()).parse()
    summary = parser.get_page1_summary()
    assert summary["total_requirements"] == 3
 
 
def test_critical_requirements_identified():
    parser = RTMParser(_make_rtm()).parse()
    summary = parser.get_page1_summary()
    assert len(summary["critical_requirements"]) == 1
    assert summary["critical_requirements"][0]["rtm_id"] == "RTM-001"
 
 
def test_dimension_boost_applied_for_critical():
    parser = RTMParser(_make_rtm()).parse()
    # Trading → tradable_products_coverage, Critical → boost 1.20
    assert parser.dimension_boosts.get("tradable_products_coverage") == 1.20
 
 
def test_functional_areas_bucketed_correctly():
    parser = RTMParser(_make_rtm()).parse()
    summary = parser.get_page1_summary()
    assert "Trading" in summary["categories"]
    assert "Integration" in summary["categories"]
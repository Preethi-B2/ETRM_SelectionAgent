#!/usr/bin/env python
# Temporary script to restore client_profile.py

content = '''# =============================================================================
# client_profile.py
# Hard-coded client input for Exxon Mobil.
# In production: replace with JSON/API input or form-based UI dict.
# =============================================================================

CLIENT_PROFILE = {
    "company_name":      "Exxon Mobil",
    "industry_segment":  "Fully Integrated",         # Upstream + Midstream + Downstream
    "sub_segments":      ["Upstream", "Midstream", "Downstream"],

    # Geographic footprint
    "regions": ["North America", "Europe", "South America"],

    # User scale
    "user_count_min":    50,
    "user_count_max":    200,
    "user_offices":      ["Front Office", "Middle Office", "Back Office"],

    # ERP landscape
    "erp_system":        "SAP S/4HANA",

    # Current ETRM (being replaced)
    "current_etrm":      "SAP Commodity Management",

    # Preferred deployment
    "deployment_model":  "Hybrid",

    # Trade types required
    "trade_types": {
        "physical": ["All"],
        "financial": ["Futures", "Options", "Swaps"],
    },

    # Commodities / products required
    "required_products": [
        "Crude Oil",
        "Refined Products",
        "LNG",
        "NGL",
        "Petrochemicals",
        "Renewables",
    ],

    # Financial instruments required
    "required_instruments": [
        "Futures",
        "Options",
        "Swaps",
        "Physicals",
    ],

    # Pricing models required (all except Prepayment)
    "required_pricing_models": [
        "Fixed Price",
        "Index Price",
        "Formula Price",
        "Market Price",
    ],
    "excluded_pricing_models": ["Prepayment"],
}
'''

with open('inputs/client_profile.py', 'w') as f:
    f.write(content)
print('File restored successfully!')

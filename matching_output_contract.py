"""
OFFICIAL OUTPUT FORMAT - All teammates must follow this
Version: 1.0
Last Updated: 2026-04-24
"""

from typing import TypedDict, List

class MatchResult(TypedDict):
    """Single match result - consumed by frontend"""
    facility_id: str
    facility_name: str
    industry_type: str
    location: str
    
    final_score: float
    material_score: float
    economics_score: float
    logistics_score: float
    
    distance_km: float
    annual_savings: int
    monthly_savings: int
    cost_per_ton: int
    revenue_per_ton: int
    transport_cost_per_ton: int
    net_benefit_per_ton: int
    
    co2_saved_annual: float
    
    why_matched: str
    compatibility_reason: str

class AnalysisResponse(TypedDict):
    """Complete API response structure"""
    success: bool
    input_summary: dict
    matches: List[MatchResult]
    total_found: int
    processing_time_ms: int

EXAMPLE_OUTPUT = {
    "success": True,
    "input_summary": {
        "description": "Pharmaceutical spent solvents",
        "quantity_tons_month": 15,
        "location": "Bommasandra"
    },
    "matches": [
        {
            "facility_id": "CEMENT_001",
            "facility_name": "Cement Plant - Raichur",
            "industry_type": "Cement Manufacturing",
            "location": "Raichur",
            "final_score": 89.2,
            "material_score": 91.0,
            "economics_score": 88.5,
            "logistics_score": 85.0,
            "distance_km": 287.4,
            "annual_savings": 2350000,
            "monthly_savings": 195833,
            "cost_per_ton": 9500,
            "revenue_per_ton": 2000,
            "transport_cost_per_ton": 950,
            "net_benefit_per_ton": 10550,
            "co2_saved_annual": 18.5,
            "why_matched": "High calorific value (4200 kcal/kg) matches cement kiln alternative fuel requirements",
            "compatibility_reason": "Pharmaceutical solvents → Cement kiln alternative fuel"
        }
    ],
    "total_found": 8,
    "processing_time_ms": 1243
}
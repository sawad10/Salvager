from salvager_core import SalvagerCore
from demo_scenario import verify_demo_scenario, DEMO_INPUT

MOCK_FACILITIES = [
    {
        'id': 'CEMENT_001',
        'name': 'Cement Plant - Raichur',
        'industry_type': 'Cement Manufacturing',
        'location': 'raichur',
        'demand_description': 'Alternative fuel with high calorific value for kiln',
        'application': 'Cement kiln alternative fuel',
        'preferred_state': 'liquid',
        'min_calorific_value': 3500,
        'payment_per_ton': 2000
    },
    {
        'id': 'CEMENT_002',
        'name': 'Cement Plant - Belgaum',
        'industry_type': 'Cement Manufacturing',
        'location': 'belgaum',
        'demand_description': 'High calorific alternative fuel for cement production',
        'application': 'Cement kiln fuel',
        'preferred_state': 'liquid',
        'min_calorific_value': 3200,
        'payment_per_ton': 1500
    },
    {
        'id': 'STEEL_001',
        'name': 'Steel Recycling - Tumakuru',
        'industry_type': 'Steel Manufacturing',
        'location': 'tumakuru',
        'demand_description': 'Iron scrap and metal waste for recycling',
        'application': 'Steel making',
        'preferred_state': 'solid',
        'min_calorific_value': 0,
        'payment_per_ton': 500
    },
    {
        'id': 'PWR_001',
        'name': 'Biomass Power Plant - Mysore',
        'industry_type': 'Power Generation',
        'location': 'mysore',
        'demand_description': 'Biomass and organic waste for energy generation',
        'application': 'Biomass power',
        'preferred_state': 'solid',
        'min_calorific_value': 2500,
        'payment_per_ton': 800
    }
]

def test_output_contract():
    """Verify output matches contract exactly"""
    core = SalvagerCore(MOCK_FACILITIES)
    
    result = core.analyze_waste(
        description="Test waste",
        quantity_tons_month=10,
        location="bangalore"
    )
    
    assert 'success' in result
    assert 'matches' in result
    assert isinstance(result['matches'], list)
    
    if len(result['matches']) > 0:
        match = result['matches'][0]
        
        required_fields = [
            'facility_id', 'facility_name', 'final_score',
            'material_score', 'economics_score', 'logistics_score',
            'distance_km', 'annual_savings', 'monthly_savings',
            'co2_saved_annual', 'why_matched'
        ]
        
        for field in required_fields:
            assert field in match, f"Missing field: {field}"
        
        assert isinstance(match['final_score'], (int, float))
        assert isinstance(match['annual_savings'], int)
        assert isinstance(match['why_matched'], str)
    
    print("[PASS] Output contract verified")
    return True

def test_demo_scenario():
    """Verify demo scenario works as expected"""
    core = SalvagerCore(MOCK_FACILITIES)
    return verify_demo_scenario(core)

def test_semantic_matching():
    """Test semantic understanding"""
    core = SalvagerCore(MOCK_FACILITIES)
    
    result = core.analyze_waste(
        description="Spent pickling acid for metal treatment",
        quantity_tons_month=8,
        location="bangalore"
    )
    
    if len(result['matches']) > 0:
        print(f"[PASS] Semantic matching found {len(result['matches'])} matches")
        return True
    return False

def test_semantic_scores():
    """Debug: Show actual semantic similarity scores"""
    from core_matcher import SemanticMatcher
    
    matcher = SemanticMatcher()
    
    demo_waste = "Spent pharmaceutical solvents from API manufacturing"
    waste_emb = matcher.encode_waste(demo_waste)
    
    print(f"\n=== Semantic Score Debug ===")
    print(f"Waste: {demo_waste}\n")
    
    for fac in MOCK_FACILITIES:
        fac_emb = matcher.encode_waste(fac['demand_description'])
        score = float(matcher.model.encode([demo_waste, fac['demand_description']], convert_to_numpy=True))
        from sklearn.metrics.pairwise import cosine_similarity
        score = cosine_similarity(waste_emb.reshape(1, -1), fac_emb.reshape(1, -1))[0][0]
        print(f"{fac['name']}: {score:.3f} - {fac['demand_description']}")

if __name__ == "__main__":
    print("=== Running Integration Tests ===\n")
    
    print("Test 1: Output Contract")
    test_output_contract()
    print()
    
    print("Test 2: Demo Scenario")
    test_demo_scenario()
    print()
    
    print("Test 3: Semantic Matching")
    test_semantic_matching()
    print()
    
    print("=== All Tests Complete ===")
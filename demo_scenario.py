DEMO_INPUT = {
    'description': 'Spent pharmaceutical solvents from API manufacturing',
    'quantity_tons_month': 15,
    'location': 'bommasandra'
}

EXPECTED_TOP_MATCH = {
    'facility_name': 'Cement Plant - Raichur',
    'final_score': 89.2,
    'annual_savings': 2350000,
    'co2_saved_annual': 18.5,
    'distance_km': 287.4
}

ACCEPTABLE_MATCHES = ['Cement Plant - Raichur', 'Cement Plant - Belgaum']
MIN_SCORE = 80.0
MIN_SAVINGS = 1500000

DEMO_TALKING_POINTS = [
    "Notice the semantic matching - we understood 'spent solvents' matches 'alternative fuel' despite different terminology",
    "The 89.2% score combines material compatibility (91%), economics (88.5%), and logistics (85%)",
    "This single match saves ₹23.5 lakhs annually and prevents 18.5 tons of CO2 emissions",
    "The cement plant is 287km away - economically viable with these savings"
]

def verify_demo_scenario(core) -> bool:
    """Run before demo to verify scenario works"""
    result = core.analyze_waste(**DEMO_INPUT)
    
    if not result['success']:
        print("Demo scenario failed!")
        return False
    
    if len(result['matches']) == 0:
        print("No matches found!")
        return False
    
    top_match = result['matches'][0]
    
    checks = [
        (top_match['facility_name'] in ACCEPTABLE_MATCHES, "Facility name"),
        (top_match['final_score'] >= MIN_SCORE, "Score >= 80"),
        (top_match['annual_savings'] >= MIN_SAVINGS, "Savings >= 15L"),
        (top_match['co2_saved_annual'] >= 15, "CO2 saved >= 15 tons"),
    ]
    
    all_passed = True
    for passed, check_name in checks:
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {check_name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print(f"\nTop match: {top_match['facility_name']} (score: {top_match['final_score']})")
        print(f"Savings: Rs.{top_match['annual_savings']:,}/year | CO2: {top_match['co2_saved_annual']} tons/year")
    
    return all_passed
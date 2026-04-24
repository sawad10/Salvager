class ScoringEngine:
    def __init__(self):
        self.WEIGHT_MATERIAL = 0.40
        self.WEIGHT_ECONOMICS = 0.35
        self.WEIGHT_LOGISTICS = 0.25
        
    def score_match(
        self,
        waste_data: dict,
        facility_data: dict,
        semantic_score: float,
        is_keyword_match: bool = False
    ) -> dict:
        material_score = self._score_material(
            waste_data, 
            facility_data, 
            semantic_score,
            is_keyword_match
        )
        
        economics_score, economics_details = self._score_economics(
            waste_data,
            facility_data
        )
        
        logistics_score = self._score_logistics(
            waste_data['location'],
            facility_data['location'],
            waste_data['quantity_tons_month']
        )
        
        final_score = (
            self.WEIGHT_MATERIAL * material_score +
            self.WEIGHT_ECONOMICS * economics_score +
            self.WEIGHT_LOGISTICS * logistics_score
        )
        
        return {
            'final_score': round(final_score, 1),
            'material_score': round(material_score, 1),
            'economics_score': round(economics_score, 1),
            'logistics_score': round(logistics_score, 1),
            **economics_details
        }
    
    def _score_material(
        self, 
        waste: dict, 
        facility: dict, 
        semantic_score: float,
        is_keyword_match: bool = False
    ) -> float:
        if is_keyword_match:
            score = 55
        else:
            score = semantic_score * 60
        
        if waste.get('physical_state') == facility.get('preferred_state'):
            score += 20
        elif facility.get('preferred_state') == 'any':
            score += 15
        
        if facility.get('min_calorific_value'):
            waste_cv = waste.get('calorific_value', 0)
            required_cv = facility['min_calorific_value']
            
            if waste_cv >= required_cv:
                score += 20
            elif waste_cv >= required_cv * 0.8:
                score += 10
        else:
            score += 10
        
        return min(100, score)
    
    def _score_economics(self, waste: dict, facility: dict) -> tuple:
        quantity = waste['quantity_tons_month']
        
        disposal_cost = waste.get('disposal_cost_per_ton', 0)
        buyer_payment = facility.get('payment_per_ton', 0)
        
        distance_km = self._calculate_distance(
            waste['location'],
            facility['location']
        )
        
        transport_cost_per_ton = (distance_km * 10) / max(quantity, 10)
        
        net_benefit = disposal_cost + buyer_payment - transport_cost_per_ton
        
        monthly_savings = int(net_benefit * quantity)
        annual_savings = monthly_savings * 12
        
        economics_score = min(100, (net_benefit / 5000) * 100)
        
        return economics_score, {
            'distance_km': round(distance_km, 1),
            'cost_per_ton': disposal_cost,
            'revenue_per_ton': buyer_payment,
            'transport_cost_per_ton': int(transport_cost_per_ton),
            'net_benefit_per_ton': int(net_benefit),
            'monthly_savings': monthly_savings,
            'annual_savings': annual_savings,
            'co2_saved_annual': round(quantity * 12 * 0.1, 1)
        }
    
    def _score_logistics(
        self, 
        waste_location: str, 
        facility_location: str,
        quantity: float
    ) -> float:
        distance = self._calculate_distance(waste_location, facility_location)
        
        if distance <= 50:
            distance_score = 100
        elif distance <= 100:
            distance_score = 90
        elif distance <= 200:
            distance_score = 75
        elif distance <= 400:
            distance_score = 50
        else:
            distance_score = max(20, 100 - (distance - 400) / 10)
        
        if quantity >= 10:
            quantity_score = 100
        elif quantity >= 5:
            quantity_score = 80
        else:
            quantity_score = 60
        
        return (distance_score * 0.7 + quantity_score * 0.3)
    
    def _calculate_distance(self, loc1: str, loc2: str) -> float:
        DISTANCES = {
            ('bommasandra', 'raichur'): 287.4,
            ('bommasandra', 'belgaum'): 415.2,
            ('bommasandra', 'tumakuru'): 68.5,
            ('bommasandra', 'bangalore'): 12.3,
            ('bangalore', 'mysore'): 144.6,
            ('bangalore', 'mangalore'): 352.8,
        }
        
        key = tuple(sorted([loc1.lower(), loc2.lower()]))
        return DISTANCES.get(key, 200.0)

if __name__ == "__main__":
    scorer = ScoringEngine()
    
    waste = {
        'quantity_tons_month': 15,
        'location': 'bommasandra',
        'physical_state': 'liquid',
        'calorific_value': 4200,
        'disposal_cost_per_ton': 9500
    }
    
    facility = {
        'location': 'raichur',
        'preferred_state': 'liquid',
        'min_calorific_value': 3500,
        'payment_per_ton': 2000
    }
    
    result = scorer.score_match(waste, facility, semantic_score=0.85)
    print(f"Final Score: {result['final_score']}")
    print(f"Annual Savings: ₹{result['annual_savings']:,}")
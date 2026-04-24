from core_matcher import SemanticMatcher
from scoring_engine import ScoringEngine
import time

class SalvagerCore:
    def __init__(self, facilities_data: list):
        self.matcher = SemanticMatcher()
        self.scorer = ScoringEngine()
        self.facilities = facilities_data
        
        print("Pre-computing facility embeddings...")
        for facility in self.facilities:
            if 'demand_embedding' not in facility:
                facility['demand_embedding'] = self.matcher.encode_waste(
                    facility['demand_description']
                )
        print(f"Loaded {len(self.facilities)} facilities")
    
    def analyze_waste(
        self,
        description: str,
        quantity_tons_month: float,
        location: str,
        top_k: int = 5
    ) -> dict:
        start_time = time.time()
        
        waste_embedding = self.matcher.encode_waste(description)
        
        semantic_matches = self.matcher.find_semantic_matches(
            waste_embedding,
            self.facilities,
            waste_description=description,
            top_k=top_k * 2
        )
        
        waste_data = {
            'description': description,
            'quantity_tons_month': quantity_tons_month,
            'location': location,
            'physical_state': self._infer_state(description),
            'calorific_value': self._infer_calorific(description),
            'disposal_cost_per_ton': self._estimate_disposal_cost(description)
        }
        
        scored_matches = []
        for match in semantic_matches:
            facility = match['facility']
            semantic_score = match['semantic_score']
            is_keyword_match = match.get('keyword_matched', False)
            
            scores = self.scorer.score_match(
                waste_data,
                facility,
                semantic_score,
                is_keyword_match=is_keyword_match
            )
            
            result = {
                'facility_id': facility['id'],
                'facility_name': facility['name'],
                'industry_type': facility['industry_type'],
                'location': facility['location'],
                'final_score': scores['final_score'],
                'material_score': scores['material_score'],
                'economics_score': scores['economics_score'],
                'logistics_score': scores['logistics_score'],
                'distance_km': scores['distance_km'],
                'annual_savings': scores['annual_savings'],
                'monthly_savings': scores['monthly_savings'],
                'cost_per_ton': scores['cost_per_ton'],
                'revenue_per_ton': scores['revenue_per_ton'],
                'transport_cost_per_ton': scores['transport_cost_per_ton'],
                'net_benefit_per_ton': scores['net_benefit_per_ton'],
                'co2_saved_annual': scores['co2_saved_annual'],
                'why_matched': self._generate_explanation(facility, scores),
                'compatibility_reason': f"{self._simplify_waste_type(description)} → {facility['application']}"
            }
            
            scored_matches.append(result)
        
        scored_matches.sort(key=lambda x: x['final_score'], reverse=True)
        top_matches = scored_matches[:top_k]
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return {
            'success': True,
            'input_summary': {
                'description': description,
                'quantity_tons_month': quantity_tons_month,
                'location': location
            },
            'matches': top_matches,
            'total_found': len(scored_matches),
            'processing_time_ms': processing_time
        }
    
    def _infer_state(self, description: str) -> str:
        desc_lower = description.lower()
        if any(word in desc_lower for word in ['liquid', 'slurry', 'spent', 'effluent']):
            return 'liquid'
        elif any(word in desc_lower for word in ['solid', 'powder', 'dust', 'ash']):
            return 'solid'
        return 'unknown'
    
    def _infer_calorific(self, description: str) -> int:
        desc_lower = description.lower()
        
        if any(word in desc_lower for word in ['solvent', 'oil', 'plastic']):
            return 4200
        elif any(word in desc_lower for word in ['organic', 'biomass', 'wood']):
            return 2800
        elif any(word in desc_lower for word in ['bagasse', 'sludge']):
            return 1500
        return 0
    
    def _estimate_disposal_cost(self, description: str) -> int:
        desc_lower = description.lower()
        
        if any(word in desc_lower for word in ['pharma', 'chemical', 'solvent', 'toxic']):
            return 9500
        elif any(word in desc_lower for word in ['metal', 'sludge']):
            return 3500
        return 800
    
    def _generate_explanation(self, facility: dict, scores: dict) -> str:
        reasons = []
        
        if scores['material_score'] > 80:
            reasons.append("Strong material compatibility")
        
        if scores['economics_score'] > 80:
            reasons.append(f"High economic value (₹{scores['annual_savings']//100000}L/year)")
        
        if scores['logistics_score'] > 80:
            reasons.append("Favorable logistics")
        
        return "; ".join(reasons) if reasons else "Moderate compatibility"
    
    def _simplify_waste_type(self, description: str) -> str:
        desc_lower = description.lower()
        
        if 'pharma' in desc_lower or 'solvent' in desc_lower:
            return "Pharmaceutical solvents"
        elif 'bagasse' in desc_lower:
            return "Bagasse"
        elif 'ash' in desc_lower or 'slag' in desc_lower:
            return "Industrial ash"
        
        return " ".join(description.split()[:3])

if __name__ == "__main__":
    mock_facilities = [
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
        }
    ]
    
    core = SalvagerCore(mock_facilities)
    
    result = core.analyze_waste(
        description="Pharmaceutical spent solvents with high organic content",
        quantity_tons_month=15,
        location="bommasandra"
    )
    
    print("=== ANALYSIS RESULT ===")
    print(f"Found {len(result['matches'])} matches")
    print(f"Top match: {result['matches'][0]['facility_name']}")
    print(f"Score: {result['matches'][0]['final_score']}")
    print(f"Annual savings: ₹{result['matches'][0]['annual_savings']:,}")
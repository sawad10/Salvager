from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

MATERIAL_KEYWORDS = {
    'solvent': ['alternative fuel', 'kiln fuel', 'fuel', 'combustion'],
    'pharma': ['alternative fuel', 'kiln fuel', 'fuel', 'combustion'],
    'chemical': ['alternative fuel', 'kiln fuel', 'recycling', 'processing'],
    'acid': ['pH adjustment', 'neutralization', 'waste treatment'],
    'sludge': ['wastewater', 'treatment', 'cement', 'aggregate'],
    'ash': ['cement', 'construction', 'aggregate', 'building'],
    'scrap': ['steel', 'recycling', 'metal', 'furnace'],
    'biomass': ['power', 'energy', 'combustion', 'boiler'],
    'bagasse': ['power', 'energy', 'boiler', 'cogeneration'],
    'oil': ['alternative fuel', 'fuel', 'energy', 'combustion'],
}

class SemanticMatcher:
    def __init__(self):
        print("Loading semantic model...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("Model loaded successfully")
        
    def encode_waste(self, description: str) -> np.ndarray:
        return self.model.encode(description, convert_to_numpy=True)
    
    def _keyword_match_score(self, waste_desc: str, facility_desc: str) -> float:
        waste_lower = waste_desc.lower()
        facility_lower = facility_desc.lower()
        
        for waste_keyword, facility_matches in MATERIAL_KEYWORDS.items():
            if waste_keyword in waste_lower:
                for fac_match in facility_matches:
                    if fac_match in facility_lower:
                        return 0.7
                for waste_keyword2, facility_matches2 in MATERIAL_KEYWORDS.items():
                    if waste_keyword2 != waste_keyword:
                        for fac_match in facility_matches2:
                            if fac_match in facility_lower:
                                return 0.5
        return 0.0
    
    def find_semantic_matches(
        self, 
        waste_embedding: np.ndarray,
        candidate_facilities: list,
        waste_description: str = "",
        top_k: int = 10
    ) -> list:
        facility_embeddings = np.array([
            fac['demand_embedding'] for fac in candidate_facilities
        ])
        
        similarities = cosine_similarity(
            waste_embedding.reshape(1, -1),
            facility_embeddings
        )[0]
        
        results = []
        for idx, sim_score in enumerate(similarities):
            facility = candidate_facilities[idx]
            combined_score = sim_score
            
            if waste_description:
                kw_score = self._keyword_match_score(
                    waste_description, 
                    facility.get('demand_description', '')
                )
                combined_score = max(sim_score, kw_score)
            
            if combined_score >= 0.25:
                results.append({
                    'facility': facility,
                    'semantic_score': float(combined_score)
                })
        
        results.sort(key=lambda x: x['semantic_score'], reverse=True)
        return results[:top_k]

if __name__ == "__main__":
    matcher = SemanticMatcher()
    
    waste_desc = "Spent pharmaceutical solvents with high organic content"
    waste_emb = matcher.encode_waste(waste_desc)
    
    mock_facility = {
        'name': 'Cement Plant',
        'demand_description': 'Alternative fuel with minimum 3500 kcal/kg',
        'demand_embedding': matcher.encode_waste('Alternative fuel with minimum 3500 kcal/kg')
    }
    
    results = matcher.find_semantic_matches(waste_emb, [mock_facility])
    print(f"Match score: {results[0]['semantic_score']:.2%}")
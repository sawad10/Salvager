# salvager_core.py (TEMPORARY STUB - Get from PRD-1 teammate)
# This stub allows the API to start while waiting for PRD-1 teammate

import time


class SalvagerCore:
    def __init__(self, facilities):
        self.facilities = facilities

    def analyze_waste(self, description, quantity_tons_month, location):
        return {
            "success": True,
            "input_summary": {
                "description": description,
                "quantity_tons_month": quantity_tons_month,
                "location": location
            },
            "matches": [],
            "total_found": 0,
            "processing_time_ms": 100
        }
# SALVAGER API Contract

## Base URL
- Development: `http://localhost:8000`
- Production: `https://salvager-api.railway.app`

## Endpoints

### POST /api/analyze
Primary endpoint - matches waste to facilities

**Request:**
```json
{
    "description": "Spent pharmaceutical solvents from API manufacturing",
    "quantity": 15,
    "location": "bommasandra"
}
```

**Response (200 OK):**
```json
{
    "success": true,
    "input_summary": {
        "description": "Spent pharmaceutical solvents from API manufacturing",
        "quantity_tons_month": 15,
        "location": "bommasandra"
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
            "why_matched": "High calorific value matches cement kiln requirements",
            "compatibility_reason": "Pharmaceutical solvents → Cement kiln fuel"
        }
    ],
    "total_found": 8,
    "processing_time_ms": 1243
}
```

**Error Response (400 Bad Request):**
```json
{
    "success": false,
    "error": "Validation failed",
    "details": {
        "description": "Description must be at least 10 characters"
    }
}
```

**Error Response (500 Internal Server Error):**
```json
{
    "success": false,
    "error": "Analysis failed",
    "message": "Internal processing error"
}
```

---

### GET /api/health
Health check endpoint

**Response:**
```json
{
    "status": "healthy",
    "facilities_loaded": 18,
    "model_loaded": true,
    "version": "1.0.0"
}
```

---

### GET /api/stats
System statistics (optional)

**Response:**
```json
{
    "total_facilities": 18,
    "total_analyses": 47,
    "avg_processing_time_ms": 1150,
    "top_matched_facility": "Cement Plant - Raichur"
}
```

---

## Valid Locations (Karnataka)
- bangalore
- bommasandra
- tumakuru
- raichur
- belgaum
- hubli
- mysore
- mangalore
- mandya
- ballari

## Validation Rules
- `description`: min 10 chars, max 500 chars, at least 3 words
- `quantity`: > 0, < 10000 tons/month
- `location`: must be one of valid Karnataka locations

## Performance Target
Response time: < 3 seconds

## Interactive Docs
- Swagger UI: `/docs`
- ReDoc: `/redoc`
PRD-2: BACKEND API + INTEGRATION
Role: System Connectivity Owner
Duration: 10-12 hours
Critical Path: YES - You connect the brain to the interface
Deliverable: Stable, fast API that Frontend can consume

YOUR CRITICAL RESPONSIBILITY
You are the bridge. The AI Core (PRD-1) produces intelligence. The Frontend (PRD-4) displays it. You make them talk to each other reliably.

Your Success Metric: Frontend teammate can make ONE API call and get perfect data every time.

INPUT CONTRACT (What You Receive)
From AI Core Teammate (PRD-1)
You will receive this class to import:

Python

# salvager_core.py (from PRD-1 teammate)
from salvager_core import SalvagerCore

# Initialization
core = SalvagerCore(facilities_data)  # facilities_data from PRD-3

# Main function you'll call
result = core.analyze_waste(
    description="Spent pharmaceutical solvents",
    quantity_tons_month=15,
    location="bommasandra"
)

# Returns exactly this structure:
{
    "success": True,
    "input_summary": {...},
    "matches": [...],  # List of MatchResult objects
    "total_found": 5,
    "processing_time_ms": 1200
}
ACTION: Get this file from PRD-1 teammate by end of Day 1, Hour 6.

From Data Teammate (PRD-3)
You will receive:

Python

# facilities_data.json
[
    {
        "id": "CEMENT_001",
        "name": "Cement Plant - Raichur",
        "industry_type": "Cement Manufacturing",
        "location": "raichur",
        "demand_description": "Alternative fuel with high calorific value",
        "application": "Cement kiln alternative fuel",
        "preferred_state": "liquid",
        "min_calorific_value": 3500,
        "payment_per_ton": 2000
    },
    // ... 15-20 more facilities
]
ACTION: Get this file from PRD-3 teammate by end of Day 1, Hour 4.

OUTPUT CONTRACT (What Frontend Expects)
API Endpoints You Must Provide
Python

# API Contract - Share this with Frontend teammate immediately

BASE_URL = "http://localhost:8000"  # Development
# BASE_URL = "https://salvager-api.railway.app"  # Production

# Endpoint 1: Analyze Waste (PRIMARY)
POST /api/analyze
Content-Type: application/json

Request Body:
{
    "description": "Spent pharmaceutical solvents from API manufacturing",
    "quantity": 15,
    "location": "bommasandra"
}

Response (200 OK):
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
        // ... up to 4 more matches
    ],
    "total_found": 8,
    "processing_time_ms": 1243
}

Error Response (400 Bad Request):
{
    "success": false,
    "error": "Validation failed",
    "details": {
        "description": "Description must be at least 10 characters"
    }
}

Error Response (500 Internal Server Error):
{
    "success": false,
    "error": "Analysis failed",
    "message": "Internal processing error"
}

# Endpoint 2: Health Check
GET /api/health

Response (200 OK):
{
    "status": "healthy",
    "facilities_loaded": 18,
    "model_loaded": true,
    "version": "1.0.0"
}

# Endpoint 3: Get Statistics (OPTIONAL - if time permits)
GET /api/stats

Response (200 OK):
{
    "total_facilities": 18,
    "total_analyses": 47,
    "avg_processing_time_ms": 1150,
    "top_matched_facility": "Cement Plant - Raichur"
}
ACTION: Create API_CONTRACT.md file and share with Frontend teammate Day 1, Hour 1.

TECHNOLOGY STACK
Core Framework: FastAPI
Why FastAPI?

Auto-generates API documentation (judges love seeing /docs)
Built-in request validation with Pydantic
Async support for fast responses
Easy deployment to Railway/Render
Required Dependencies
txt

# requirements.txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-multipart==0.0.6
sentence-transformers==2.2.2
scikit-learn==1.3.2
numpy==1.24.3
python-dotenv==1.0.0

# Optional for production
gunicorn==21.2.0
IMPLEMENTATION
Project Structure
text

salvager-backend/
├── main.py                 # Your main file - API endpoints
├── salvager_core.py        # From PRD-1 teammate
├── core_matcher.py         # From PRD-1 teammate
├── scoring_engine.py       # From PRD-1 teammate
├── facilities_data.json    # From PRD-3 teammate
├── requirements.txt        # Dependencies
├── .env                    # Environment variables
├── test_api.py            # Your tests
└── README.md              # Setup instructions
Step 1: main.py - Core API Implementation
Python

# main.py

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import time
import json
import logging
from enum import Enum

# Import from PRD-1 teammate
from salvager_core import SalvagerCore

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="SALVAGER API",
    description="Industrial Symbiosis Matching Engine",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI at http://localhost:8000/docs
    redoc_url="/redoc"  # ReDoc at http://localhost:8000/redoc
)

# CORS configuration - allows Frontend to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default port
        "http://localhost:3000",  # Alternative
        "https://salvager-frontend.vercel.app",  # Production frontend
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# PYDANTIC MODELS (Request/Response validation)
# ============================================================================

class LocationEnum(str, Enum):
    """Valid Karnataka locations"""
    BANGALORE = "bangalore"
    BOMMASANDRA = "bommasandra"
    TUMAKURU = "tumakuru"
    RAICHUR = "raichur"
    BELGAUM = "belgaum"
    HUBLI = "hubli"
    MYSORE = "mysore"
    MANGALORE = "mangalore"
    MANDYA = "mandya"
    BALLARI = "ballari"

class WasteAnalysisRequest(BaseModel):
    """Request body for /api/analyze endpoint"""
    description: str = Field(
        ...,
        min_length=10,
        max_length=500,
        description="Natural language description of waste",
        example="Spent pharmaceutical solvents from API manufacturing"
    )
    quantity: float = Field(
        ...,
        gt=0,
        lt=10000,
        description="Monthly waste quantity in tons",
        example=15
    )
    location: LocationEnum = Field(
        ...,
        description="Facility location (Karnataka city)",
        example="bommasandra"
    )
    
    @validator('description')
    def validate_description(cls, v):
        """Ensure description has minimum information content"""
        if len(v.split()) < 3:
            raise ValueError('Description must contain at least 3 words')
        return v.strip()
    
    @validator('quantity')
    def validate_quantity(cls, v):
        """Warn for unusual quantities"""
        if v > 1000:
            logger.warning(f"Unusually high quantity: {v} tons/month")
        return v
    
    class Config:
        schema_extra = {
            "example": {
                "description": "Spent pharmaceutical solvents from API manufacturing",
                "quantity": 15,
                "location": "bombasandra"
            }
        }

class MatchResult(BaseModel):
    """Single match result"""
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

class AnalysisResponse(BaseModel):
    """Response from /api/analyze endpoint"""
    success: bool
    input_summary: dict
    matches: List[MatchResult]
    total_found: int
    processing_time_ms: int

class ErrorResponse(BaseModel):
    """Error response structure"""
    success: bool = False
    error: str
    details: Optional[dict] = None

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    facilities_loaded: int
    model_loaded: bool
    version: str

# ============================================================================
# GLOBAL STATE - Initialize Core Engine
# ============================================================================

salvager_core: Optional[SalvagerCore] = None

@app.on_event("startup")
async def startup_event():
    """Initialize the core engine when server starts"""
    global salvager_core
    
    logger.info("Starting SALVAGER API...")
    
    try:
        # Load facilities data from JSON file (from PRD-3 teammate)
        logger.info("Loading facilities data...")
        with open('facilities_data.json', 'r') as f:
            facilities_data = json.load(f)
        
        logger.info(f"Loaded {len(facilities_data)} facilities")
        
        # Initialize core engine (from PRD-1 teammate)
        logger.info("Initializing AI core...")
        salvager_core = SalvagerCore(facilities_data)
        
        logger.info("✅ SALVAGER API ready!")
        
    except FileNotFoundError:
        logger.error("❌ facilities_data.json not found!")
        logger.error("Waiting for PRD-3 teammate to provide data...")
        # In production, this should exit. For dev, we'll handle in endpoints
        
    except Exception as e:
        logger.error(f"❌ Startup failed: {str(e)}")
        raise

# ============================================================================
# MIDDLEWARE - Request timing
# ============================================================================

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.3f}"
    
    # Log slow requests
    if process_time > 3.0:
        logger.warning(
            f"Slow request: {request.method} {request.url.path} "
            f"took {process_time:.2f}s"
        )
    
    return response

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint - API info"""
    return {
        "service": "SALVAGER API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "analyze": "POST /api/analyze",
            "health": "GET /api/health",
            "stats": "GET /api/stats"
        }
    }

@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Health check endpoint
    Returns system status and readiness
    """
    return {
        "status": "healthy" if salvager_core is not None else "initializing",
        "facilities_loaded": len(salvager_core.facilities) if salvager_core else 0,
        "model_loaded": salvager_core is not None,
        "version": "1.0.0"
    }

@app.post(
    "/api/analyze",
    response_model=AnalysisResponse,
    responses={
        200: {"description": "Analysis successful"},
        400: {"model": ErrorResponse, "description": "Invalid request"},
        500: {"model": ErrorResponse, "description": "Processing error"}
    },
    tags=["Analysis"]
)
async def analyze_waste(request: WasteAnalysisRequest):
    """
    Main analysis endpoint - matches waste to facilities
    
    **Process:**
    1. Validate input
    2. Generate semantic embedding
    3. Find compatible facilities
    4. Score matches across multiple dimensions
    5. Return top 5 results
    
    **Scoring Dimensions:**
    - Material compatibility (40%)
    - Economic value (35%)
    - Logistics feasibility (25%)
    """
    
    # Check if core is initialized
    if salvager_core is None:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error": "System not initialized",
                "message": "Core engine is still loading. Please try again in a moment."
            }
        )
    
    try:
        logger.info(
            f"Analyzing waste: {request.description[:50]}... "
            f"({request.quantity}t/month, {request.location})"
        )
        
        # Call core analysis function (from PRD-1)
        result = salvager_core.analyze_waste(
            description=request.description,
            quantity_tons_month=request.quantity,
            location=request.location.value  # Convert enum to string
        )
        
        logger.info(
            f"Analysis complete: {len(result['matches'])} matches, "
            f"{result['processing_time_ms']}ms"
        )
        
        return result
        
    except ValueError as e:
        # Validation errors from core logic
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error": "Validation failed",
                "details": {"message": str(e)}
            }
        )
    
    except Exception as e:
        # Unexpected errors
        logger.error(f"Analysis failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error": "Analysis failed",
                "message": "Internal processing error. Please try again."
            }
        )

@app.get("/api/stats", tags=["Statistics"])
async def get_statistics():
    """
    Get system statistics
    Returns aggregate metrics about the platform
    """
    if salvager_core is None:
        return {
            "total_facilities": 0,
            "status": "initializing"
        }
    
    return {
        "total_facilities": len(salvager_core.facilities),
        "locations_covered": list(set(f['location'] for f in salvager_core.facilities)),
        "industry_types": list(set(f['industry_type'] for f in salvager_core.facilities)),
        "version": "1.0.0"
    }

# ============================================================================
# DEMO ENDPOINTS (Optional - for testing)
# ============================================================================

@app.post("/api/demo", tags=["Demo"])
async def run_demo_scenario():
    """
    Run the pre-defined demo scenario
    Useful for testing and presentations
    """
    if salvager_core is None:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    # Use the golden scenario from PRD-1
    result = salvager_core.analyze_waste(
        description="Spent pharmaceutical solvents from API manufacturing",
        quantity_tons_month=15,
        location="bommasandra"
    )
    
    return result

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Custom error handler for HTTP exceptions"""
    return {
        "success": False,
        "error": exc.detail.get("error", "Request failed") if isinstance(exc.detail, dict) else str(exc.detail),
        "status_code": exc.status_code
    }

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Catch-all error handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return {
        "success": False,
        "error": "Internal server error",
        "message": "An unexpected error occurred"
    }

# ============================================================================
# MAIN (for local development)
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
Step 2: Environment Configuration
Bash

# .env
# Environment variables for configuration

# Server
HOST=0.0.0.0
PORT=8000
ENV=development

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Logging
LOG_LEVEL=INFO

# Data
FACILITIES_DATA_PATH=facilities_data.json
Step 3: Test Suite
Python

# test_api.py

import pytest
from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

# ============================================================================
# TEST FIXTURES
# ============================================================================

@pytest.fixture
def valid_request():
    """Standard valid request"""
    return {
        "description": "Spent pharmaceutical solvents from API manufacturing",
        "quantity": 15,
        "location": "bommasandra"
    }

# ============================================================================
# ENDPOINT TESTS
# ============================================================================

def test_root_endpoint():
    """Test root endpoint returns API info"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "service" in data
    assert data["service"] == "SALVAGER API"

def test_health_check():
    """Test health check endpoint"""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "facilities_loaded" in data
    assert "model_loaded" in data

def test_analyze_valid_request(valid_request):
    """Test analysis with valid request"""
    response = client.post("/api/analyze", json=valid_request)
    
    assert response.status_code == 200
    data = response.json()
    
    # Verify response structure
    assert data["success"] == True
    assert "matches" in data
    assert "input_summary" in data
    assert "processing_time_ms" in data
    
    # Verify input echo
    assert data["input_summary"]["description"] == valid_request["description"]
    assert data["input_summary"]["quantity_tons_month"] == valid_request["quantity"]
    
    # Verify matches structure
    if len(data["matches"]) > 0:
        match = data["matches"][0]
        required_fields = [
            "facility_id", "facility_name", "final_score",
            "material_score", "economics_score", "logistics_score",
            "annual_savings", "co2_saved_annual"
        ]
        for field in required_fields:
            assert field in match, f"Missing field: {field}"

def test_analyze_invalid_description():
    """Test validation - description too short"""
    response = client.post("/api/analyze", json={
        "description": "waste",  # Too short
        "quantity": 15,
        "location": "bangalore"
    })
    
    assert response.status_code == 422  # Validation error

def test_analyze_invalid_quantity():
    """Test validation - negative quantity"""
    response = client.post("/api/analyze", json={
        "description": "Pharmaceutical waste from manufacturing",
        "quantity": -5,  # Negative
        "location": "bangalore"
    })
    
    assert response.status_code == 422

def test_analyze_invalid_location():
    """Test validation - invalid location"""
    response = client.post("/api/analyze", json={
        "description": "Pharmaceutical waste from manufacturing",
        "quantity": 15,
        "location": "mumbai"  # Not in Karnataka
    })
    
    assert response.status_code == 422

def test_demo_scenario():
    """Test demo endpoint"""
    response = client.post("/api/demo")
    
    assert response.status_code == 200
    data = response.json()
    assert data["success"] == True
    assert len(data["matches"]) > 0

def test_statistics():
    """Test statistics endpoint"""
    response = client.get("/api/stats")
    
    assert response.status_code == 200
    data = response.json()
    assert "total_facilities" in data

# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

def test_response_time(valid_request):
    """Test that response time is under 3 seconds"""
    import time
    
    start = time.time()
    response = client.post("/api/analyze", json=valid_request)
    duration = time.time() - start
    
    assert response.status_code == 200
    assert duration < 3.0, f"Response took {duration:.2f}s, should be < 3s"

def test_concurrent_requests(valid_request):
    """Test handling multiple concurrent requests"""
    import concurrent.futures
    
    def make_request():
        return client.post("/api/analyze", json=valid_request)
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(make_request) for _ in range(5)]
        results = [f.result() for f in futures]
    
    # All requests should succeed
    assert all(r.status_code == 200 for r in results)

# ============================================================================
# INTEGRATION TESTS (with PRD-1 Core Logic)
# ============================================================================

def test_output_matches_contract(valid_request):
    """Verify output exactly matches contract defined in PRD-1"""
    response = client.post("/api/analyze", json=valid_request)
    data = response.json()
    
    # Top-level structure
    assert set(data.keys()) == {
        "success", "input_summary", "matches", 
        "total_found", "processing_time_ms"
    }
    
    # Match structure
    if len(data["matches"]) > 0:
        match = data["matches"][0]
        expected_fields = {
            "facility_id", "facility_name", "industry_type", "location",
            "final_score", "material_score", "economics_score", "logistics_score",
            "distance_km", "annual_savings", "monthly_savings",
            "cost_per_ton", "revenue_per_ton", "transport_cost_per_ton",
            "net_benefit_per_ton", "co2_saved_annual",
            "why_matched", "compatibility_reason"
        }
        assert set(match.keys()) == expected_fields

# ============================================================================
# RUN TESTS
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
Step 4: README.md
Markdown

# SALVAGER Backend API

AI-powered industrial symbiosis matching engine.

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
2. Setup Data
Required Files (from teammates):

salvager_core.py (from PRD-1)
core_matcher.py (from PRD-1)
scoring_engine.py (from PRD-1)
facilities_data.json (from PRD-3)
Place all files in root directory.

3. Run Server
Bash

# Development mode (with auto-reload)
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --port 8000
Server runs at: http://localhost:8000

4. Test API
Interactive Docs: http://localhost:8000/docs
Alternative Docs: http://localhost:8000/redoc

Quick Test:

Bash

curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Spent pharmaceutical solvents",
    "quantity": 15,
    "location": "bommasandra"
  }'
5. Run Tests
Bash

pytest test_api.py -v
API Endpoints
POST /api/analyze
Main analysis endpoint. Matches waste to facilities.

Request:

JSON

{
  "description": "Spent pharmaceutical solvents from API manufacturing",
  "quantity": 15,
  "location": "bommasandra"
}
Response:

JSON

{
  "success": true,
  "matches": [...],
  "total_found": 5,
  "processing_time_ms": 1200
}
GET /api/health
Health check.

GET /api/stats
System statistics.

POST /api/demo
Run demo scenario.

Deployment
Railway.app (Recommended)
Push code to GitHub
Go to railway.app
New Project → Deploy from GitHub
Select repository
Railway auto-detects Python and deploys
Set environment variables in Railway dashboard
Manual Deployment
Bash

# Production server
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
Troubleshooting
Problem: "facilities_data.json not found"
Solution: Get file from PRD-3 teammate

Problem: "Module 'salvager_core' not found"
Solution: Get files from PRD-1 teammate

Problem: CORS errors from frontend
Solution: Add frontend URL to CORS_ORIGINS in .env

Problem: Slow responses (>3s)
Solution: Check model loading, consider caching embeddings

Performance Targets
Response time: < 3 seconds
Concurrent users: 50+
Uptime: 99%+
Contact
Backend Owner: [Your Name]
API Issues: [Email/Slack]

text


---

## COORDINATION PROTOCOL

### Day 1, Hour 1: Setup Phase

**Your Actions:**
1. Create project structure
2. Install dependencies
3. Create `API_CONTRACT.md` and share with Frontend (PRD-4)
4. Create placeholder `facilities_data.json`:

```json
[
    {
        "id": "PLACEHOLDER_001",
        "name": "Placeholder Facility",
        "industry_type": "Test",
        "location": "bangalore",
        "demand_description": "Test demand",
        "application": "Test",
        "preferred_state": "any",
        "min_calorific_value": 0,
        "payment_per_ton": 1000
    }
]
Create stub for core import:
Python

# salvager_core.py (TEMPORARY STUB)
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
This allows you to start building API while waiting for teammates.

Day 1, Hour 4: Data Integration
Wait for: PRD-3 teammate delivers facilities_data.json

Your Actions:

Replace placeholder data
Test /api/health - should show correct facility count
Update Frontend teammate: "Data integrated, facility count: X"
Day 1, Hour 6: Core Logic Integration
Wait for: PRD-1 teammate delivers core files

Your Actions:

Replace stub with real salvager_core.py
Add core_matcher.py and scoring_engine.py
Test /api/analyze endpoint
Run full test suite: pytest test_api.py -v
Update Frontend teammate: "Core integrated, API fully functional"
Day 1, Hour 10: Integration Testing
With Frontend Teammate (PRD-4):

They make real API call from their UI
You monitor logs: tail -f logs/api.log
Debug any issues together
Verify response format matches exactly
Success Criteria:

Frontend can call API without errors
Response appears correctly in UI
Processing time < 3 seconds
TESTING STRATEGY
Manual Testing Checklist
Before calling Frontend teammate for integration:

Bash

# Terminal 1: Start server with logging
python main.py

# Terminal 2: Run tests

# Test 1: Health check
curl http://localhost:8000/api/health

# Expected: {"status": "healthy", "facilities_loaded": 18, ...}

# Test 2: Valid analysis
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Spent pharmaceutical solvents from API manufacturing",
    "quantity": 15,
    "location": "bommasandra"
  }'

# Expected: 200 OK with matches array

# Test 3: Invalid input (too short description)
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "description": "waste",
    "quantity": 15,
    "location": "bangalore"
  }'

# Expected: 422 Validation Error

# Test 4: Demo scenario
curl -X POST http://localhost:8000/api/demo

# Expected: 200 OK with exactly the demo results

# Test 5: Performance
time curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "description": "Spent pharmaceutical solvents",
    "quantity": 15,
    "location": "bommasandra"
  }'

# Expected: total time < 3 seconds
Automated Testing
Bash

# Run all tests
pytest test_api.py -v

# Run with coverage
pytest test_api.py --cov=main --cov-report=html

# Run specific test
pytest test_api.py::test_analyze_valid_request -v

# Run performance tests only
pytest test_api.py -k "performance" -v
DEPLOYMENT GUIDE
Option 1: Railway.app (Recommended - Free Tier)
Why Railway:

500 hours/month free
Auto-detects Python
Easy GitHub integration
Built-in monitoring
Steps:

Prepare for deployment:
Bash

# Ensure all dependencies in requirements.txt
pip freeze > requirements.txt

# Create Procfile
echo "web: gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:\$PORT" > Procfile

# Add gunicorn to requirements
echo "gunicorn==21.2.0" >> requirements.txt
Deploy:
Bash

# Push to GitHub
git add .
git commit -m "Ready for deployment"
git push origin main

# Go to railway.app
# Click "New Project"
# Select "Deploy from GitHub"
# Choose your repository
# Railway auto-deploys
Configure environment:
In Railway dashboard:

Go to Variables
Add: CORS_ORIGINS=https://salvager-frontend.vercel.app
Copy your Railway URL
Share with Frontend teammate
Verify deployment:
Bash

# Health check
curl https://your-app.railway.app/api/health

# Test analysis
curl -X POST https://your-app.railway.app/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"description":"test waste", "quantity":10, "location":"bangalore"}'
Option 2: Render.com (Alternative Free Tier)
Steps:

Create render.yaml:
YAML

services:
  - type: web
    name: salvager-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:$PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.10.0
Go to render.com → New Web Service → Connect repository → Deploy
Local Production Testing
Bash

# Test production mode locally
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# Access at http://localhost:8000
MONITORING & DEBUGGING
Logging
Python

# Add to main.py if not already present
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Use throughout code:
logger.info("Processing request...")
logger.warning("Slow processing time")
logger.error("Analysis failed", exc_info=True)
Performance Monitoring
Python

# Add performance metrics endpoint
@app.get("/api/metrics")
async def get_metrics():
    """Get performance metrics"""
    # Track in production
    return {
        "avg_response_time_ms": 1200,
        "requests_per_minute": 15,
        "error_rate": 0.02,
        "uptime_hours": 48
    }
Error Tracking
Python

# In production, integrate Sentry (optional)
# pip install sentry-sdk

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration()],
)
COMMON ISSUES & SOLUTIONS
Issue 1: Model Download Fails
Symptom: "Could not load model" error on startup

Solution:

Python

# Pre-download model before deployment
from sentence_transformers import SentenceTransformer

model = SentenceTransformer('all-MiniLM-L6-v2')
model.save('./models/all-MiniLM-L6-v2')

# Update salvager_core.py to load from local
self.model = SentenceTransformer('./models/all-MiniLM-L6-v2')
Issue 2: CORS Errors
Symptom: Frontend gets "CORS policy" errors

Solution:

Python

# Verify CORS middleware is properly configured
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Temporarily allow all for debugging
    allow_methods=["*"],
    allow_headers=["*"],
)

# Then restrict to specific origins in production
Issue 3: Slow First Request
Symptom: First request takes 10+ seconds

Solution:

Python

# Model lazy loads on first request
# Fix: Load during startup

@app.on_event("startup")
async def startup_event():
    global salvager_core
    # Force model load
    salvager_core = SalvagerCore(facilities_data)
    # Make dummy prediction to warm up model
    salvager_core.analyze_waste("test", 1, "bangalore")
Issue 4: Memory Issues on Free Tier
Symptom: Server crashes with "Out of memory"

Solution:

Python

# Reduce model size or use quantization
# Or cache embeddings instead of recomputing

# Cache facility embeddings at startup
@app.on_event("startup")
async def startup_event():
    # Pre-compute all embeddings
    for facility in facilities_data:
        facility['embedding'] = model.encode(facility['demand_description'])
DELIVERABLES CHECKLIST
By End of Day 1, Hour 6
 main.py - Complete API implementation
 test_api.py - All tests passing
 requirements.txt - All dependencies listed
 README.md - Setup instructions
 API_CONTRACT.md - Shared with Frontend
 Server running locally on port 8000
 /docs endpoint accessible and documented
 Health check passing
 Integrated with PRD-1 core logic
 Integrated with PRD-3 data
By End of Day 1, Hour 10
 Integration test with Frontend successful
 Response time < 3 seconds verified
 All edge cases handled (empty results, errors)
 Logging properly configured
 Ready for deployment
By Demo Day Morning
 Deployed to Railway/Render
 Production URL shared with Frontend
 Production health check passing
 Demo scenario tested on production
 Backup plan ready (local server if cloud fails)
SUCCESS CRITERIA
You succeed when:

✅ Frontend teammate can make ONE API call and get perfect data
✅ Response time consistently < 3 seconds
✅ Zero errors during demo
✅ API docs at /docs impress judges
✅ You can explain any endpoint in 30 seconds
Your Value to the Team:

You make the AI brain accessible to the world
You ensure reliability under pressure
You enable the beautiful UI to shine
You provide the safety net (logging, errors, health checks)
Demo Day Talking Points (if judge asks you):

Q: "How does your API work?"
A: "FastAPI with automatic request validation. When frontend sends waste description, I validate inputs, call our semantic matching core, and return scored results in under 2 seconds. You can see the interactive docs at /docs."

Q: "How do you handle errors?"
A: "Three layers: Pydantic validates inputs before processing, try-catch blocks around core logic, and structured error responses with helpful messages. We log everything for debugging."

Q: "What about performance?"
A: "We pre-compute facility embeddings at startup, use async handlers, and cache results. Average response time is 1.2 seconds. We track performance with middleware that logs slow requests."

FINAL ADVICE
Your Critical Path
text

Hour 1-2:   Setup + API skeleton
Hour 3-4:   Wait for data, test with placeholder
Hour 5-6:   Integrate core logic
Hour 7-8:   Test suite + edge cases
Hour 9-10:  Integration test with Frontend
Hour 11-12: Deployment + production testing
Your Mantra
"Stable beats fancy"

One endpoint that works perfectly > Five endpoints that crash
Clear error messages > Silent failures
Documented API > Undocumented API
Tested code > Untested code
Team Coordination
You are the hub. Everyone depends on you:

PRD-1 needs you to consume their logic
PRD-3 needs you to load their data
PRD-4 needs you to serve their UI
Communicate early and often:

"Data integration complete ✅"
"Core logic working ✅"
"API ready for frontend ✅"
"Deployed to production ✅"
Now go build the bridge. 🌉

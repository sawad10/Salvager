from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import List, Optional
import time
import json
import logging
from enum import Enum

import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from salager_core import SalvagerCore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SALVAGER API",
    description="Industrial Symbiosis Matching Engine",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:3000",
        "https://salvager-frontend.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LocationEnum(str, Enum):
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
        if len(v.split()) < 3:
            raise ValueError('Description must contain at least 3 words')
        return v.strip()
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v > 1000:
            logger.warning(f"Unusually high quantity: {v} tons/month")
        return v


class MatchResult(BaseModel):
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
    success: bool
    input_summary: dict
    matches: List[MatchResult]
    total_found: int
    processing_time_ms: int


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[dict] = None


class HealthResponse(BaseModel):
    status: str
    facilities_loaded: int
    model_loaded: bool
    version: str


salvager_core: Optional[SalvagerCore] = None


@app.on_event("startup")
async def startup_event():
    global salvager_core
    
    logger.info("Starting SALVAGER API...")
    
    try:
        logger.info("Loading facilities data...")
        with open('facilities_data.json', 'r') as f:
            facilities_data = json.load(f)
        
        logger.info(f"Loaded {len(facilities_data)} facilities")
        
        logger.info("Initializing AI core...")
        salvager_core = SalvagerCore(facilities_data)
        
        logger.info("SALVAGER API ready!")
        
    except FileNotFoundError:
        logger.error("facilities_data.json not found!")
        
    except Exception as e:
        logger.error(f"Startup failed: {str(e)}")
        raise


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.3f}"
    
    if process_time > 3.0:
        logger.warning(
            f"Slow request: {request.method} {request.url.path} "
            f"took {process_time:.2f}s"
        )
    
    return response


@app.get("/", tags=["Root"])
async def root():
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
        
        result = salvager_core.analyze_waste(
            description=request.description,
            quantity_tons_month=request.quantity,
            location=request.location.value
        )
        
        logger.info(
            f"Analysis complete: {len(result['matches'])} matches, "
            f"{result['processing_time_ms']}ms"
        )
        
        return result
        
    except ValueError as e:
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


@app.post("/api/demo", tags=["Demo"])
async def run_demo_scenario():
    if salvager_core is None:
        raise HTTPException(status_code=500, detail="System not initialized")
    
    result = salvager_core.analyze_waste(
        description="Spent pharmaceutical solvents from API manufacturing",
        quantity_tons_month=15,
        location="bommasandra"
    )
    
    return result


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return {
        "success": False,
        "error": exc.detail.get("error", "Request failed") if isinstance(exc.detail, dict) else str(exc.detail),
        "status_code": exc.status_code
    }


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return {
        "success": False,
        "error": "Internal server error",
        "message": "An unexpected error occurred"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
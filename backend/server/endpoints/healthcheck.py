"""
Health Check Endpoint
GET /health - System health status
"""
from fastapi import APIRouter
from datetime import datetime
import sys
from pathlib import Path

project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Check if models are loaded
        from utils.performance_optimizer import get_optimizer
        optimizer = get_optimizer()
        
        # Check providers
        providers_status = {}
        try:
            from ai.providers import CourseraProvider, UdemyProvider
            providers_status["coursera"] = "available"
            providers_status["udemy"] = "available"
        except:
            providers_status["providers"] = "not_loaded"
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "services": {
                "api": "operational",
                "models": "loaded" if optimizer else "not_loaded",
                "providers": providers_status,
                "pdf_generation": "available"
            }
        }
    except Exception as e:
        return {
            "status": "degraded",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }



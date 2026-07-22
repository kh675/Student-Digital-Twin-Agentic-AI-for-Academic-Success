"""
FastAPI Main Application
Production-ready web service for Digital Twin AI Platform
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from pathlib import Path
import sys
import os

# Add project root to path
project_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project_root))

# Import endpoints
from backend.server.endpoints import recommend, pdf, healthcheck

# Initialize FastAPI app
app = FastAPI(
    title="Digital Twin AI Platform API",
    description="Enterprise-grade career guidance and skill development platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.environ.get(
            "ALLOWED_ORIGINS",
            "http://localhost:5000,http://127.0.0.1:5000,http://localhost:8000,http://127.0.0.1:8000",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(recommend.router, prefix="/api/v1", tags=["Recommendations"])
app.include_router(pdf.router, prefix="/api/v1", tags=["PDF Generation"])
app.include_router(healthcheck.router, prefix="/api/v1", tags=["Health"])

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Digital Twin AI Platform API",
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs"
    }

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error", "detail": str(exc)}
    )

if __name__ == "__main__":
    uvicorn.run(
        "backend.server.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )



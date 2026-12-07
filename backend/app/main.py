
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import Base, engine
from app.models import (
    User,
    ImageAnalysis,
    VideoAnalysis,
    DetectedObject,
    TrackingRecord
)

from app.routes import (
    image_router,
    video_router,
    analytics_router
)


app = FastAPI(
    title="VISIONFORGE AI",
    description=(
        "Computer Vision Intelligence Studio "
        "for image detection, video tracking "
        "and advanced visual analytics."
    ),
    version="1.0.0"
)


# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Database Initialization
@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)
    print("VISIONFORGE AI backend started.")
    print("PostgreSQL database connected.")


# Root Endpoint
@app.get("/")
def root():
    return {
        "application": "VISIONFORGE AI",
        "version": "1.0.0",
        "status": "running",
        "message": "Computer Vision Intelligence Studio"
    }


# Health Check
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "configured",
        "image_detection": "available",
        "video_tracking": "available",
        "advanced_analytics": "available"
    }


# Register API Routers
app.include_router(image_router)
app.include_router(video_router)
app.include_router(analytics_router)


print("VISIONFORGE AI APPLICATION LOADED")

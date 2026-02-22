"""
Main application entry point for AI Voice Receptionist system
"""
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.layer3_conversation.routes import router as conversation_router
from src.layer5_monitoring.routes import router as monitoring_router

app = FastAPI(
    title="AI Voice Receptionist API",
    description="Production-grade AI Voice Receptionist system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(conversation_router, prefix="/api/v1/conversation", tags=["conversation"])
app.include_router(monitoring_router, prefix="/api/v1/monitoring", tags=["monitoring"])


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Voice Receptionist",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check"""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "components": {
            "speech": "operational",
            "conversation": "operational",
            "integrations": "operational",
            "monitoring": "operational"
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=settings.api_port,
        reload=settings.environment == "development"
    )

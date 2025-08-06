"""
InsureBuddy Backend API
A FastAPI application for insurance document processing and query handling
"""

import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Import configuration and routes
from config import get_cors_origins, get_app_config
from routes.health_routes import router as health_router
from routes.auth_routes import router as auth_router
from routes.document_routes import router as document_router
from routes.query_routes import router as query_router
from routes.user_routes import router as user_router
from routes.dashboard_routes import router as dashboard_router
from routes.test_routes import router as test_router

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="InsureBuddy API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router, tags=["Health"])
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(document_router, tags=["Documents"])
app.include_router(query_router, tags=["Queries"])
app.include_router(user_router, tags=["User Profile"])
app.include_router(dashboard_router, tags=["Dashboard"])
app.include_router(test_router, tags=["Test"])

if __name__ == "__main__":
    import uvicorn
    config = get_app_config()
    uvicorn.run(app, host=config["host"], port=config["port"])



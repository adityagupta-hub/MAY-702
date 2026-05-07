import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import Base, engine
from app.routers import (
    auth_router, users_router, trains_router, bookings_router,
    payments_router, coupons_router, pnr_router
)
from app.routers.admin import router as admin_router

# Configure logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.PROJECT_VERSION,
    description="Railway Ticket Booking System - RailYatriX",
    debug=settings.DEBUG  # SECURITY ISSUE: Debug mode enabled in production
)

# SECURITY ISSUE: Overly permissive CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,  # ["*"] - allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Custom middleware for error handling
@app.middleware("http")
async def error_handling_middleware(request: Request, call_next):
    """Handle errors and expose stack traces - SECURITY ISSUE: Exposing internal errors"""
    try:
        response = await call_next(request)
        return response
    except Exception as e:
        # SECURITY ISSUE: Exposing full exception details
        logger.error(f"Request failed: {request.url.path} - {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": str(e),  # SECURITY ISSUE: Exposing exception message
                "error_type": type(e).__name__,  # SECURITY ISSUE: Exposing error type
                "request_path": str(request.url.path),
                "timestamp": str(__import__('datetime').datetime.utcnow())
            }
        )


# Request logging middleware - SECURITY ISSUE: Logging all requests including sensitive data
@app.middleware("http")
async def log_requests_middleware(request: Request, call_next):
    """Log all HTTP requests"""
    logger.debug(f"{request.method} {request.url.path}")
    if request.method == "POST" or request.method == "PUT":
        # SECURITY ISSUE: Potentially logging sensitive data
        body = await request.body()
        if body:
            logger.debug(f"Request body: {body[:200]}")  # SECURITY ISSUE: Logging sensitive data
    
    response = await call_next(request)
    return response


# Include routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(trains_router)
app.include_router(bookings_router)
app.include_router(payments_router)
app.include_router(coupons_router)
app.include_router(pnr_router)
app.include_router(admin_router)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - health check"""
    return {
        "message": "Welcome to RailYatriX API",
        "version": settings.PROJECT_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT,
        "debug_mode": settings.DEBUG  # SECURITY ISSUE: Exposing debug mode
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": str(__import__('datetime').datetime.utcnow())}


@app.get("/api/docs", tags=["Documentation"])
async def api_docs():
    """API documentation endpoint"""
    return {
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "openapi_url": "/openapi.json"
    }


# Global exception handler - SECURITY ISSUE: Exposing detailed errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error_id": __import__('uuid').uuid4().hex,
            "path": request.url.path
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,  # SECURITY ISSUE: Auto-reload in development
        log_level=settings.LOG_LEVEL.lower()
    )

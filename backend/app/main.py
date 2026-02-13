from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
import validators
import logging
import os
import sys

from . import models, schemas, utils
from .database import engine, get_db

# ===== LOGGING CONFIGURATION =====
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL, logging.INFO),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

# ===== APPLICATION CONFIGURATION =====
BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
ALLOWED_ORIGINS_STR = os.getenv("ALLOWED_ORIGINS", "*")
ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS_STR.split(",")]

logger.info(f"Starting URL Shortener API - Environment: {ENVIRONMENT}")
logger.info(f"Base URL: {BASE_URL} | Allowed Origins: {ALLOWED_ORIGINS}")

# ===== DATABASE INITIALIZATION =====
try:
    logger.info("Creating database tables...")
    models.Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")
except Exception as e:
    logger.error(f"Failed to create database tables: {str(e)}", exc_info=True)
    raise

# ===== FASTAPI APPLICATION SETUP =====
app = FastAPI(
    title="URL Shortener API",
    description="A simple and secure URL shortening service",
    version="1.0.0",
    docs_url="/api/docs" if ENVIRONMENT == "development" else None,
    redoc_url="/api/redoc" if ENVIRONMENT == "development" else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

logger.info("CORS middleware configured - Application initialized")


# ===== API ENDPOINTS =====

@app.get("/", tags=["Health"])
def health_check():
    """Health check endpoint."""
    logger.debug("Health check endpoint called")
    return {
        "message": "URL Shortener API",
        "status": "active",
        "version": "1.0.0",
        "environment": ENVIRONMENT
    }


@app.post("/api/v1/shorten", response_model=schemas.URLResponse, tags=["URL Operations"])
def shorten_url(url: schemas.URLCreate, db: Session = Depends(get_db)):
    """
    Create a shortened URL from a long URL.
    
    - **target_url**: The long URL to shorten
    
    Returns the shortened URL and a secret key for statistics.
    """
    logger.info(f"Shorten request - URL: {str(url.target_url)[:60]}...")
    
    try:
        # Validate URL format
        if not validators.url(str(url.target_url)):
            logger.warning(f"Invalid URL format: {url.target_url}")
            raise HTTPException(
                status_code=400,
                detail="Invalid URL format. Please provide a valid HTTP/HTTPS URL."
            )
        
        # Check URL length
        if len(str(url.target_url)) > 2048:
            logger.warning(f"URL too long: {len(str(url.target_url))} characters")
            raise HTTPException(
                status_code=400,
                detail="URL is too long (max 2048 characters)"
            )
        
        # Create shortened URL
        result = utils.create_short_url(db, url, BASE_URL)
        logger.info(f"URL shortened successfully - Short key: {result.short_url}")
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error shortening URL: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to shorten URL. Please try again later."
        )


@app.get("/{short_key:path}", tags=["URL Operations"])
def redirect_to_url(short_key: str, db: Session = Depends(get_db)):
    """
    Redirect to the original long URL using a short key.
    
    - **short_key**: The shortened URL key
    """
    logger.debug(f"Redirect request - Short key: {short_key}")
    
    try:
        db_url = utils.get_url_by_key(db, short_key)
        if not db_url:
            logger.warning(f"Redirect with non-existent short_key: {short_key}")
            raise HTTPException(
                status_code=404,
                detail=f"Shortened URL '{short_key}' not found"
            )
        
        logger.info(f"Redirect success - Short key: {short_key} -> {db_url.target_url}")
        return RedirectResponse(url=db_url.target_url, status_code=301)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing redirect: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to process redirect. Please try again later."
        )


logger.info("Application startup complete")

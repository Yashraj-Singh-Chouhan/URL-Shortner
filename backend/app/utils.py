import secrets
import string
import logging
from sqlalchemy.orm import Session
from . import models, schemas

logger = logging.getLogger(__name__)

def generate_key(length: int = 6) -> str:
    """
    Generate a cryptographically secure random key.
    
    Args:
        length: Length of the key to generate (default: 6)
    
    Returns:
        A random alphanumeric key
    """
    chars = string.ascii_letters + string.digits
    key = ''.join(secrets.choice(chars) for _ in range(length))
    logger.debug(f"Generated key of length {length}")
    return key


def create_short_url(db: Session, url: schemas.URLCreate, base_url: str) -> schemas.URLResponse:
    """
    Create a shortened URL with unique short_key.
    
    If the target URL already exists, reuse the existing short_key.
    
    Args:
        db: Database session
        url: URLCreate schema with target_url
        base_url: Base URL for constructing shortened links
    
    Returns:
        URLResponse with short_url
    """
    logger.info(f"Creating shortened URL for: {str(url.target_url)[:60]}...")
    
    try:
        # Check if URL already exists
        existing_url = db.query(models.URL).filter(models.URL.target_url == str(url.target_url)).first()
        if existing_url:
            logger.info(f"URL already shortened - Reusing short_key: {existing_url.short_key}")
            short_url = f"{base_url}/{existing_url.short_key}"
            return schemas.URLResponse(short_url=short_url)
        
        # Generate new short key
        short_key = generate_key()
        
        # Ensure uniqueness of short_key (retry up to 10 times)
        max_retries = 10
        for attempt in range(max_retries):
            if not db.query(models.URL).filter(models.URL.short_key == short_key).first():
                logger.debug(f"Generated unique short_key: {short_key}")
                break
            logger.debug(f"Collision detected, retrying... (attempt {attempt + 1}/{max_retries})")
            short_key = generate_key()
        else:
            logger.error("Failed to generate unique short key after max retries")
            raise Exception("Failed to generate unique short key")
        
        # Create URL record
        db_url = models.URL(
            target_url=str(url.target_url),
            short_key=short_key,
        )
        db.add(db_url)
        db.commit()
        db.refresh(db_url)
        
        short_url = f"{base_url}/{short_key}"
        logger.info(f"URL successfully shortened - Short URL: {short_url}")
        
        return schemas.URLResponse(short_url=short_url)
        
    except Exception as e:
        logger.error(f"Error creating short URL: {str(e)}", exc_info=True)
        db.rollback()
        raise


def get_url_by_key(db: Session, short_key: str) -> models.URL | None:
    """
    Retrieve a URL by its short key.
    
    Args:
        db: Database session
        short_key: The shortened URL key
    
    Returns:
        URL model if found, None otherwise
    """
    try:
        db_url = db.query(models.URL).filter(models.URL.short_key == short_key).first()
        if db_url:
            logger.debug(f"URL found for short_key: {short_key}")
        else:
            logger.debug(f"URL not found for short_key: {short_key}")
        return db_url
    except Exception as e:
        logger.error(f"Error retrieving URL by key: {str(e)}", exc_info=True)
        raise




"""
Configuration settings for the SQE Question Bank backend
"""

import os
from pathlib import Path


# Database configuration
DB_PATH = os.getenv("SQE_DB_PATH", None)  # Use smart detection if not set
DB_TIMEOUT = int(os.getenv("SQE_DB_TIMEOUT", "10"))

# PDF extraction configuration
PDF_OCR_DPI = int(os.getenv("SQE_OCR_DPI", "150"))
PDF_BATCH_SIZE = int(os.getenv("SQE_BATCH_SIZE", "20"))

# Deduplication configuration
DEDUP_THRESHOLD = float(os.getenv("SQE_DEDUP_THRESHOLD", "0.90"))
DEDUP_EXPLANATION_THRESHOLD = float(os.getenv("SQE_DEDUP_EXPLANATION_THRESHOLD", "0.95"))
DEDUP_QUESTION_THRESHOLD = float(os.getenv("SQE_DEDUP_QUESTION_THRESHOLD", "0.70"))

# API configuration
API_HOST = os.getenv("SQE_API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("SQE_API_PORT", "8000"))
API_WORKERS = int(os.getenv("SQE_API_WORKERS", "4"))

# Frontend configuration
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
FRONTEND_DIST = FRONTEND_DIR / "dist"

# Logging configuration
LOG_LEVEL = os.getenv("SQE_LOG_LEVEL", "INFO")

# SM-2 Configuration
SM2_MIN_EASE_FACTOR = float(os.getenv("SQE_SM2_MIN_EF", "1.3"))
SM2_INITIAL_EASE_FACTOR = float(os.getenv("SQE_SM2_INITIAL_EF", "2.5"))

# Analytics configuration
WEAK_TOPIC_THRESHOLD = float(os.getenv("SQE_WEAK_THRESHOLD", "0.70"))
DAILY_PROGRESS_DAYS = int(os.getenv("SQE_PROGRESS_DAYS", "30"))
REVIEW_FORECAST_DAYS = int(os.getenv("SQE_FORECAST_DAYS", "7"))

# Feature flags
ENABLE_PDF_IMPORT = os.getenv("SQE_ENABLE_PDF_IMPORT", "true").lower() == "true"
ENABLE_JSON_IMPORT = os.getenv("SQE_ENABLE_JSON_IMPORT", "true").lower() == "true"
ENABLE_EXPORT = os.getenv("SQE_ENABLE_EXPORT", "true").lower() == "true"
ENABLE_RESET = os.getenv("SQE_ENABLE_RESET", "false").lower() == "true"  # Dangerous!

# CORS configuration
CORS_ORIGINS = os.getenv("SQE_CORS_ORIGINS", "*").split(",")
CORS_ALLOW_CREDENTIALS = os.getenv("SQE_CORS_CREDENTIALS", "true").lower() == "true"
CORS_ALLOW_METHODS = ["*"]
CORS_ALLOW_HEADERS = ["*"]


def get_config_summary() -> str:
    """Get a summary of current configuration"""
    return f"""
SQE Backend Configuration:
- Database timeout: {DB_TIMEOUT}s
- PDF OCR DPI: {PDF_OCR_DPI}
- Batch size: {PDF_BATCH_SIZE}
- Dedup threshold: {DEDUP_THRESHOLD}
- API: {API_HOST}:{API_PORT} ({API_WORKERS} workers)
- Log level: {LOG_LEVEL}
- Weak topic threshold: {WEAK_TOPIC_THRESHOLD}
- Features: PDF={ENABLE_PDF_IMPORT}, JSON={ENABLE_JSON_IMPORT}, Export={ENABLE_EXPORT}
"""

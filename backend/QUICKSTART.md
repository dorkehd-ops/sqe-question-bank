# Quick Start Guide - SQE Backend

Get the backend up and running in 5 minutes.

## Installation

### 1. Install Python Dependencies

```bash
cd /sessions/charming-zen-heisenberg/sqe-app/backend
pip install -r requirements.txt
```

### 2. Install Tesseract (for PDF extraction)

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from https://github.com/UB-Mannheim/tesseract/wiki

## Running the Server

### Development Mode (with auto-reload)

```bash
cd /sessions/charming-zen-heisenberg/sqe-app/backend
python -m uvicorn main:app --reload
```

Server will be available at: `http://localhost:8000`

API documentation: `http://localhost:8000/docs`

### Production Mode (with multiple workers)

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## Loading Sample Data

```bash
python sample_data.py
```

This populates the database with 8 sample SQE-style questions for testing.

## Testing the API

### Get Dashboard

```bash
curl http://localhost:8000/api/dashboard
```

### Create a Question

```bash
curl -X POST http://localhost:8000/api/questions \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the duty of care in negligence?",
    "options": [
      "A. To avoid all possible harm",
      "B. To act as a reasonable person in the circumstances",
      "C. To provide insurance coverage",
      "D. To warn of every possible risk"
    ],
    "correct_answer": "B",
    "explanation": "The duty of care requires acting as a reasonable person would in similar circumstances.",
    "tags": ["tort-law", "negligence"],
    "difficulty": "medium"
  }'
```

### Get Questions Due for Review

```bash
curl "http://localhost:8000/api/questions?mode=due&limit=10"
```

### Submit a Review

```bash
curl -X POST http://localhost:8000/api/questions/1/review \
  -H "Content-Type: application/json" \
  -d '{
    "quality": 4,
    "selected_answer": "B"
  }'
```

### Get All Tags

```bash
curl http://localhost:8000/api/tags
```

### Export Questions

```bash
curl http://localhost:8000/api/export > questions_backup.json
```

## Database

The backend automatically creates a SQLite database:

- **Development**: `./data/questions.db`
- **Fallback**: `~/sqe-data/questions.db`

To reset the database, delete the file and restart the server.

## Interactive API Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

Use these to explore and test endpoints with a visual interface.

## Troubleshooting

### PDF Import Not Working

If you get errors about Tesseract:
```bash
# Make sure Tesseract is installed and in PATH
which tesseract

# Update pytesseract config if needed
export PYTESSERACT_PATH=/path/to/tesseract
```

### Database Lock Errors

If you get "database is locked" errors:
1. Make sure only one server instance is running
2. Check that the database file isn't being accessed by other processes
3. The fallback to home directory usually resolves filesystem issues

### Import Performance

PDF extraction is memory-intensive. For large PDFs:
1. Extract in smaller batches
2. Reduce OCR DPI (currently 150):
   ```bash
   export SQE_OCR_DPI=100
   python -m uvicorn main:app --reload
   ```

## Environment Variables

Configure the backend with these environment variables:

```bash
# Database
export SQE_DB_PATH=/path/to/database.db
export SQE_DB_TIMEOUT=10

# PDF/OCR
export SQE_OCR_DPI=150
export SQE_BATCH_SIZE=20

# Deduplication
export SQE_DEDUP_THRESHOLD=0.90

# API
export SQE_API_HOST=0.0.0.0
export SQE_API_PORT=8000

# Logging
export SQE_LOG_LEVEL=INFO

# Features
export SQE_ENABLE_PDF_IMPORT=true
export SQE_ENABLE_JSON_IMPORT=true
export SQE_ENABLE_EXPORT=true
export SQE_ENABLE_RESET=false
```

## File Structure

```
backend/
├── main.py                 # FastAPI app and endpoints
├── models.py              # Pydantic models
├── database.py            # SQLite database operations
├── spaced_repetition.py   # SM-2 algorithm
├── extractor.py           # PDF extraction and OCR
├── deduplicate.py         # Question deduplication
├── config.py              # Configuration
├── sample_data.py         # Sample data loader
├── test_utils.py          # Testing utilities
├── requirements.txt       # Python dependencies
├── README.md             # Full documentation
└── QUICKSTART.md         # This file
```

## Next Steps

1. **Load sample data**: `python sample_data.py`
2. **Check the dashboard**: `curl http://localhost:8000/api/dashboard`
3. **Review questions**: Interact via API or frontend
4. **Import your own PDFs**: Use the `/api/import` endpoint

## Getting Help

- Check `README.md` for full documentation
- Use the interactive API docs at `http://localhost:8000/docs`
- Review `test_utils.py` for example usage patterns
- Check application logs for error details

Enjoy your SQE revision!

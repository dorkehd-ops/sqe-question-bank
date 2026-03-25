# SQE Question Bank Backend

A production-quality FastAPI backend for managing SQE practice questions with integrated spaced repetition learning system.

## Features

- **Spaced Repetition (SM-2 Algorithm)**: Intelligent scheduling based on the SuperMemo 2 algorithm
- **PDF Question Extraction**: OCR-based extraction from screenshot PDFs
- **Smart Deduplication**: 3-pass deduplication (exact, fuzzy, explanation-based)
- **Comprehensive Analytics**: Dashboard stats, accuracy tracking, streak monitoring
- **RESTful API**: Clean, well-documented API endpoints
- **Database Persistence**: SQLite with full schema including review logs
- **Frontend Integration**: Static file serving for React SPA

## Installation

### Prerequisites

- Python 3.8+
- Tesseract OCR (for PDF extraction)

### System Dependencies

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

### Python Dependencies

```bash
pip install -r requirements.txt
```

## Database

The backend uses SQLite with three main tables:

### questions
Main questions table with all metadata and spaced repetition fields:
- `id`: Primary key
- `question`: Question text
- `options`: JSON array of answer options
- `correct_answer`: Correct answer letter (A, B, C, D)
- `explanation`: Explanation for the correct answer
- `tags`: JSON array of topic tags
- `difficulty`: Difficulty level (easy, medium, hard)
- `source_file`: Original PDF filename
- `bookmarked`: User bookmark flag
- **Spaced Repetition Fields:**
  - `last_reviewed`: Last review timestamp
  - `next_review`: Next scheduled review
  - `interval`: Days until next review
  - `ease_factor`: SM-2 ease factor (default 2.5)
  - `repetitions`: Number of successful repetitions
  - `total_attempts`: Total review attempts
  - `correct_attempts`: Correct review attempts
- `created_at`, `updated_at`: Timestamps

### review_log
Complete audit log of all reviews:
- Tracks quality, selected answer, correctness
- Records before/after SR values
- Enables learning analytics

### study_sessions
Tracks daily study activity:
- Session date (unique per day)
- Questions reviewed count
- Correct answers count

**Smart DB Path Detection:**
- Tries local `data/` folder (development)
- Falls back to `~/sqe-data/questions.db` (production)
- Supports systems without filesystem-level SQLite locks

**Concurrency:**
- WAL mode enabled when supported
- Fallback to normal mode if unavailable
- 10-second timeout for lock contention

## Spaced Repetition Algorithm

The backend implements the SuperMemo 2 (SM-2) algorithm with these features:

**Quality Ratings (0-5):**
- 0: Complete blackout, answer incorrect
- 1: Black out, answer incorrect
- 2: Very hard, requires rethinking
- 3: Correct with serious difficulty
- 4: Correct with some difficulty
- 5: Perfect response

**Scheduling:**
- Quality < 3: Reset to day 1, lower ease factor
- First correct: 1 day
- Second correct: 6 days
- Subsequent: `interval × ease_factor` days

**Ease Factor:**
- Minimum: 1.3
- Formula: `EF' = EF + (0.1 - (5-q) × (0.08 + (5-q) × 0.02))`

## PDF Extraction

The extractor handles screenshot-based SQE PDFs with:

**Page Structure:**
- Page 1: Question + options + "Submit Answer"
- Page 2: Answer reveal + explanation + "Next Question"
- Continuation pages: Automatically merged with adjacent pages

**OCR Processing:**
- Batch processing (20 pages at a time)
- DPI=150 for memory efficiency
- Tesseract for text extraction
- Intelligent noise removal

**Question Detection:**
- Page classification (question, answer, continuation)
- Multi-option parsing with continuation handling
- Correct answer extraction
- Explanation isolation

**Auto-tagging:**
- Extracts meaningful words from filenames
- Removes common suffixes (MCQs, pdf, questions)

## Deduplication

3-pass deduplication with configurable thresholds:

**Pass 1: Exact Match**
- Normalized text comparison
- Case-insensitive
- Punctuation removed

**Pass 2: Fuzzy Match**
- SequenceMatcher ratio >= 90%
- Catches typos and variations

**Pass 3: Explanation Similarity**
- Explanation match >= 95%
- Question match >= 70%
- Catches restructured questions

When duplicates found, keeps version with longer explanation.

## API Endpoints

### Dashboard
- `GET /api/dashboard` - Full statistics

### Question Management
- `GET /api/questions` - List with filters
  - Query params: `tag`, `source`, `bookmarked`, `search`, `mode`, `limit`
  - Modes: `due`, `weak`, `incorrect`, `random`
- `GET /api/questions/{id}` - Get single question
- `POST /api/questions` - Create question
- `DELETE /api/questions/{id}` - Delete question
- `PUT /api/questions/{id}/bookmark` - Toggle bookmark

### Spaced Repetition
- `POST /api/questions/{id}/review` - Submit review
  - Body: `{"quality": 0-5, "selected_answer": "A"}`

### Metadata
- `GET /api/tags` - All tags with counts
- `GET /api/sources` - All source files with counts

### Import/Export
- `POST /api/import` - Upload PDF
- `POST /api/import-json` - Import from JSON array
- `GET /api/export` - Export all questions as JSON

### System
- `POST /api/reset-progress` - Reset all SR progress
- `GET /health` - Health check

## Running the Server

### Development

```bash
uvicorn main:app --reload
```

Server runs on `http://localhost:8000`

### Production

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## File Structure

```
backend/
├── main.py                 # FastAPI app and endpoints
├── models.py              # Pydantic models
├── database.py            # SQLite operations
├── spaced_repetition.py   # SM-2 algorithm
├── extractor.py           # PDF extraction and OCR
├── deduplicate.py         # Deduplication logic
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Error Handling

All endpoints include:
- Input validation
- Database transaction safety
- Proper HTTP status codes
- Detailed error messages
- Comprehensive logging

## CORS Configuration

Allows requests from any origin (configurable in production):
```python
allow_origins=["*"]
allow_credentials=True
allow_methods=["*"]
allow_headers=["*"]
```

## Testing

Example API calls:

```bash
# Get dashboard
curl http://localhost:8000/api/dashboard

# Get due questions
curl http://localhost:8000/api/questions?mode=due&limit=10

# Create a question
curl -X POST http://localhost:8000/api/questions \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is SQE?",
    "options": ["A option", "B option", "C option", "D option"],
    "correct_answer": "A",
    "explanation": "SQE is...",
    "tags": ["basics"],
    "difficulty": "easy"
  }'

# Submit review
curl -X POST http://localhost:8000/api/questions/1/review \
  -H "Content-Type: application/json" \
  -d '{"quality": 4, "selected_answer": "A"}'

# Import PDF
curl -X POST http://localhost:8000/api/import \
  -F "file=@path/to/questions.pdf"
```

## Performance Considerations

- Indices on `next_review`, `bookmarked`, `source_file` for fast queries
- Batch OCR processing to manage memory
- WAL mode for concurrent read access
- 10-second timeout handles network delays

## Logging

All modules use Python's `logging` module:
- Database operations logged at INFO level
- Extraction progress tracked
- Errors logged at ERROR level
- Configure with environment variables in production

## License

Internal use only for SQE revision system.

# Backend File Manifest

Complete list of all backend files with descriptions.

## Core API Files

### main.py (24 KB)
**FastAPI application and REST API endpoints**

- FastAPI app initialization with CORS middleware
- Dashboard endpoint: `GET /api/dashboard`
- Question management: GET, POST, DELETE, bookmark toggle
- Spaced repetition reviews: `POST /api/questions/{id}/review`
- Metadata endpoints: tags, sources
- Import/export functionality: PDF, JSON, export
- Frontend static file serving (SPA routing)
- Health check endpoint

Key features:
- Proper error handling with HTTP exceptions
- Input validation with Pydantic models
- Transaction-safe operations
- Comprehensive logging

## Data Models

### models.py (3.7 KB)
**Pydantic models for API requests/responses**

- `QuestionCreate`: Input model for creating questions
- `QuestionOut`: Full question with SR fields
- `ReviewRequest`: Spaced repetition review submission
- `DashboardStats`: Complete dashboard statistics
- `ImportResult`: Import operation results
- `TopicAccuracy`: Topic-level accuracy breakdown
- `DailyProgress`: Daily study metrics
- `ReviewForecast`: Upcoming review forecast
- `TagStats`, `SourceStats`: Metadata counts

## Database

### database.py (28 KB)
**SQLite database operations and schema**

**Schema:**
- `questions` table: 30+ columns including SR fields
- `review_log` table: Complete audit trail
- `study_sessions` table: Daily activity tracking

**Key functions:**
- `get_db_path()`: Smart DB path detection
- `get_connection()`: Database connection with WAL mode
- `init_db()`: Schema initialization
- `row_to_dict()`: Parse JSON fields

**Query functions:**
- `get_all_questions()`: With filtering (tag, source, search, bookmarked)
- `get_due_questions()`: Questions ready for review
- `get_weak_questions()`: Low accuracy questions
- `get_incorrect_questions()`: Never answered correctly
- `get_random_questions()`: For practice mode

**Statistics functions:**
- `get_accuracy()`: Overall accuracy percentage
- `get_streak()`: Consecutive days with reviews
- `get_topic_stats()`: Accuracy by topic
- `get_daily_progress()`: Last 30 days
- `get_review_forecast()`: Next 7 days

**Spaced repetition:**
- `update_question_review()`: Update SR fields after review
- `log_review()`: Audit trail for every review

**Utility:**
- `toggle_bookmark()`: User bookmarks
- `reset_progress()`: Clear all SR progress
- `delete_question()`: Remove questions
- `get_total_questions()`: Count all questions

## Spaced Repetition

### spaced_repetition.py (3.2 KB)
**SM-2 algorithm implementation**

Key functions:
- `sm2()`: Core SM-2 algorithm
  - Quality mapping (0-5)
  - Ease factor calculation (minimum 1.3)
  - Interval scheduling
  - Next review date calculation

- `is_due_for_review()`: Check if review is due
- `get_days_until_review()`: Days until next review
- `init_sr_values()`: Initial SR field values

Features:
- Proper quality-to-feedback mapping
- Ease factor constraints
- Progressive interval expansion
- ISO timestamp handling

## PDF Processing

### extractor.py (13 KB)
**PDF extraction and OCR**

Key functions:
- `extract_text_from_pdf()`: Convert PDF pages to text
  - Batch processing (20 pages at a time)
  - DPI=150 for memory efficiency
  - Pytesseract integration

- `clean_ocr_text()`: Remove artifacts
  - Remove SQE headers
  - Strip copyright symbols
  - Clean excessive whitespace

- `classify_page()`: Detect page type
  - "question": Contains options/Submit Answer
  - "answer": Contains correct answer/explanation
  - "continuation": Overflow text

- `extract_question_text()`: Get question before options
- `extract_options()`: Parse answer options (A, B, C, D)
  - Handles OCR artifacts (O instead of ©)
  - Multi-line option support

- `extract_correct_answer()`: Find correct answer letter
- `extract_explanation()`: Get explanation text

- `extract_questions_from_pdf()`: Main extraction function
  - Assumes 2-page question structure
  - Handles continuation pages
  - Returns question dictionaries

- `auto_tag_from_filename()`: Extract tags from PDF name

## Deduplication

### deduplicate.py (6.1 KB)
**Question deduplication logic**

Key functions:
- `normalize_text()`: Lowercase, remove punctuation, collapse spaces
- `text_similarity()`: SequenceMatcher ratio

- `deduplicate_questions()`: 3-pass deduplication
  - Pass 1: Exact normalized match
  - Pass 2: Fuzzy match (≥90%)
  - Pass 3: Explanation (≥95%) + Question (≥70%)
  - Keeps version with longer explanation

- `deduplicate_against_db()`: Filter against existing questions
  - Same 3-pass logic
  - Removes duplicates already in database

## Configuration

### config.py (2.4 KB)
**Environment-based configuration**

Settings:
- Database: path, timeout
- OCR: DPI, batch size
- Deduplication: thresholds
- API: host, port, workers
- Analytics: thresholds, time ranges
- Feature flags: PDF import, JSON import, export, reset
- CORS: origins, methods, headers
- SM-2: ease factors

Function:
- `get_config_summary()`: Print current configuration

## Testing & Utilities

### sample_data.py (9.5 KB)
**Sample data for development and testing**

Functions:
- `get_sample_questions()`: 8 sample SQE questions
- `load_sample_data()`: Load samples into database

Samples cover:
- Legal profession and solicitors
- Contract law and consideration
- Statutory interpretation
- Tort law and negligence
- Legal precedent
- Equity and fiduciary duties
- Land law and covenants

### test_utils.py (7.5 KB)
**Testing utilities and helper functions**

Classes:
- `TestClient`: API testing without server
  - `get_questions()`: Query with filters
  - `review_question()`: Simulate spaced repetition
  - `get_dashboard()`: Get stats

Functions:
- `create_test_db()`: Temporary test database
- `cleanup_test_db()`: Remove test database
- `create_test_question()`: Add single test question
- `create_sample_questions()`: Add multiple questions
- `print_test_summary()`: Display test results

## Documentation

### README.md (7.4 KB)
**Comprehensive backend documentation**

Covers:
- Features overview
- Installation (system + Python deps)
- Database schema and design
- Spaced repetition algorithm
- PDF extraction process
- Deduplication logic
- Complete API reference
- Running the server
- File structure
- Error handling
- CORS configuration
- Testing examples
- Performance considerations
- Logging setup

### QUICKSTART.md (4.2 KB)
**5-minute setup guide**

Includes:
- Installation steps
- Running development server
- Loading sample data
- API testing examples
- Database info
- Interactive API docs
- Troubleshooting
- Environment variables
- Next steps

### FILE_MANIFEST.md (this file)
**Complete file listing and descriptions**

## Configuration Files

### requirements.txt
**Python package dependencies**
- fastapi==0.104.1
- uvicorn[standard]==0.24.0
- pydantic==2.5.0
- python-multipart==0.0.6
- pdf2image==1.16.3
- pytesseract==0.3.10
- pillow==10.1.0

### .gitignore
**Git ignore patterns**
- Python artifacts
- Virtual environments
- IDE files
- Database files
- Logs
- Temp files
- Environment variables

## Summary Statistics

- **Total Files**: 13
- **Code Files**: 8 (main, models, database, SR, extractor, dedup, config, test)
- **Data Files**: 1 (sample_data)
- **Documentation**: 3 (README, QUICKSTART, FILE_MANIFEST)
- **Config**: 2 (requirements.txt, .gitignore)

- **Total Code Lines**: ~2,500+
- **Total Documentation Lines**: ~1,000+
- **Test Coverage**: Utilities for comprehensive testing

## Key Design Principles

1. **Production Quality**: Proper error handling, logging, validation
2. **Modularity**: Each module has single responsibility
3. **Scalability**: Indices, WAL mode, batch processing
4. **Flexibility**: Environment-based configuration
5. **Documentation**: Comprehensive README and quickstart
6. **Testing**: Sample data and test utilities included
7. **Clean Code**: Clear naming, comments where needed
8. **Standards**: REST API best practices, Pydantic validation

## Database Design

**Smart Path Selection:**
```
Priority: /sessions/charming-zen-heisenberg/sqe-app/data/
Fallback: ~/sqe-data/questions.db
Result: Works on any filesystem
```

**Concurrency:**
```
Primary: WAL mode (concurrent reads)
Fallback: Normal mode (if WAL unavailable)
Timeout: 10 seconds (handles lock contention)
```

**Schema Safety:**
```
Foreign keys: Enabled
Unique constraints: Question + correct_answer
Indices: next_review, bookmarked, source_file
Transactions: Safe commit/rollback
```

## API Statistics

- **Dashboard**: 1 endpoint
- **Questions**: 5 endpoints (list, get, create, delete, bookmark)
- **Reviews**: 1 endpoint (post review)
- **Metadata**: 2 endpoints (tags, sources)
- **Import/Export**: 3 endpoints (PDF, JSON, export)
- **System**: 2 endpoints (reset, health)

**Total: 14 API endpoints**

All endpoints include:
- Input validation
- Error handling
- Proper HTTP status codes
- Comprehensive logging
- Transaction safety

## Performance Optimizations

1. Database indices for common queries
2. Batch OCR processing for large PDFs
3. WAL mode for concurrent access
4. JSON caching in SQLite
5. Configurable DPI for OCR
6. Deduplication thresholds tunable
7. Pagination support in list endpoints

This backend is production-ready and suitable for real-world use.

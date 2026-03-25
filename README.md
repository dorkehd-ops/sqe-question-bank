# SQE Question Bank

A self-hosted revision platform for the Solicitors Qualifying Examination (SQE). Extracts questions from screenshot-based PDFs, removes duplicates, tracks progress with spaced repetition (SM-2), and provides a modern React UI.

![License](https://img.shields.io/badge/license-MIT-blue)
![Python](https://img.shields.io/badge/python-3.10+-blue)
![React](https://img.shields.io/badge/react-18-blue)

## Quick Start

### Prerequisites
- Python 3.10+
- Node.js 18+
- Tesseract OCR (`brew install tesseract` on Mac)

### Setup

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/sqe-question-bank.git
cd sqe-question-bank

# Install Python dependencies
pip install -r requirements.txt

# Build the frontend
cd frontend
npm install
npm run build
cd ..

# Start the app
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000** in your browser.

Or use the one-liner:
```bash
chmod +x run.sh && ./run.sh
```

### Import Your PDFs

```bash
# Single file
python scripts/import_pdf.py "path/to/questions.pdf" --tag "Contract Law"

# All PDFs in a folder
python scripts/import_pdf.py --all "path/to/pdf/folder/"

# From JSON
python scripts/import_pdf.py --json "data/sample_questions.json"
```

You can also import via the **Import** tab in the UI.

## Features

- **PDF Extraction** — OCR-based extraction from screenshot PDFs with multi-page merging
- **Deduplication** — Fuzzy matching (≥90% similarity) removes duplicates across imports
- **SM-2 Spaced Repetition** — Questions you struggle with appear more often
- **5 Study Modes** — Due today, weak topics, random quiz, incorrect only, bookmarked
- **Dashboard** — Accuracy, streak, topic breakdown, weak areas, review forecast
- **Dark/Light Mode** — Toggle with the theme button or press `T`
- **Keyboard Shortcuts** — `D` Dashboard, `S` Study, `B` Browse, `I` Import, `1-5` select, `Enter` reveal, `1-4` rate
- **Fully Offline** — No external APIs, no login required

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, SQLite |
| Frontend | React 18, Vite 5, Recharts, Lucide Icons |
| OCR | Tesseract via pytesseract |
| PDF | pdfplumber + pdf2image |

## Project Structure

```
sqe-question-bank/
├── backend/
│   ├── main.py              # FastAPI app (14 endpoints)
│   ├── models.py            # Pydantic schemas
│   ├── database.py          # SQLite operations
│   ├── spaced_repetition.py # SM-2 algorithm
│   ├── extractor.py         # PDF → questions pipeline
│   └── deduplicate.py       # Fuzzy dedup engine
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main app shell
│   │   ├── api.js           # API client
│   │   └── components/      # Dashboard, Study, Browse, Import, QuestionCard
│   └── dist/                # Built frontend (served by FastAPI)
├── scripts/
│   └── import_pdf.py        # CLI import tool
├── data/
│   └── sample_questions.json # Pre-extracted questions
├── requirements.txt
├── run.sh
└── README.md
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/dashboard | Dashboard stats |
| GET | /api/questions | List/filter questions |
| POST | /api/questions | Create question |
| POST | /api/questions/:id/review | Submit SM-2 review |
| PUT | /api/questions/:id/bookmark | Toggle bookmark |
| GET | /api/tags | List topics |
| POST | /api/import | Upload PDF |
| POST | /api/import-json | Import JSON |
| GET | /api/export | Export all questions |

## Spaced Repetition (SM-2)

| Rating | Quality | Effect |
|--------|---------|--------|
| Again | 0 | Reset interval to 1 day, lower ease factor |
| Hard | 2 | Reset interval, slightly lower ease factor |
| Good | 3 | Progress: 1d → 6d → interval × EF |
| Easy | 5 | Progress with increased ease factor |

## License

MIT

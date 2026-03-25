#!/bin/bash
# SQE Question Bank - Quick Start
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "📚 SQE Question Bank - Starting..."

# Install Python deps
echo "📦 Installing Python dependencies..."
pip install -r "$DIR/requirements.txt" --break-system-packages -q 2>/dev/null || pip install -r "$DIR/requirements.txt" -q

# Build frontend if needed
if [ ! -d "$DIR/frontend/dist" ]; then
    echo "🔨 Building frontend..."
    cd "$DIR/frontend"
    npm install --silent
    npm run build
    cd "$DIR"
fi

# Load sample data if DB is empty
cd "$DIR/backend"
python3 -c "
import database
database.init_db()
count = database.get_total_questions()
if count == 0:
    print('Loading sample questions...')
    import json
    data_file = '$DIR/data/sample_questions.json'
    import os
    if os.path.exists(data_file):
        with open(data_file) as f:
            questions = json.load(f)
        conn = database.get_connection()
        for q in questions:
            database.insert_question(conn, q)
        conn.commit()
        conn.close()
        print(f'Loaded {len(questions)} questions')
    else:
        print('No sample data found. Import PDFs via the Import tab.')
else:
    print(f'{count} questions already in database')
"

echo ""
echo "✅ Server starting at http://localhost:8000"
echo "   Press Ctrl+C to stop"
echo ""
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

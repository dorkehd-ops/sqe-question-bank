"""
SQLite database operations for SQE Question Bank

Handles database initialization, schema creation, and query operations.
"""

import sqlite3
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any


# Smart DB path detection
def get_db_path() -> str:
    """
    Get the database path with smart fallback.

    Tries local data/ folder first (for development/local testing).
    Falls back to ~/sqe-data/ if filesystem doesn't support SQLite locks.

    Returns:
        Absolute path to the database file
    """
    # Try local data folder first
    local_path = Path(__file__).parent.parent / "data"
    local_db = local_path / "questions.db"

    if local_path.exists() and local_path.is_dir():
        try:
            # Test write access
            test_file = local_path / ".write_test"
            test_file.touch()
            test_file.unlink()
            return str(local_db)
        except (OSError, IOError):
            pass

    # Fallback to home directory
    home_db_dir = Path.home() / "sqe-data"
    home_db_dir.mkdir(exist_ok=True, parents=True)
    return str(home_db_dir / "questions.db")


def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Get a database connection with proper configuration.

    Args:
        db_path: Optional override for database path

    Returns:
        SQLite connection object
    """
    if db_path is None:
        db_path = get_db_path()

    conn = sqlite3.connect(db_path, timeout=10.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row

    # Try to enable WAL mode for better concurrency
    try:
        conn.execute("PRAGMA journal_mode=WAL")
    except sqlite3.OperationalError:
        # Fallback to normal mode if WAL not supported
        pass

    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys=ON")

    return conn


def init_db(db_path: Optional[str] = None) -> None:
    """
    Initialize the database schema.

    Creates tables if they don't exist:
    - questions: Main questions table with spaced repetition fields
    - review_log: Log of all reviews/attempts
    - study_sessions: Tracks study sessions (for streaks)

    Args:
        db_path: Optional override for database path
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        # Questions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                options TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                explanation TEXT NOT NULL,
                tags TEXT NOT NULL,
                difficulty TEXT DEFAULT 'medium',
                source_file TEXT,
                bookmarked BOOLEAN DEFAULT 0,

                -- Spaced repetition fields
                last_reviewed TIMESTAMP,
                next_review TIMESTAMP,
                interval INTEGER DEFAULT 0,
                ease_factor REAL DEFAULT 2.5,
                repetitions INTEGER DEFAULT 0,
                total_attempts INTEGER DEFAULT 0,
                correct_attempts INTEGER DEFAULT 0,

                -- Timestamps
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(question, correct_answer)
            )
        """)

        # Review log table - tracks all review attempts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS review_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_id INTEGER NOT NULL,
                quality INTEGER NOT NULL,
                selected_answer TEXT NOT NULL,
                is_correct BOOLEAN NOT NULL,
                interval_before INTEGER,
                repetitions_before INTEGER,
                ease_factor_before REAL,
                interval_after INTEGER,
                repetitions_after INTEGER,
                ease_factor_after REAL,
                reviewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(question_id) REFERENCES questions(id) ON DELETE CASCADE
            )
        """)

        # Study sessions table - for streak tracking
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_date DATE NOT NULL UNIQUE,
                reviewed_count INTEGER DEFAULT 0,
                correct_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create indices for common queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_next_review ON questions(next_review)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bookmarked ON questions(bookmarked)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_source ON questions(source_file)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_review_log_question ON review_log(question_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_review_log_date ON review_log(reviewed_at)")

        conn.commit()
    finally:
        conn.close()


def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    """
    Convert a database row to a dictionary, parsing JSON fields.

    Args:
        row: SQLite row object

    Returns:
        Dictionary with parsed JSON fields
    """
    data = dict(row)

    # Parse JSON fields
    if "options" in data and isinstance(data["options"], str):
        data["options"] = json.loads(data["options"])
    if "tags" in data and isinstance(data["tags"], str):
        data["tags"] = json.loads(data["tags"])

    # Convert timestamp strings to datetime
    for field in ["last_reviewed", "next_review", "created_at", "updated_at"]:
        if field in data and data[field] and isinstance(data[field], str):
            data[field] = datetime.fromisoformat(data[field])

    return data


def insert_question(
    question: str,
    options: List[str],
    correct_answer: str,
    explanation: str,
    tags: List[str],
    difficulty: str = "medium",
    source_file: Optional[str] = None,
    db_path: Optional[str] = None,
) -> Optional[int]:
    """
    Insert a question into the database.

    Args:
        question: Question text
        options: List of answer options
        correct_answer: Correct answer letter
        explanation: Explanation text
        tags: List of topic tags
        difficulty: Difficulty level (easy, medium, hard)
        source_file: Source PDF filename
        db_path: Optional override for database path

    Returns:
        The inserted question ID, or None if insertion failed
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO questions (
                question, options, correct_answer, explanation,
                tags, difficulty, source_file
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            question,
            json.dumps(options),
            correct_answer,
            explanation,
            json.dumps(tags),
            difficulty,
            source_file,
        ))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        # Duplicate question
        return None
    finally:
        conn.close()


def get_all_questions(
    tag: Optional[str] = None,
    source: Optional[str] = None,
    bookmarked: bool = False,
    search: Optional[str] = None,
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """
    Get all questions with optional filtering.

    Args:
        tag: Filter by specific tag
        source: Filter by source file
        bookmarked: Only return bookmarked questions
        search: Search text (searches question text and explanation)
        db_path: Optional override for database path

    Returns:
        List of question dictionaries
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        query = "SELECT * FROM questions WHERE 1=1"
        params = []

        if tag:
            query += " AND tags LIKE ?"
            params.append(f'%"{tag}"%')

        if source:
            query += " AND source_file = ?"
            params.append(source)

        if bookmarked:
            query += " AND bookmarked = 1"

        if search:
            query += " AND (question LIKE ? OR explanation LIKE ?)"
            search_pattern = f"%{search}%"
            params.extend([search_pattern, search_pattern])

        query += " ORDER BY created_at DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        conn.close()


def get_question_by_id(question_id: int, db_path: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Get a single question by ID.

    Args:
        question_id: Question ID
        db_path: Optional override for database path

    Returns:
        Question dictionary or None if not found
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT * FROM questions WHERE id = ?", (question_id,))
        row = cursor.fetchone()
        return row_to_dict(row) if row else None
    finally:
        conn.close()


def get_due_questions(limit: int = 20, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get questions due for review (next_review is now or in the past).

    Args:
        limit: Maximum number of questions to return
        db_path: Optional override for database path

    Returns:
        List of due questions
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        now = datetime.now().isoformat()
        cursor.execute("""
            SELECT * FROM questions
            WHERE next_review IS NULL OR next_review <= ?
            ORDER BY next_review ASC, created_at ASC
            LIMIT ?
        """, (now, limit))
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        conn.close()


def get_random_questions(limit: int = 5, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get random questions (useful for practice mode).

    Args:
        limit: Number of questions to return
        db_path: Optional override for database path

    Returns:
        List of random questions
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT * FROM questions
            ORDER BY RANDOM()
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        conn.close()


def get_weak_questions(limit: int = 10, threshold: float = 0.7, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get questions with low accuracy (weak areas).

    Args:
        limit: Maximum number to return
        threshold: Accuracy threshold (0.7 = 70%)
        db_path: Optional override for database path

    Returns:
        List of weak questions sorted by accuracy
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT *,
                   CASE
                       WHEN total_attempts = 0 THEN 1.0
                       ELSE CAST(correct_attempts AS FLOAT) / total_attempts
                   END as accuracy
            FROM questions
            WHERE total_attempts > 0
                AND (CAST(correct_attempts AS FLOAT) / total_attempts) < ?
            ORDER BY accuracy ASC
            LIMIT ?
        """, (threshold, limit))
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        conn.close()


def get_incorrect_questions(limit: int = 10, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get questions that have been answered incorrectly (attempted but never correct).

    Args:
        limit: Maximum number to return
        db_path: Optional override for database path

    Returns:
        List of incorrect questions
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT * FROM questions
            WHERE total_attempts > 0 AND correct_attempts = 0
            ORDER BY total_attempts DESC, created_at ASC
            LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]
    finally:
        conn.close()


def get_learned_questions(db_path: Optional[str] = None) -> int:
    """
    Count questions that have been reviewed at least once.

    Args:
        db_path: Optional override for database path

    Returns:
        Count of learned questions
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM questions WHERE repetitions > 0")
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_new_questions_count(db_path: Optional[str] = None) -> int:
    """
    Count questions that have never been reviewed.

    Args:
        db_path: Optional override for database path

    Returns:
        Count of new questions
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM questions WHERE repetitions = 0")
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_due_count(db_path: Optional[str] = None) -> int:
    """
    Count questions due for review today.

    Args:
        db_path: Optional override for database path

    Returns:
        Count of due questions
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        now = datetime.now().isoformat()
        cursor.execute("""
            SELECT COUNT(*) FROM questions
            WHERE next_review IS NULL OR next_review <= ?
        """, (now,))
        return cursor.fetchone()[0]
    finally:
        conn.close()


def get_accuracy(db_path: Optional[str] = None) -> float:
    """
    Get overall accuracy percentage.

    Args:
        db_path: Optional override for database path

    Returns:
        Accuracy as a percentage (0-100), or 0 if no attempts
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                SUM(correct_attempts) as correct,
                SUM(total_attempts) as total
            FROM questions
        """)
        row = cursor.fetchone()

        if not row or row["total"] is None or row["total"] == 0:
            return 0.0

        return (row["correct"] or 0) / row["total"] * 100
    finally:
        conn.close()


def get_streak(db_path: Optional[str] = None) -> int:
    """
    Get current study streak (consecutive days with reviews).

    Args:
        db_path: Optional override for database path

    Returns:
        Current streak count
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        # Get today's date
        today = datetime.now().date()

        # Find all study session dates in reverse chronological order
        cursor.execute("""
            SELECT session_date FROM study_sessions
            WHERE reviewed_count > 0
            ORDER BY session_date DESC
            LIMIT 100
        """)
        rows = cursor.fetchall()

        if not rows:
            return 0

        streak = 0
        check_date = today

        for row in rows:
            session_date = datetime.fromisoformat(row[0]).date()

            if session_date == check_date:
                streak += 1
                check_date = session_date - timedelta(days=1)
            else:
                break

        return streak
    finally:
        conn.close()


def get_topic_stats(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get accuracy statistics broken down by topic/tag.

    Args:
        db_path: Optional override for database path

    Returns:
        List of topic accuracy dictionaries with keys: topic, correct, total, accuracy
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT
                q.id,
                q.tags,
                q.correct_attempts,
                q.total_attempts
            FROM questions q
            WHERE q.total_attempts > 0
        """)
        rows = cursor.fetchall()

        # Aggregate by topic
        topic_stats = {}

        for row in rows:
            tags = json.loads(row[1]) if isinstance(row[1], str) else row[1]
            correct = row[2]
            total = row[3]

            for tag in tags:
                if tag not in topic_stats:
                    topic_stats[tag] = {"correct": 0, "total": 0}
                topic_stats[tag]["correct"] += correct
                topic_stats[tag]["total"] += total

        # Calculate accuracy for each topic
        result = []
        for topic, stats in sorted(topic_stats.items()):
            accuracy = stats["correct"] / stats["total"] * 100 if stats["total"] > 0 else 0
            result.append({
                "topic": topic,
                "correct": stats["correct"],
                "total": stats["total"],
                "accuracy": round(accuracy, 2),
            })

        return sorted(result, key=lambda x: x["accuracy"])
    finally:
        conn.close()


def get_daily_progress(days: int = 30, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get daily progress statistics.

    Args:
        days: Number of days to look back
        db_path: Optional override for database path

    Returns:
        List of daily progress dictionaries
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        start_date = (datetime.now() - timedelta(days=days)).date()

        cursor.execute("""
            SELECT
                session_date,
                reviewed_count,
                correct_count
            FROM study_sessions
            WHERE session_date >= ?
            ORDER BY session_date ASC
        """, (str(start_date),))

        rows = cursor.fetchall()
        result = []

        for row in rows:
            reviewed = row[1]
            correct = row[2]
            accuracy = (correct / reviewed * 100) if reviewed > 0 else 0

            result.append({
                "date": row[0],  # Already a date string
                "reviewed": reviewed,
                "correct": correct,
                "accuracy": round(accuracy, 2),
            })

        return result
    finally:
        conn.close()


def get_review_forecast(days: int = 7, db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get forecast of how many questions come due each day.

    Args:
        days: Number of days to forecast
        db_path: Optional override for database path

    Returns:
        List of daily forecast dictionaries
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        result = []

        for i in range(days):
            future_date = datetime.now() + timedelta(days=i)
            date_str = future_date.date().isoformat()

            # Count questions due on this day
            cursor.execute("""
                SELECT COUNT(*) FROM questions
                WHERE next_review IS NOT NULL
                  AND DATE(next_review) = ?
            """, (date_str,))

            count = cursor.fetchone()[0]
            result.append({
                "date": date_str,
                "due_count": count,
            })

        return result
    finally:
        conn.close()


def update_question_review(
    question_id: int,
    quality: int,
    new_interval: int,
    new_repetitions: int,
    new_ease_factor: float,
    next_review: datetime,
    db_path: Optional[str] = None,
) -> bool:
    """
    Update a question's spaced repetition values after a review.

    Args:
        question_id: Question ID
        quality: Quality rating (0-5)
        new_interval: New interval in days
        new_repetitions: New repetition count
        new_ease_factor: New ease factor
        next_review: Next review datetime
        db_path: Optional override for database path

    Returns:
        True if successful
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        now = datetime.now()

        cursor.execute("""
            UPDATE questions
            SET last_reviewed = ?,
                next_review = ?,
                interval = ?,
                ease_factor = ?,
                repetitions = ?,
                total_attempts = total_attempts + 1,
                correct_attempts = correct_attempts + ?,
                updated_at = ?
            WHERE id = ?
        """, (
            now,
            next_review,
            new_interval,
            new_ease_factor,
            new_repetitions,
            1 if quality >= 3 else 0,  # Correct if quality >= 3
            now,
            question_id,
        ))

        conn.commit()
        return True
    finally:
        conn.close()


def log_review(
    question_id: int,
    quality: int,
    selected_answer: str,
    is_correct: bool,
    interval_before: int,
    repetitions_before: int,
    ease_factor_before: float,
    interval_after: int,
    repetitions_after: int,
    ease_factor_after: float,
    db_path: Optional[str] = None,
) -> bool:
    """
    Log a review attempt to the review_log table.

    Args:
        question_id: Question ID
        quality: Quality rating (0-5)
        selected_answer: User's selected answer
        is_correct: Whether the answer was correct
        interval_before: Interval before review
        repetitions_before: Repetitions before review
        ease_factor_before: Ease factor before review
        interval_after: Interval after review
        repetitions_after: Repetitions after review
        ease_factor_after: Ease factor after review
        db_path: Optional override for database path

    Returns:
        True if successful
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO review_log (
                question_id, quality, selected_answer, is_correct,
                interval_before, repetitions_before, ease_factor_before,
                interval_after, repetitions_after, ease_factor_after
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            question_id, quality, selected_answer, is_correct,
            interval_before, repetitions_before, ease_factor_before,
            interval_after, repetitions_after, ease_factor_after,
        ))

        conn.commit()
        return True
    finally:
        conn.close()


def record_study_session(db_path: Optional[str] = None) -> None:
    """
    Record or update a study session for today.

    Args:
        db_path: Optional override for database path
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        today = datetime.now().date().isoformat()

        cursor.execute("""
            INSERT OR IGNORE INTO study_sessions (session_date)
            VALUES (?)
        """, (today,))

        conn.commit()
    finally:
        conn.close()


def update_study_session(
    reviewed_count: int,
    correct_count: int,
    db_path: Optional[str] = None,
) -> None:
    """
    Update today's study session with review counts.

    Args:
        reviewed_count: Number of questions reviewed
        correct_count: Number answered correctly
        db_path: Optional override for database path
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        today = datetime.now().date().isoformat()

        cursor.execute("""
            INSERT INTO study_sessions (session_date, reviewed_count, correct_count)
            VALUES (?, ?, ?)
            ON CONFLICT(session_date)
            DO UPDATE SET
                reviewed_count = reviewed_count + ?,
                correct_count = correct_count + ?
        """, (today, reviewed_count, correct_count, reviewed_count, correct_count))

        conn.commit()
    finally:
        conn.close()


def get_all_tags(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get all tags with their question counts.

    Args:
        db_path: Optional override for database path

    Returns:
        List of tag dictionaries with keys: tag, count
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT tags FROM questions")
        rows = cursor.fetchall()

        tag_counts = {}

        for row in rows:
            tags = json.loads(row[0]) if isinstance(row[0], str) else row[0]
            for tag in tags:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1

        result = [{"tag": tag, "count": count} for tag, count in sorted(tag_counts.items())]
        return result
    finally:
        conn.close()


def get_all_sources(db_path: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Get all source files with their question counts.

    Args:
        db_path: Optional override for database path

    Returns:
        List of source dictionaries with keys: source, count
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT source_file, COUNT(*) as count
            FROM questions
            WHERE source_file IS NOT NULL
            GROUP BY source_file
            ORDER BY source_file
        """)

        rows = cursor.fetchall()
        return [{"source": row[0], "count": row[1]} for row in rows]
    finally:
        conn.close()


def delete_question(question_id: int, db_path: Optional[str] = None) -> bool:
    """
    Delete a question and its review log entries.

    Args:
        question_id: Question ID
        db_path: Optional override for database path

    Returns:
        True if successful
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM questions WHERE id = ?", (question_id,))
        conn.commit()
        return True
    finally:
        conn.close()


def toggle_bookmark(question_id: int, db_path: Optional[str] = None) -> bool:
    """
    Toggle the bookmark status of a question.

    Args:
        question_id: Question ID
        db_path: Optional override for database path

    Returns:
        True if successful
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE questions
            SET bookmarked = 1 - bookmarked
            WHERE id = ?
        """, (question_id,))
        conn.commit()
        return True
    finally:
        conn.close()


def reset_progress(db_path: Optional[str] = None) -> bool:
    """
    Reset all spaced repetition progress (for all questions).

    Args:
        db_path: Optional override for database path

    Returns:
        True if successful
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE questions
            SET
                last_reviewed = NULL,
                next_review = NULL,
                interval = 0,
                ease_factor = 2.5,
                repetitions = 0,
                total_attempts = 0,
                correct_attempts = 0
        """)
        conn.commit()
        return True
    finally:
        conn.close()


def get_total_questions(db_path: Optional[str] = None) -> int:
    """
    Get total count of questions in database.

    Args:
        db_path: Optional override for database path

    Returns:
        Total question count
    """
    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT COUNT(*) FROM questions")
        return cursor.fetchone()[0]
    finally:
        conn.close()

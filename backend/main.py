"""
FastAPI backend for SQE Question Bank revision app

Provides REST API for question management, spaced repetition reviews,
analytics, and PDF import functionality.
"""

import os
import json
import logging
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from models import (
    QuestionCreate,
    QuestionOut,
    ReviewRequest,
    DashboardStats,
    ImportResult,
    TagStats,
    SourceStats,
    TopicAccuracy,
    DailyProgress,
    ReviewForecast,
)
import database
import spaced_repetition
from deduplicate import deduplicate_questions, deduplicate_against_db
from extractor import (
    extract_questions_from_pdf,
    auto_tag_from_filename,
    PDFExtractionError,
)


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Initialize FastAPI app
app = FastAPI(
    title="SQE Question Bank API",
    description="Spaced repetition question bank for SQE revision",
    version="1.0.0",
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database schema on startup"""
    try:
        database.init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise


# ============================================================================
# Dashboard Endpoints
# ============================================================================

@app.get("/api/dashboard", response_model=DashboardStats)
async def get_dashboard():
    """
    Get comprehensive dashboard statistics.

    Returns:
        DashboardStats with all metrics
    """
    try:
        total_questions = database.get_total_questions()
        due_today = database.get_due_count()
        learned = database.get_learned_questions()
        new_count = database.get_new_questions_count()
        accuracy = database.get_accuracy()
        streak = database.get_streak()
        topic_breakdown = database.get_topic_stats()
        daily_progress = database.get_daily_progress()
        review_forecast = database.get_review_forecast()

        # Get weak topics (accuracy < 70%)
        weak_topics = [t["topic"] for t in topic_breakdown if t["accuracy"] < 70]

        return DashboardStats(
            total_questions=total_questions,
            due_today=due_today,
            learned=learned,
            new_count=new_count,
            accuracy=round(accuracy, 2),
            streak=streak,
            weak_topics=weak_topics,
            topic_breakdown=[
                TopicAccuracy(
                    topic=t["topic"],
                    correct=t["correct"],
                    total=t["total"],
                    accuracy=t["accuracy"],
                )
                for t in topic_breakdown
            ],
            daily_progress=[
                DailyProgress(
                    date=d["date"],
                    reviewed=d["reviewed"],
                    correct=d["correct"],
                    accuracy=d["accuracy"],
                )
                for d in daily_progress
            ],
            review_forecast=[
                ReviewForecast(date=f["date"], due_count=f["due_count"])
                for f in review_forecast
            ],
        )
    except Exception as e:
        logger.error(f"Error fetching dashboard: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch dashboard stats")


# ============================================================================
# Question Management Endpoints
# ============================================================================

@app.get("/api/questions", response_model=List[QuestionOut])
async def get_questions(
    tag: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    bookmarked: bool = Query(False),
    search: Optional[str] = Query(None),
    mode: Optional[str] = Query(None),  # due, weak, incorrect, random
    limit: int = Query(20, ge=1, le=100),
):
    """
    Get questions with filtering and mode options.

    Args:
        tag: Filter by tag
        source: Filter by source file
        bookmarked: Only bookmarked questions
        search: Search in question and explanation
        mode: Special mode (due, weak, incorrect, random)
        limit: Maximum questions to return

    Returns:
        List of questions
    """
    try:
        if mode == "due":
            questions = database.get_due_questions(limit=limit)
        elif mode == "weak":
            questions = database.get_weak_questions(limit=limit)
        elif mode == "incorrect":
            questions = database.get_incorrect_questions(limit=limit)
        elif mode == "random":
            questions = database.get_random_questions(limit=limit)
        else:
            questions = database.get_all_questions(
                tag=tag,
                source=source,
                bookmarked=bookmarked,
                search=search,
            )
            questions = questions[:limit]

        return [
            QuestionOut(
                id=q["id"],
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q["explanation"],
                tags=q["tags"],
                difficulty=q["difficulty"],
                source_file=q["source_file"],
                last_reviewed=q["last_reviewed"],
                next_review=q["next_review"],
                interval=q["interval"],
                ease_factor=q["ease_factor"],
                repetitions=q["repetitions"],
                total_attempts=q["total_attempts"],
                correct_attempts=q["correct_attempts"],
                bookmarked=bool(q["bookmarked"]),
                created_at=q["created_at"],
                updated_at=q["updated_at"],
            )
            for q in questions
        ]
    except Exception as e:
        logger.error(f"Error fetching questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch questions")


@app.get("/api/questions/{question_id}", response_model=QuestionOut)
async def get_question(question_id: int):
    """
    Get a single question by ID.

    Args:
        question_id: Question ID

    Returns:
        Question details
    """
    try:
        question = database.get_question_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        return QuestionOut(
            id=question["id"],
            question=question["question"],
            options=question["options"],
            correct_answer=question["correct_answer"],
            explanation=question["explanation"],
            tags=question["tags"],
            difficulty=question["difficulty"],
            source_file=question["source_file"],
            last_reviewed=question["last_reviewed"],
            next_review=question["next_review"],
            interval=question["interval"],
            ease_factor=question["ease_factor"],
            repetitions=question["repetitions"],
            total_attempts=question["total_attempts"],
            correct_attempts=question["correct_attempts"],
            bookmarked=bool(question["bookmarked"]),
            created_at=question["created_at"],
            updated_at=question["updated_at"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching question {question_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch question")


@app.post("/api/questions", response_model=QuestionOut)
async def create_question(question: QuestionCreate):
    """
    Create a new question.

    Args:
        question: Question data

    Returns:
        Created question
    """
    try:
        question_id = database.insert_question(
            question=question.question,
            options=question.options,
            correct_answer=question.correct_answer,
            explanation=question.explanation,
            tags=question.tags,
            difficulty=question.difficulty,
            source_file=question.source_file,
        )

        if not question_id:
            raise HTTPException(status_code=400, detail="Question already exists")

        created = database.get_question_by_id(question_id)
        return QuestionOut(
            id=created["id"],
            question=created["question"],
            options=created["options"],
            correct_answer=created["correct_answer"],
            explanation=created["explanation"],
            tags=created["tags"],
            difficulty=created["difficulty"],
            source_file=created["source_file"],
            last_reviewed=created["last_reviewed"],
            next_review=created["next_review"],
            interval=created["interval"],
            ease_factor=created["ease_factor"],
            repetitions=created["repetitions"],
            total_attempts=created["total_attempts"],
            correct_attempts=created["correct_attempts"],
            bookmarked=bool(created["bookmarked"]),
            created_at=created["created_at"],
            updated_at=created["updated_at"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating question: {e}")
        raise HTTPException(status_code=500, detail="Failed to create question")


@app.delete("/api/questions/{question_id}")
async def delete_question(question_id: int):
    """
    Delete a question.

    Args:
        question_id: Question ID

    Returns:
        Success message
    """
    try:
        question = database.get_question_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        database.delete_question(question_id)
        return {"status": "deleted", "id": question_id}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting question {question_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete question")


@app.put("/api/questions/{question_id}/bookmark")
async def toggle_bookmark(question_id: int):
    """
    Toggle the bookmark status of a question.

    Args:
        question_id: Question ID

    Returns:
        Updated bookmark status
    """
    try:
        question = database.get_question_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        database.toggle_bookmark(question_id)
        updated = database.get_question_by_id(question_id)

        return {"id": question_id, "bookmarked": bool(updated["bookmarked"])}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling bookmark for {question_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to update bookmark")


# ============================================================================
# Spaced Repetition Review Endpoints
# ============================================================================

@app.post("/api/questions/{question_id}/review")
async def review_question(question_id: int, review: ReviewRequest):
    """
    Submit a review for a question.

    Args:
        question_id: Question ID
        review: ReviewRequest with quality rating and selected answer

    Returns:
        Updated question with new SR values
    """
    try:
        question = database.get_question_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        # Validate quality rating
        if not 0 <= review.quality <= 5:
            raise HTTPException(status_code=400, detail="Quality must be between 0 and 5")

        # Check if answer is correct
        is_correct = review.selected_answer.upper() == question["correct_answer"].upper()

        # Get old SR values
        old_repetitions = question["repetitions"]
        old_interval = question["interval"]
        old_ease_factor = question["ease_factor"]

        # Apply SM-2 algorithm
        new_reps, new_interval, new_ef, next_review = spaced_repetition.sm2(
            quality=review.quality,
            repetitions=old_repetitions,
            interval=old_interval,
            ease_factor=old_ease_factor,
        )

        # Log the review
        database.log_review(
            question_id=question_id,
            quality=review.quality,
            selected_answer=review.selected_answer,
            is_correct=is_correct,
            interval_before=old_interval,
            repetitions_before=old_repetitions,
            ease_factor_before=old_ease_factor,
            interval_after=new_interval,
            repetitions_after=new_reps,
            ease_factor_after=new_ef,
        )

        # Update question
        database.update_question_review(
            question_id=question_id,
            quality=review.quality,
            new_interval=new_interval,
            new_repetitions=new_reps,
            new_ease_factor=new_ef,
            next_review=next_review,
        )

        # Update study session
        database.record_study_session()
        database.update_study_session(reviewed_count=1, correct_count=1 if is_correct else 0)

        # Return updated question
        updated = database.get_question_by_id(question_id)
        return QuestionOut(
            id=updated["id"],
            question=updated["question"],
            options=updated["options"],
            correct_answer=updated["correct_answer"],
            explanation=updated["explanation"],
            tags=updated["tags"],
            difficulty=updated["difficulty"],
            source_file=updated["source_file"],
            last_reviewed=updated["last_reviewed"],
            next_review=updated["next_review"],
            interval=updated["interval"],
            ease_factor=updated["ease_factor"],
            repetitions=updated["repetitions"],
            total_attempts=updated["total_attempts"],
            correct_attempts=updated["correct_attempts"],
            bookmarked=bool(updated["bookmarked"]),
            created_at=updated["created_at"],
            updated_at=updated["updated_at"],
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error submitting review for question {question_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to submit review")


# ============================================================================
# Tag and Source Endpoints
# ============================================================================

@app.get("/api/tags", response_model=List[TagStats])
async def get_tags():
    """
    Get all tags with question counts.

    Returns:
        List of TagStats
    """
    try:
        tags = database.get_all_tags()
        return [TagStats(tag=t["tag"], count=t["count"]) for t in tags]
    except Exception as e:
        logger.error(f"Error fetching tags: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch tags")


@app.get("/api/sources", response_model=List[SourceStats])
async def get_sources():
    """
    Get all source files with question counts.

    Returns:
        List of SourceStats
    """
    try:
        sources = database.get_all_sources()
        return [SourceStats(source=s["source"], count=s["count"]) for s in sources]
    except Exception as e:
        logger.error(f"Error fetching sources: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch sources")


# ============================================================================
# Import Endpoints
# ============================================================================

@app.post("/api/import", response_model=ImportResult)
async def import_pdf(file: UploadFile = File(...)):
    """
    Import questions from an uploaded PDF file.

    Args:
        file: PDF file

    Returns:
        ImportResult with counts
    """
    try:
        # Save temp file
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Extract questions from PDF
        try:
            extracted = extract_questions_from_pdf(temp_path)
        except PDFExtractionError as e:
            logger.error(f"PDF extraction failed: {e}")
            raise HTTPException(status_code=400, detail=f"PDF extraction failed: {e}")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

        if not extracted:
            raise HTTPException(status_code=400, detail="No questions extracted from PDF")

        # Auto-tag from filename
        tags = auto_tag_from_filename(file.filename)
        for q in extracted:
            if not q["tags"]:
                q["tags"] = tags

        # Deduplicate internally
        deduped = deduplicate_questions(extracted)
        duplicates_removed = len(extracted) - len(deduped)

        # Deduplicate against DB
        existing = database.get_all_questions()
        final = deduplicate_against_db(deduped, existing)

        # Import questions
        imported_count = 0
        for q in final:
            question_id = database.insert_question(
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q["explanation"],
                tags=q["tags"],
                difficulty=q.get("difficulty", "medium"),
                source_file=q.get("source_file"),
            )
            if question_id:
                imported_count += 1

        logger.info(
            f"Import: extracted={len(extracted)}, deduped={len(deduped)}, "
            f"duplicates={duplicates_removed}, imported={imported_count}"
        )

        return ImportResult(
            total_extracted=len(extracted),
            duplicates_removed=duplicates_removed,
            imported=imported_count,
            source_file=file.filename,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error importing PDF: {e}")
        raise HTTPException(status_code=500, detail="Failed to import PDF")


@app.post("/api/import-json", response_model=ImportResult)
async def import_json(questions_json: List[QuestionCreate]):
    """
    Import questions from JSON array.

    Args:
        questions_json: List of question data

    Returns:
        ImportResult with counts
    """
    try:
        questions = [q.dict() for q in questions_json]

        # Deduplicate internally
        deduped = deduplicate_questions(questions)
        duplicates_removed = len(questions) - len(deduped)

        # Deduplicate against DB
        existing = database.get_all_questions()
        final = deduplicate_against_db(deduped, existing)

        # Import questions
        imported_count = 0
        for q in final:
            question_id = database.insert_question(
                question=q["question"],
                options=q["options"],
                correct_answer=q["correct_answer"],
                explanation=q["explanation"],
                tags=q.get("tags", []),
                difficulty=q.get("difficulty", "medium"),
                source_file=q.get("source_file"),
            )
            if question_id:
                imported_count += 1

        return ImportResult(
            total_extracted=len(questions),
            duplicates_removed=duplicates_removed,
            imported=imported_count,
            source_file="json_import",
        )
    except Exception as e:
        logger.error(f"Error importing JSON: {e}")
        raise HTTPException(status_code=500, detail="Failed to import questions")


@app.get("/api/export")
async def export_questions():
    """
    Export all questions as JSON.

    Returns:
        JSON file with all questions
    """
    try:
        questions = database.get_all_questions()

        # Convert to serializable format
        export_data = [
            {
                "id": q["id"],
                "question": q["question"],
                "options": q["options"],
                "correct_answer": q["correct_answer"],
                "explanation": q["explanation"],
                "tags": q["tags"],
                "difficulty": q["difficulty"],
                "source_file": q["source_file"],
            }
            for q in questions
        ]

        # Write to temp file
        temp_file = "/tmp/sqe_questions_export.json"
        with open(temp_file, "w") as f:
            json.dump(export_data, f, indent=2)

        return FileResponse(
            path=temp_file,
            filename=f"sqe_questions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        )
    except Exception as e:
        logger.error(f"Error exporting questions: {e}")
        raise HTTPException(status_code=500, detail="Failed to export questions")


# ============================================================================
# Progress Reset Endpoint
# ============================================================================

@app.post("/api/reset-progress")
async def reset_progress():
    """
    Reset all spaced repetition progress.

    WARNING: This resets all review history!

    Returns:
        Success message
    """
    try:
        database.reset_progress()
        return {"status": "success", "message": "Progress reset"}
    except Exception as e:
        logger.error(f"Error resetting progress: {e}")
        raise HTTPException(status_code=500, detail="Failed to reset progress")


# ============================================================================
# Frontend Static File Serving
# ============================================================================

# Get the directory containing this file
BACKEND_DIR = Path(__file__).parent
PROJECT_DIR = BACKEND_DIR.parent
FRONTEND_DIR = PROJECT_DIR / "frontend"

# Mount static assets
assets_dir = FRONTEND_DIR / "dist" / "assets"
if assets_dir.exists():
    app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")


@app.get("/")
async def serve_frontend():
    """Serve the frontend index.html"""
    index_file = FRONTEND_DIR / "dist" / "index.html"
    if index_file.exists():
        return FileResponse(path=str(index_file))
    return JSONResponse({"error": "Frontend not built"}, status_code=404)


@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """
    Catch-all route for SPA routing.

    Serves index.html for all non-API routes to allow client-side routing.
    """
    # Don't catch API routes
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")

    index_file = FRONTEND_DIR / "dist" / "index.html"
    if index_file.exists():
        return FileResponse(path=str(index_file))

    raise HTTPException(status_code=404, detail="Not found")


# ============================================================================
# Health Check Endpoint
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "service": "sqe-question-bank-api"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

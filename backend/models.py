"""
Pydantic models for SQE Question Bank API
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class QuestionCreate(BaseModel):
    """Model for creating a new question"""
    question: str = Field(..., description="Question text")
    options: List[str] = Field(..., description="List of answer options (A, B, C, D, etc)")
    correct_answer: str = Field(..., description="The correct answer letter (A, B, C, D, etc)")
    explanation: str = Field(..., description="Explanation for the correct answer")
    tags: List[str] = Field(default_factory=list, description="Topic tags")
    difficulty: Optional[str] = Field(default="medium", description="Difficulty level: easy, medium, hard")
    source_file: Optional[str] = Field(default=None, description="Source PDF filename")


class QuestionOut(BaseModel):
    """Model for returning a question with all fields"""
    id: int
    question: str
    options: List[str]
    correct_answer: str
    explanation: str
    tags: List[str]
    difficulty: str
    source_file: Optional[str]

    # Spaced repetition fields
    last_reviewed: Optional[datetime] = None
    next_review: Optional[datetime] = None
    interval: int = Field(default=0, description="Days until next review")
    ease_factor: float = Field(default=2.5, description="SM-2 ease factor")
    repetitions: int = Field(default=0, description="Number of successful repetitions")
    total_attempts: int = Field(default=0, description="Total review attempts")
    correct_attempts: int = Field(default=0, description="Correct review attempts")

    # UI state
    bookmarked: bool = Field(default=False, description="Bookmarked by user")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReviewRequest(BaseModel):
    """Model for submitting a review/answer"""
    quality: int = Field(..., ge=0, le=5, description="Quality rating 0-5")
    selected_answer: str = Field(..., description="The answer selected by user")


class TopicAccuracy(BaseModel):
    """Topic accuracy breakdown"""
    topic: str
    correct: int
    total: int
    accuracy: float


class DailyProgress(BaseModel):
    """Daily progress record"""
    date: str  # ISO format YYYY-MM-DD
    reviewed: int
    correct: int
    accuracy: float


class ReviewForecast(BaseModel):
    """Review forecast for upcoming days"""
    date: str  # ISO format YYYY-MM-DD
    due_count: int


class DashboardStats(BaseModel):
    """Dashboard statistics model"""
    total_questions: int
    due_today: int
    learned: int = Field(description="Questions reviewed at least once")
    new_count: int = Field(description="Never reviewed questions")
    accuracy: float = Field(description="Overall accuracy percentage")
    streak: int = Field(description="Days with reviews (current streak)")
    weak_topics: List[str] = Field(description="Topics with <70% accuracy")
    topic_breakdown: List[TopicAccuracy]
    daily_progress: List[DailyProgress] = Field(description="Last 30 days")
    review_forecast: List[ReviewForecast] = Field(description="Next 7 days")


class ImportResult(BaseModel):
    """Result of an import operation"""
    total_extracted: int = Field(description="Questions extracted from source")
    duplicates_removed: int = Field(description="Duplicates found and removed")
    imported: int = Field(description="Questions actually imported")
    source_file: str = Field(description="Source filename")


class TagStats(BaseModel):
    """Tag statistics"""
    tag: str
    count: int


class SourceStats(BaseModel):
    """Source file statistics"""
    source: str
    count: int

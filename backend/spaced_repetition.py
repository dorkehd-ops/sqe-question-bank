"""
SM-2 Spaced Repetition Algorithm Implementation

Based on the SuperMemo 2 algorithm by Piotr Wozniak.
Reference: https://www.supermemo.com/en/archives1990-2015/english/ol/2algorithm.htm
"""

from datetime import datetime, timedelta


def sm2(
    quality: int,
    repetitions: int,
    interval: int,
    ease_factor: float,
) -> tuple[int, int, float, datetime]:
    """
    SM-2 algorithm for spaced repetition scheduling.

    Args:
        quality: User's assessment (0-5):
            - 0: Complete blackout, answer incorrect
            - 1: Black out, answer incorrect
            - 2: Very hard/incorrect, requires rethinking
            - 3: Correct answer with serious difficulty
            - 4: Correct answer with some difficulty
            - 5: Perfect response
        repetitions: Number of previous successful repetitions
        interval: Days since last review
        ease_factor: Ease factor (difficulty multiplier), default 2.5

    Returns:
        Tuple of (new_repetitions, new_interval, new_ease_factor, next_review_date)
    """

    # If quality is below 3, reset progress
    if quality < 3:
        new_repetitions = 0
        new_interval = 1
        new_ease_factor = max(1.3, ease_factor - 0.2)
        next_review = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        return new_repetitions, new_interval, new_ease_factor, next_review

    # Quality >= 3: progress in learning
    new_repetitions = repetitions + 1

    # Calculate new interval
    if new_repetitions == 1:
        new_interval = 1
    elif new_repetitions == 2:
        new_interval = 6
    else:
        new_interval = int(interval * ease_factor)

    # Calculate new ease factor
    # EF' = EF + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
    new_ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    new_ease_factor = max(1.3, new_ease_factor)  # Minimum ease factor is 1.3

    # Calculate next review date
    next_review = (datetime.now() + timedelta(days=new_interval)).strftime("%Y-%m-%d")

    return new_repetitions, new_interval, new_ease_factor, next_review


def is_due_for_review(next_review: datetime) -> bool:
    """
    Check if a question is due for review.

    Args:
        next_review: The scheduled next review datetime

    Returns:
        True if the review is due (next_review is now or in the past)
    """
    if next_review is None:
        return True
    return datetime.now() >= next_review


def get_days_until_review(next_review: datetime) -> int:
    """
    Get the number of days until a question is due for review.

    Args:
        next_review: The scheduled next review datetime

    Returns:
        Days until review (negative if overdue)
    """
    if next_review is None:
        return 0
    delta = next_review - datetime.now()
    return delta.days


def init_sr_values() -> dict:
    """
    Get initial spaced repetition values for a new question.

    Returns:
        Dictionary with initial SR field values
    """
    return {
        "last_reviewed": None,
        "next_review": None,
        "interval": 0,
        "ease_factor": 2.5,
        "repetitions": 0,
        "total_attempts": 0,
        "correct_attempts": 0,
    }

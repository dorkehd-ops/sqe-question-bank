"""
Deduplication module for question bank

Handles detection and removal of duplicate questions using text similarity.
"""

import re
import string
from difflib import SequenceMatcher
from typing import List, Dict, Any, Optional


def normalize_text(text: str) -> str:
    """
    Normalize text for comparison.

    Converts to lowercase, removes punctuation, and collapses whitespace.

    Args:
        text: Text to normalize

    Returns:
        Normalized text
    """
    if not text:
        return ""

    # Convert to lowercase
    text = text.lower()

    # Remove punctuation
    text = text.translate(str.maketrans("", "", string.punctuation))

    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def text_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts using SequenceMatcher.

    Args:
        text1: First text
        text2: Second text

    Returns:
        Similarity ratio between 0 and 1
    """
    normalized1 = normalize_text(text1)
    normalized2 = normalize_text(text2)

    return SequenceMatcher(None, normalized1, normalized2).ratio()


def deduplicate_questions(
    questions: List[Dict[str, Any]],
    threshold: float = 0.90,
) -> List[Dict[str, Any]]:
    """
    Remove duplicates from a list of questions using 3-pass deduplication.

    Pass 1: Exact match on normalized question text
    Pass 2: Fuzzy match on question text with threshold >= 0.90
    Pass 3: Explanation similarity >= 0.95 AND question similarity >= 0.70

    When duplicates are found, keeps the version with longer explanation.

    Args:
        questions: List of question dictionaries
        threshold: Similarity threshold for fuzzy matching (default 0.90)

    Returns:
        Deduplicated list of questions
    """
    if not questions:
        return []

    deduplicated = []
    seen = set()

    for current_q in questions:
        current_question = current_q.get("question", "")
        current_explanation = current_q.get("explanation", "")
        current_normalized = normalize_text(current_question)

        is_duplicate = False

        # Pass 1: Exact normalized match
        for seen_q in deduplicated:
            seen_normalized = normalize_text(seen_q.get("question", ""))

            if current_normalized == seen_normalized:
                # Found duplicate - keep the one with longer explanation
                if len(current_explanation) > len(seen_q.get("explanation", "")):
                    deduplicated.remove(seen_q)
                    deduplicated.append(current_q)
                is_duplicate = True
                break

        if is_duplicate:
            continue

        # Pass 2: Fuzzy match on question text
        for seen_q in deduplicated:
            similarity = text_similarity(current_question, seen_q.get("question", ""))

            if similarity >= threshold:
                # Found fuzzy duplicate
                if len(current_explanation) > len(seen_q.get("explanation", "")):
                    deduplicated.remove(seen_q)
                    deduplicated.append(current_q)
                is_duplicate = True
                break

        if is_duplicate:
            continue

        # Pass 3: Explanation match >= 95% AND question match >= 70%
        for seen_q in deduplicated:
            explanation_similarity = text_similarity(current_explanation, seen_q.get("explanation", ""))
            question_similarity = text_similarity(current_question, seen_q.get("question", ""))

            if explanation_similarity >= 0.95 and question_similarity >= 0.70:
                # Found duplicate via explanation
                if len(current_explanation) > len(seen_q.get("explanation", "")):
                    deduplicated.remove(seen_q)
                    deduplicated.append(current_q)
                is_duplicate = True
                break

        if not is_duplicate:
            deduplicated.append(current_q)

    return deduplicated


def deduplicate_against_db(
    new_questions: List[Dict[str, Any]],
    existing_questions: List[Dict[str, Any]],
    threshold: float = 0.90,
) -> List[Dict[str, Any]]:
    """
    Filter out questions that already exist in the database.

    Uses the same 3-pass deduplication logic to compare new questions
    against existing ones.

    Args:
        new_questions: Questions to import
        existing_questions: Questions already in database
        threshold: Similarity threshold for fuzzy matching

    Returns:
        List of new questions that aren't already in the database
    """
    if not new_questions:
        return []

    if not existing_questions:
        return new_questions

    filtered = []

    for new_q in new_questions:
        new_question = new_q.get("question", "")
        new_explanation = new_q.get("explanation", "")
        new_normalized = normalize_text(new_question)

        is_duplicate = False

        # Pass 1: Exact normalized match
        for existing_q in existing_questions:
            existing_normalized = normalize_text(existing_q.get("question", ""))

            if new_normalized == existing_normalized:
                is_duplicate = True
                break

        if is_duplicate:
            continue

        # Pass 2: Fuzzy match on question text
        for existing_q in existing_questions:
            similarity = text_similarity(new_question, existing_q.get("question", ""))

            if similarity >= threshold:
                is_duplicate = True
                break

        if is_duplicate:
            continue

        # Pass 3: Explanation match >= 95% AND question match >= 70%
        for existing_q in existing_questions:
            existing_explanation = existing_q.get("explanation", "")
            explanation_similarity = text_similarity(new_explanation, existing_explanation)
            question_similarity = text_similarity(new_question, existing_q.get("question", ""))

            if explanation_similarity >= 0.95 and question_similarity >= 0.70:
                is_duplicate = True
                break

        if not is_duplicate:
            filtered.append(new_q)

    return filtered

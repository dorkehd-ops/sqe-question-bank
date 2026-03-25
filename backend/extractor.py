"""
PDF question extractor for SQE question banks

Uses OCR to extract questions from screenshot-based PDF documents.
Handles page classification, image processing, and text extraction.
"""

import re
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime

try:
    from pdf2image import convert_from_path
    HAS_PDF2IMAGE = True
except ImportError:
    HAS_PDF2IMAGE = False

try:
    import pytesseract
    from PIL import Image
    HAS_PYTESSERACT = True
except ImportError:
    HAS_PYTESSERACT = False


logger = logging.getLogger(__name__)


class PDFExtractionError(Exception):
    """Custom exception for PDF extraction errors"""
    pass


def extract_text_from_pdf(pdf_path: str) -> List[str]:
    """
    Extract text from PDF using OCR.

    Converts PDF pages to images and uses Tesseract to extract text.
    Processes in batches of 20 pages to manage memory.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of text strings, one per page

    Raises:
        PDFExtractionError: If PDF extraction fails
    """
    if not HAS_PDF2IMAGE:
        raise PDFExtractionError(
            "pdf2image not installed. Install with: pip install pdf2image"
        )

    if not HAS_PYTESSERACT:
        raise PDFExtractionError(
            "pytesseract not installed. Install with: pip install pytesseract pillow"
        )

    try:
        # Convert PDF pages to images (batch processing for memory efficiency)
        # Lower DPI to save memory
        images = convert_from_path(pdf_path, dpi=150)
        logger.info(f"Converted {len(images)} pages from {pdf_path}")

        # Extract text from each image
        all_text = []
        batch_size = 20

        for i in range(0, len(images), batch_size):
            batch = images[i : i + batch_size]
            logger.info(f"Processing batch {i // batch_size + 1} ({len(batch)} pages)")

            for image in batch:
                try:
                    text = pytesseract.image_to_string(image)
                    all_text.append(text)
                except Exception as e:
                    logger.warning(f"OCR failed for page {i + len(all_text)}: {e}")
                    all_text.append("")

        return all_text

    except Exception as e:
        raise PDFExtractionError(f"Failed to extract text from PDF: {e}")


def clean_ocr_text(text: str) -> str:
    """
    Clean OCR text by removing artifacts and headers.

    Removes:
    - SQE headers ("SQE1 Practice Questions - ...")
    - Copyright symbols (©) and special artifacts
    - Excessive whitespace

    Args:
        text: Raw OCR text

    Returns:
        Cleaned text
    """
    if not text:
        return ""

    # Remove SQE header patterns
    text = re.sub(r"SQE1 Practice Questions.*?\n", "", text, flags=re.IGNORECASE)
    text = re.sub(r"SQE Question Bank.*?\n", "", text, flags=re.IGNORECASE)

    # Remove copyright symbols and artifacts
    text = text.replace("©", "").replace("°", "").replace("«", "").replace("»", "")

    # Clean up excessive whitespace
    text = re.sub(r"\n\n\n+", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def classify_page(text: str) -> str:
    """
    Classify a page as question, answer, or continuation.

    Classification:
    - "question": Contains "Submit Answer", "A.", "B.", "C.", "D.", or option lines
    - "answer": Contains "correct answer is", "Incorrect", "Correct", or "Next Question"
    - "continuation": Overflow text from previous page

    Args:
        text: Page text

    Returns:
        Page type: "question", "answer", or "continuation"
    """
    text_lower = text.lower()

    # Check for question page indicators
    if any(pattern in text_lower for pattern in [
        "submit answer",
        "o a.",
        "o b.",
        "o c.",
        "o d.",
    ]) or re.search(r"^[A-D]\.", text, re.MULTILINE):
        return "question"

    # Check for answer page indicators
    if any(pattern in text_lower for pattern in [
        "correct answer is",
        "the correct answer",
        "incorrect",
        "next question",
    ]):
        return "answer"

    # Default to continuation
    return "continuation"


def extract_question_text(text: str) -> str:
    """
    Extract question text (everything before the first option).

    Args:
        text: Question page text

    Returns:
        Question text
    """
    # Find the first option line
    option_match = re.search(r"^[A-D]\.", text, re.MULTILINE)

    if option_match:
        question_text = text[: option_match.start()].strip()
    else:
        question_text = text.strip()

    return question_text


def extract_options(text: str) -> List[str]:
    """
    Extract answer options from question text.

    Parses lines like "A. Option text" or "O A. Option text" (OCR artifact).
    Handles multi-line options by collecting continuation lines.

    Args:
        text: Question page text

    Returns:
        List of option texts
    """
    options = []
    current_option = None
    current_letter = None

    lines = text.split("\n")

    for line in lines:
        line = line.strip()

        if not line:
            continue

        # Match option starts: "A. text" or "O A. text" (OCR'd as O for ©)
        match = re.match(r"^[O©]?\s*([A-D])\.\s*(.*)$", line)

        if match:
            # Save previous option
            if current_option:
                options.append(current_option)

            current_letter = match.group(1)
            current_option = match.group(2).strip()
        elif current_option and line and not re.match(r"^[A-D]\.", line):
            # Continuation of current option
            current_option += " " + line

    # Don't forget the last option
    if current_option:
        options.append(current_option)

    return options


def extract_correct_answer(text: str) -> Optional[str]:
    """
    Extract the correct answer letter from answer page text.

    Looks for patterns like:
    - "The correct/best answer is X"
    - "Correct answer: X"

    Args:
        text: Answer page text

    Returns:
        Correct answer letter (A, B, C, D) or None if not found
    """
    text_lower = text.lower()

    # Try various patterns
    patterns = [
        r"correct.*?answer.*?(?:is|:)?\s*([A-D])",
        r"(?:the\s+)?best\s+answer.*?(?:is|:)?\s*([A-D])",
        r"answer.*?:\s*([A-D])",
    ]

    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            return match.group(1).upper()

    # Fallback: look for just a letter on its own line after "correct"
    if "correct" in text_lower:
        # Find "correct" and look for next isolated letter
        lines = text.split("\n")
        correct_idx = None

        for i, line in enumerate(lines):
            if "correct" in line.lower():
                correct_idx = i
                break

        if correct_idx is not None:
            for i in range(correct_idx + 1, min(correct_idx + 5, len(lines))):
                line = lines[i].strip()
                if re.match(r"^[A-D]$", line):
                    return line

    return None


def extract_explanation(text: str) -> str:
    """
    Extract explanation from answer page.

    Gets everything after "correct answer is X" line, before "Next Question".

    Args:
        text: Answer page text

    Returns:
        Explanation text
    """
    # Find the correct answer line
    answer_match = re.search(
        r"correct.*?answer.*?(?:is|:)?\s*[A-D]",
        text,
        re.IGNORECASE
    )

    if answer_match:
        explanation = text[answer_match.end():].strip()
    else:
        explanation = text.strip()

    # Remove "Next Question" section
    next_match = re.search(r"next\s+question", explanation, re.IGNORECASE)
    if next_match:
        explanation = explanation[: next_match.start()].strip()

    # Clean up multiple newlines
    explanation = re.sub(r"\n\n+", "\n\n", explanation)

    return explanation


def merge_page_with_continuation(
    pages: List[str],
    main_idx: int,
    continuation_idx: int,
) -> str:
    """
    Merge a continuation page with its associated question or answer page.

    Args:
        pages: List of all page texts
        main_idx: Index of main page (question or answer)
        continuation_idx: Index of continuation page

    Returns:
        Merged text
    """
    main_text = pages[main_idx]
    continuation_text = pages[continuation_idx]

    # Append continuation text to main
    return main_text + "\n" + continuation_text


def extract_questions_from_pdf(pdf_path: str) -> List[Dict[str, Any]]:
    """
    Extract questions from a PDF file.

    Assumes each question is 2 pages:
    - Page 1: Question + options + "Submit Answer"
    - Page 2: Answer reveal + "Incorrect/Correct" + explanation + "Next Question"

    Handles continuation pages that overflow options or explanations.

    Args:
        pdf_path: Path to the PDF file

    Returns:
        List of question dictionaries

    Raises:
        PDFExtractionError: If extraction fails
    """
    # Extract text from PDF
    pages = extract_text_from_pdf(pdf_path)
    pages = [clean_ocr_text(p) for p in pages]

    # Classify pages
    page_types = [classify_page(p) for p in pages]

    logger.info(f"Page classification: {page_types}")

    questions = []
    i = 0

    while i < len(pages):
        # Look for question-answer pairs
        if i < len(pages) - 1 and page_types[i] == "question" and page_types[i + 1] == "answer":
            question_text = pages[i]
            answer_text = pages[i + 1]
            next_idx = i + 2

            # Handle continuation pages
            while next_idx < len(pages) and page_types[next_idx] == "continuation":
                if next_idx + 1 < len(pages) and page_types[next_idx + 1] == "answer":
                    # Continuation belongs to answer
                    answer_text = merge_page_with_continuation(pages, i + 1, next_idx)
                    next_idx += 1
                elif next_idx + 1 >= len(pages) or page_types[next_idx + 1] == "question":
                    # Continuation belongs to question
                    question_text = merge_page_with_continuation(pages, i, next_idx)
                    next_idx += 1
                else:
                    break

            # Extract question components
            question_clean = extract_question_text(question_text)
            options = extract_options(question_text)
            correct_answer = extract_correct_answer(answer_text)
            explanation = extract_explanation(answer_text)

            # Validate extraction
            if question_clean and options and correct_answer and len(options) >= 2:
                questions.append({
                    "question": question_clean,
                    "options": options,
                    "correct_answer": correct_answer,
                    "explanation": explanation,
                    "tags": [],  # Will be filled from filename
                    "difficulty": "medium",
                    "source_file": Path(pdf_path).name,
                })
                logger.info(f"Extracted question {len(questions)}")
            else:
                logger.warning(f"Invalid question at page {i}: missing components")

            i = next_idx
        else:
            i += 1

    logger.info(f"Extracted {len(questions)} questions from {pdf_path}")
    return questions


def auto_tag_from_filename(filename: str) -> List[str]:
    """
    Auto-generate tags from PDF filename.

    Removes common suffixes and extracts meaningful words.

    Args:
        filename: PDF filename

    Returns:
        List of tags
    """
    # Remove file extension
    name = Path(filename).stem

    # Remove common suffixes
    name = re.sub(r"MCQs?\s*pdf$", "", name, flags=re.IGNORECASE)
    name = re.sub(r"practice\s*questions$", "", name, flags=re.IGNORECASE)
    name = re.sub(r"questions$", "", name, flags=re.IGNORECASE)

    # Clean up
    name = name.strip()

    # Split on common delimiters
    tags = re.split(r"[_\-\s]+", name)

    # Filter out empty strings and very short tags
    tags = [tag for tag in tags if tag and len(tag) > 1]

    return tags

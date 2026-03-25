"""
Testing utilities for the SQE backend

Provides fixtures and helper functions for testing API endpoints and core functionality.
"""

import tempfile
import os
from pathlib import Path
from typing import Dict, Any, List

import database


def create_test_db() -> str:
    """
    Create a temporary test database.

    Returns:
        Path to the test database file
    """
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    database.init_db(db_path)
    return db_path


def cleanup_test_db(db_path: str) -> None:
    """
    Clean up a test database.

    Args:
        db_path: Path to the test database
    """
    if os.path.exists(db_path):
        os.remove(db_path)


def create_test_question(
    db_path: str,
    question: str = "Test question?",
    options: List[str] = None,
    correct_answer: str = "A",
    explanation: str = "Test explanation",
    tags: List[str] = None,
    difficulty: str = "medium",
    source_file: str = "test.pdf",
) -> int:
    """
    Create a test question in the database.

    Args:
        db_path: Path to the test database
        question: Question text
        options: Answer options
        correct_answer: Correct answer letter
        explanation: Explanation text
        tags: Topic tags
        difficulty: Difficulty level
        source_file: Source file

    Returns:
        Question ID
    """
    if options is None:
        options = ["A. Option 1", "B. Option 2", "C. Option 3", "D. Option 4"]

    if tags is None:
        tags = ["test-topic"]

    question_id = database.insert_question(
        question=question,
        options=options,
        correct_answer=correct_answer,
        explanation=explanation,
        tags=tags,
        difficulty=difficulty,
        source_file=source_file,
        db_path=db_path,
    )

    return question_id


def create_sample_questions(db_path: str, count: int = 5) -> List[int]:
    """
    Create multiple sample questions for testing.

    Args:
        db_path: Path to the test database
        count: Number of questions to create

    Returns:
        List of question IDs
    """
    question_ids = []

    for i in range(count):
        q_id = create_test_question(
            db_path=db_path,
            question=f"Test question {i+1}?",
            tags=[f"topic-{i % 3}"],
            difficulty=["easy", "medium", "hard"][i % 3],
        )
        if q_id:
            question_ids.append(q_id)

    return question_ids


class TestClient:
    """Test client for API testing without running a server"""

    def __init__(self, db_path: str):
        """
        Initialize test client.

        Args:
            db_path: Path to the test database
        """
        self.db_path = db_path

    def get_questions(self, **kwargs) -> List[Dict[str, Any]]:
        """Get questions with filters"""
        return database.get_all_questions(**kwargs)

    def get_question(self, question_id: int) -> Dict[str, Any]:
        """Get a single question"""
        return database.get_question_by_id(question_id, self.db_path)

    def create_question(self, **kwargs) -> int:
        """Create a question"""
        return create_test_question(self.db_path, **kwargs)

    def delete_question(self, question_id: int) -> bool:
        """Delete a question"""
        return database.delete_question(question_id, self.db_path)

    def toggle_bookmark(self, question_id: int) -> bool:
        """Toggle bookmark"""
        return database.toggle_bookmark(question_id, self.db_path)

    def review_question(
        self, question_id: int, quality: int, selected_answer: str
    ) -> Dict[str, Any]:
        """
        Review a question (simulate spaced repetition).

        Args:
            question_id: Question ID
            quality: Quality rating (0-5)
            selected_answer: Selected answer

        Returns:
            Updated question
        """
        from spaced_repetition import sm2

        question = self.get_question(question_id)
        if not question:
            return None

        # Check if answer is correct
        is_correct = selected_answer.upper() == question["correct_answer"].upper()

        # Apply SM-2
        new_reps, new_interval, new_ef, next_review = sm2(
            quality=quality,
            repetitions=question["repetitions"],
            interval=question["interval"],
            ease_factor=question["ease_factor"],
        )

        # Log review
        database.log_review(
            question_id=question_id,
            quality=quality,
            selected_answer=selected_answer,
            is_correct=is_correct,
            interval_before=question["interval"],
            repetitions_before=question["repetitions"],
            ease_factor_before=question["ease_factor"],
            interval_after=new_interval,
            repetitions_after=new_reps,
            ease_factor_after=new_ef,
            db_path=self.db_path,
        )

        # Update question
        database.update_question_review(
            question_id=question_id,
            quality=quality,
            new_interval=new_interval,
            new_repetitions=new_reps,
            new_ease_factor=new_ef,
            next_review=next_review,
            db_path=self.db_path,
        )

        return self.get_question(question_id)

    def get_dashboard(self) -> Dict[str, Any]:
        """Get dashboard statistics"""
        return {
            "total_questions": database.get_total_questions(self.db_path),
            "due_today": database.get_due_count(self.db_path),
            "learned": database.get_learned_questions(self.db_path),
            "new_count": database.get_new_questions_count(self.db_path),
            "accuracy": database.get_accuracy(self.db_path),
            "streak": database.get_streak(self.db_path),
            "topic_breakdown": database.get_topic_stats(self.db_path),
        }


def print_test_summary(test_results: Dict[str, bool]) -> None:
    """
    Print a summary of test results.

    Args:
        test_results: Dictionary of test names and results
    """
    total = len(test_results)
    passed = sum(1 for v in test_results.values() if v)
    failed = total - passed

    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)

    for test_name, result in test_results.items():
        status = "PASS" if result else "FAIL"
        symbol = "✓" if result else "✗"
        print(f"{symbol} {test_name}: {status}")

    print("=" * 60)
    print(f"Total: {total} | Passed: {passed} | Failed: {failed}")
    print("=" * 60 + "\n")

    return failed == 0


# Example usage for manual testing
if __name__ == "__main__":
    print("Creating test database...")
    test_db = create_test_db()

    try:
        print("Initializing test client...")
        client = TestClient(test_db)

        print("Creating sample questions...")
        q_ids = create_sample_questions(test_db, count=3)
        print(f"Created {len(q_ids)} questions")

        print("\nTesting dashboard...")
        dashboard = client.get_dashboard()
        print(f"Total questions: {dashboard['total_questions']}")
        print(f"Accuracy: {dashboard['accuracy']:.2f}%")

        print("\nTesting review...")
        if q_ids:
            q = client.review_question(q_ids[0], quality=4, selected_answer="A")
            print(f"Reviewed question {q_ids[0]}")
            print(f"New interval: {q['interval']} days")
            print(f"Repetitions: {q['repetitions']}")

        print("\n✓ Test utilities working correctly")

    finally:
        print("\nCleaning up...")
        cleanup_test_db(test_db)
        print("Done!")

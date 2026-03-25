"""
Sample data loader for testing the SQE backend

Provides utility functions to populate the database with sample questions
for development and testing purposes.
"""

import json
from typing import List, Dict, Any
import database


def get_sample_questions() -> List[Dict[str, Any]]:
    """
    Get a list of sample SQE-style questions for testing.

    Returns:
        List of sample question dictionaries
    """
    return [
        {
            "question": "Which of the following best describes the role of a solicitor in the English legal system?",
            "options": [
                "A. To represent clients in the Court of Appeal only",
                "B. To provide legal advice and representation to clients across various areas of law",
                "C. To interpret and create legislation",
                "D. To preside over court proceedings",
            ],
            "correct_answer": "B",
            "explanation": "Solicitors in England provide legal advice and representation to clients across various areas of law, including conveyancing, commercial work, and litigation. While solicitors can now appear in higher courts with higher rights of audience, they traditionally represented clients in lower courts, with barristers handling higher court work.",
            "tags": ["legal-profession", "solicitors", "basics"],
            "difficulty": "easy",
            "source_file": "sample_basics.pdf",
        },
        {
            "question": "In the context of contract law, what does 'consideration' mean?",
            "options": [
                "A. The contemplation or thought given by a judge when making a decision",
                "B. Something of value exchanged between parties to a contract",
                "C. The careful deliberation of legal arguments",
                "D. A request for reconsideration of a previous judgment",
            ],
            "correct_answer": "B",
            "explanation": "In contract law, consideration refers to something of value that is exchanged between parties. It can be money, goods, services, or a promise. Both parties must provide consideration for a contract to be valid and enforceable.",
            "tags": ["contract-law", "consideration", "fundamentals"],
            "difficulty": "easy",
            "source_file": "sample_contract_law.pdf",
        },
        {
            "question": "Which of the following statements regarding statutory interpretation is correct?",
            "options": [
                "A. The plain language approach always takes precedence over contextual interpretation",
                "B. Courts may only consider the words used in the statute, never the background or purpose",
                "C. The mischief rule allows courts to look beyond the plain words to understand Parliament's intent",
                "D. Parliamentary travaux préparatoires are the primary tool in modern statutory interpretation",
            ],
            "correct_answer": "C",
            "explanation": "The mischief rule is one of the established approaches to statutory interpretation that allows courts to look beyond the plain words of the statute to understand the mischief (problem) Parliament was trying to remedy. This enables a more contextual understanding of legislative intent. While the plain language approach is important, courts also consider context and purpose.",
            "tags": ["statutory-interpretation", "legislation", "advanced"],
            "difficulty": "medium",
            "source_file": "sample_statutory.pdf",
        },
        {
            "question": "In tort law, what must a claimant prove to establish negligence?",
            "options": [
                "A. Only that the defendant's actions caused harm",
                "B. A duty of care existed, it was breached, and damage resulted",
                "C. The defendant acted intentionally to cause harm",
                "D. The defendant failed to exercise any care whatsoever",
            ],
            "correct_answer": "B",
            "explanation": "To establish negligence, a claimant must prove three essential elements: (1) the defendant owed a duty of care to the claimant, (2) the defendant breached that duty, and (3) the breach caused the claimant damage. This is the foundational test in tort law, established in Donoghue v Stevenson.",
            "tags": ["tort-law", "negligence", "fundamentals"],
            "difficulty": "easy",
            "source_file": "sample_tort_law.pdf",
        },
        {
            "question": "Which of the following best explains the doctrine of precedent in English law?",
            "options": [
                "A. All courts must follow the decisions of lower courts",
                "B. Courts are bound by the decisions of superior courts on points of law",
                "C. Judges may ignore previous decisions if they believe them to be wrong",
                "D. Only the Supreme Court's decisions are binding in any case",
            ],
            "correct_answer": "B",
            "explanation": "The doctrine of precedent (stare decisis) means that courts are bound by the decisions of superior courts on points of law. Lower courts must follow decisions from higher courts, and appellate courts are generally bound by their own previous decisions. This creates consistency and predictability in the legal system.",
            "tags": ["legal-system", "precedent", "fundamentals"],
            "difficulty": "easy",
            "source_file": "sample_legal_system.pdf",
        },
        {
            "question": "In equity, what is the significance of the doctrine of 'clean hands'?",
            "options": [
                "A. A party seeking equitable relief must not have acted unconscionably",
                "B. Only those who have never committed a crime can seek equitable relief",
                "C. A defendant must be physically clean when appearing in court",
                "D. Equitable relief is only available if both parties are morally perfect",
            ],
            "correct_answer": "A",
            "explanation": "The doctrine of 'clean hands' is an equitable principle that means a party seeking equitable relief must not have acted unconscionably or with impropriety in relation to the matter in question. Courts will refuse equitable remedies to parties who have engaged in unfair or unethical conduct.",
            "tags": ["equity", "equitable-principles", "advanced"],
            "difficulty": "medium",
            "source_file": "sample_equity.pdf",
        },
        {
            "question": "Which of the following correctly describes a breach of fiduciary duty?",
            "options": [
                "A. Any failure by a trustee to manage trust property",
                "B. When a fiduciary acts for their own benefit in a way that conflicts with their duty to the beneficiary",
                "C. When a beneficiary questions the trustee's decisions",
                "D. Any delay in distributing trust property to beneficiaries",
            ],
            "correct_answer": "B",
            "explanation": "A breach of fiduciary duty occurs when someone in a fiduciary position (such as a trustee, agent, or director) acts in their own interest or for the benefit of a third party in a way that conflicts with their duty to the person they are supposed to benefit. Fiduciaries must act in the best interests of the beneficiary.",
            "tags": ["equity", "fiduciary-duty", "trusts"],
            "difficulty": "medium",
            "source_file": "sample_equity.pdf",
        },
        {
            "question": "What is the primary effect of a restrictive covenant in land law?",
            "options": [
                "A. It prevents all transfers of property",
                "B. It restricts the use or enjoyment of land and can bind successors in title",
                "C. It automatically increases property value",
                "D. It gives the local council control over property use",
            ],
            "correct_answer": "B",
            "explanation": "A restrictive covenant is an obligation that restricts how land can be used or what activities can be carried out on it. If properly registered, it can bind not only the original parties but also successors in title. Common examples include covenants preventing the use of land for business purposes or restricting building on the property.",
            "tags": ["land-law", "covenants", "property-rights"],
            "difficulty": "medium",
            "source_file": "sample_land_law.pdf",
        },
    ]


def load_sample_data(db_path: str = None) -> int:
    """
    Load sample questions into the database.

    Args:
        db_path: Optional override for database path

    Returns:
        Number of questions loaded
    """
    # Initialize database
    database.init_db(db_path)

    # Get sample questions
    samples = get_sample_questions()

    # Insert each question
    loaded = 0
    for q in samples:
        question_id = database.insert_question(
            question=q["question"],
            options=q["options"],
            correct_answer=q["correct_answer"],
            explanation=q["explanation"],
            tags=q["tags"],
            difficulty=q["difficulty"],
            source_file=q["source_file"],
            db_path=db_path,
        )
        if question_id:
            loaded += 1
            print(f"Loaded: {q['question'][:50]}...")

    print(f"\nSuccessfully loaded {loaded} sample questions")
    return loaded


if __name__ == "__main__":
    # Load sample data
    load_sample_data()

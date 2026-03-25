#!/usr/bin/env python3
"""
Import questions from PDF files into the SQE Question Bank.

Usage:
    python scripts/import_pdf.py <pdf_path> [--tag "Topic Name"]
    python scripts/import_pdf.py --all <directory>
    python scripts/import_pdf.py --json <json_file>
"""
import sys
import os
import argparse
import glob
import json

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

from extractor import extract_questions_from_pdf
from deduplicate import deduplicate_questions, deduplicate_against_db
import database


def import_single_pdf(path: str, tag: str = "") -> dict:
    """Import a single PDF and return stats."""
    print(f"\n{'='*60}")
    print(f"Importing: {os.path.basename(path)}")
    print(f"{'='*60}")

    raw = extract_questions_from_pdf(path, tag)
    total = len(raw)
    print(f"  Extracted: {total} questions")

    deduped = deduplicate_questions(raw)
    print(f"  After internal dedup: {len(deduped)} (removed {total - len(deduped)})")

    conn = database.get_connection()
    existing = database.get_all_questions()
    truly_new = deduplicate_against_db(deduped, existing)
    print(f"  New (not in DB): {len(truly_new)}")

    for q in truly_new:
        database.insert_question(conn, q)
    conn.commit()
    conn.close()

    print(f"  Imported: {len(truly_new)} questions")
    return {"file": os.path.basename(path), "extracted": total, "imported": len(truly_new)}


def import_json_file(path: str) -> dict:
    """Import questions from a JSON file."""
    print(f"\nImporting JSON: {path}")
    with open(path) as f:
        questions = json.load(f)

    total = len(questions)
    deduped = deduplicate_questions(questions)

    conn = database.get_connection()
    existing = database.get_all_questions()
    truly_new = deduplicate_against_db(deduped, existing)

    for q in truly_new:
        database.insert_question(conn, q)
    conn.commit()
    conn.close()

    print(f"  Imported: {len(truly_new)} / {total} questions")
    return {"file": os.path.basename(path), "extracted": total, "imported": len(truly_new)}


def main():
    parser = argparse.ArgumentParser(description="Import SQE questions")
    parser.add_argument("path", help="PDF/JSON file path or directory (with --all)")
    parser.add_argument("--tag", default="", help="Topic tag for questions")
    parser.add_argument("--all", action="store_true", help="Import all PDFs in directory recursively")
    parser.add_argument("--json", action="store_true", help="Import from JSON file")
    args = parser.parse_args()

    database.init_db()

    if args.json:
        import_json_file(args.path)
    elif args.all:
        if not os.path.isdir(args.path):
            print(f"Error: {args.path} is not a directory")
            sys.exit(1)
        pdfs = sorted(glob.glob(os.path.join(args.path, "**", "*.pdf"), recursive=True))
        print(f"Found {len(pdfs)} PDF files")
        results = []
        for pdf in pdfs:
            try:
                r = import_single_pdf(pdf)
                results.append(r)
            except Exception as e:
                print(f"  ERROR: {e}")
                results.append({"file": os.path.basename(pdf), "error": str(e)})

        total_imported = sum(r.get("imported", 0) for r in results)
        print(f"\n{'='*60}\nSUMMARY: {total_imported} total imported\n{'='*60}")
        for r in results:
            print(f"  {r['file']}: {r.get('imported', 0)} imported" + (f" (ERROR: {r.get('error')})" if r.get('error') else ""))
    else:
        if not os.path.isfile(args.path):
            print(f"Error: {args.path} not found")
            sys.exit(1)
        import_single_pdf(args.path, args.tag)


if __name__ == "__main__":
    main()

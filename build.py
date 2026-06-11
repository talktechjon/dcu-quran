#!/usr/bin/env python3
"""
DCU Quran Translator — Unified Build Script

Rebuilding the database from source data files.
This script is idempotent: running it again will recreate the database.

Prerequisites:
    pip install -r requirements.txt

Usage:
    python build.py
"""

import os
import sys

# Ensure project root is on path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT_ROOT)

from engine.schema import init_db
from engine.ingest import ingest_verses, ingest_morphology
from engine.dcu_lexicon import init_lexicon
from engine.verse_web import build_graph
from engine.ingest_noun_translation import ingest_noun_translation

DATA_DIR = os.path.join(PROJECT_ROOT, "data")
DB_PATH = os.path.join(DATA_DIR, "quran_dcu.db")
VERSES_FILE = os.path.join(DATA_DIR, "6236_verses.txt")
TESSERACT_FILE = os.path.join(DATA_DIR, "memory_tesseract.txt")
NOUN_FILE = os.path.join(DATA_DIR, "quran_noun_translation.txt")


def check_source_files():
    """Verify all required source files exist."""
    missing = []
    for path in [VERSES_FILE, TESSERACT_FILE, NOUN_FILE]:
        if not os.path.exists(path):
            missing.append(path)
    if missing:
        print("[ERROR] Missing source files:")
        for m in missing:
            print(f"  - {m}")
        print("\nPlease ensure all source data files are in the data/ directory.")
        sys.exit(1)


def main():
    print("=" * 50)
    print("DCU Quran Translator — Database Build")
    print("=" * 50)
    print()

    # Check source files
    print("[1/6] Checking source files...")
    check_source_files()
    print("  [OK] All source files found.")

    # Remove old database if exists (for clean rebuild)
    if os.path.exists(DB_PATH):
        print("[2/6] Removing old database...")
        os.remove(DB_PATH)
        print("  [OK] Old database removed.")
    else:
        print("[2/6] No existing database. Fresh build.")

    # Initialize schema
    print("[3/6] Initializing database schema...")
    init_db(DB_PATH)
    print("  [OK] Schema created.")

    # Ingest verses
    print("[4/6] Ingesting 6236 verses...")
    ingest_verses(DB_PATH, VERSES_FILE)

    # Ingest morphology
    print("[5/6] Building morphology analysis...")
    ingest_morphology(DB_PATH)

    # Initialize DCU lexicon
    print("[6/6a] Initializing DCU lexicon...")
    init_lexicon(DB_PATH)

    # Build verse-web graph
    print("[6/6b] Building verse-web graph...")
    build_graph(DB_PATH, TESSERACT_FILE)

    # Ingest noun translation
    print("[6/6c] Ingesting noun-preserving translation...")
    ingest_noun_translation(DB_PATH, NOUN_FILE)

    print()
    print("=" * 50)
    print("Build complete!")
    print(f"Database: {DB_PATH}")
    print()
    print("Start the app:")
    print("  Web UI:  python -m ui.app")
    print("  CLI:     python -m engine.cli translate 1 1")
    print("=" * 50)


if __name__ == "__main__":
    main()

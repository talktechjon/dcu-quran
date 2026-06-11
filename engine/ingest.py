"""
DCU Quran Translator — Data Ingestion (Layer 1: SEED)
Reads uploaded knowledgebase files and populates SQLite.
"""

import os
import re
import sqlite3
import sys

# Add parent to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.schema import init_db
from engine.morphology import MorphologyEngine
from engine.dcu_lexicon import init_lexicon
from engine.verse_web import build_graph


def ingest_verses(db_path, verses_file):
    """Ingest the 6236 verses file (tab-separated: chapter:verse  ayah_ar)."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    inserted = 0
    skipped = 0
    with open(verses_file, 'r', encoding='utf-8') as f:
        first = True
        for line in f:
            line = line.strip()
            if not line:
                continue
            if first:
                first = False
                if line.lower().startswith("chapter"):
                    continue
            parts = line.split('\t')
            if len(parts) < 2:
                skipped += 1
                continue
            ref = parts[0].strip()
            text = parts[1].strip()
            m = re.match(r'(\d+):(\d+)', ref)
            if not m:
                skipped += 1
                continue
            surah = int(m.group(1))
            ayah = int(m.group(2))
            # Validate surah range
            if not (1 <= surah <= 114):
                skipped += 1
                continue
            # Simple plain text: strip tashkeel roughly
            plain = re.sub(r'[\u064B-\u065F\u0670\u0640]', '', text)
            cur.execute("""
                INSERT OR REPLACE INTO verses (surah, ayah, text_uthmani, text_plain)
                VALUES (?, ?, ?, ?)
            """, (surah, ayah, text, plain))
            inserted += 1

    conn.commit()
    conn.close()
    print(f"Ingested {inserted} verses, skipped {skipped} lines.")
    return inserted


def ingest_morphology(db_path, batch_size=500):
    """Run morphology engine over all verses and store results in bulk."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT id, text_uthmani FROM verses ORDER BY id")
    rows = cur.fetchall()
    conn.close()

    eng = MorphologyEngine(db_path)
    total = len(rows)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    for idx in range(0, total, batch_size):
        batch = rows[idx:idx+batch_size]
        bulk = eng.bulk_analyze(batch)
        cur.executemany("""
            INSERT OR REPLACE INTO morphology
            (verse_id, word_position, word_form, root, lemma, part_of_speech, features)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, bulk)
        conn.commit()
        print(f"  Morphology: {min(idx+batch_size, total)}/{total} verses processed...")
    conn.close()
    print(f"Morphology ingestion complete for {total} verses.")


def run_full_ingestion(db_path, verses_file, tesseract_file=None):
    print("Initializing database schema...")
    init_db(db_path)
    print("Ingesting verses...")
    ingest_verses(db_path, verses_file)
    print("Ingesting morphology...")
    ingest_morphology(db_path)
    print("Initializing DCU lexicon...")
    init_lexicon(db_path)
    print("Building verse-web graph...")
    build_graph(db_path, tesseract_file)
    print("All ingestion complete.")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db = os.path.join(base, "data", "quran_dcu.db")
    verses = os.path.join(base, "data", "6236_verses.txt")
    tesseract = os.path.join(base, "data", "memory_tesseract.txt")
    run_full_ingestion(db, verses, tesseract if os.path.exists(tesseract) else None)

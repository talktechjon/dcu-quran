"""
Ingest 'Quran with original NOUN.txt' into the verses table.
Format per line: chapter:ayah arabic_text - English translation
"""

import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine.schema import get_db_path


def ingest_noun_translation(db_path, noun_file):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Ensure column exists (idempotent for fresh DBs)
    try:
        cur.execute("ALTER TABLE verses ADD COLUMN text_noun_translation TEXT")
        conn.commit()
    except sqlite3.OperationalError:
        pass  # Column already exists

    updated = 0
    skipped = 0
    with open(noun_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            # Split on first occurrence of ' - ' (space-dash-space)
            parts = line.split(' - ', 1)
            if len(parts) != 2:
                skipped += 1
                continue
            left = parts[0].strip()
            translation = parts[1].strip()

            # left format: chapter:ayah arabic_text
            m = re.match(r'(\d+):(\d+)\s+(.+)', left)
            if not m:
                skipped += 1
                continue
            surah = int(m.group(1))
            ayah = int(m.group(2))

            cur.execute(
                "UPDATE verses SET text_noun_translation = ? WHERE surah = ? AND ayah = ?",
                (translation, surah, ayah)
            )
            if cur.rowcount:
                updated += 1
            else:
                skipped += 1

    conn.commit()
    conn.close()
    print(f"Noun-preserving translation: {updated} verses updated, {skipped} lines skipped.")
    return updated


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db = os.path.join(base, "data", "quran_dcu.db")
    file_path = os.path.join(base, "data", "quran_noun_translation.txt")
    ingest_noun_translation(db, file_path)

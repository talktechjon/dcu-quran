"""
DCU Quran Translator — Engine Tests
Verifies core pipeline with Surah 20:27 and 44:58.
"""

import os
import sys
import sqlite3
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.schema import init_db
from engine.ingest import ingest_verses, ingest_morphology
from engine.dcu_lexicon import init_lexicon, get_role, add_override
from engine.verse_web import build_graph, get_connected_verses
from engine.assembler import assemble_verse
from engine.morphology import MorphologyEngine

TEST_DB = "/home/td/dcu_quran/data/quran_dcu.db"


def _ensure_db():
    """Reuse the pre-built database; fall back to building if missing."""
    if not os.path.exists(TEST_DB):
        from engine.ingest import run_full_ingestion
        run_full_ingestion(TEST_DB, "/home/td/6236 verses.txt", "/home/td/Memory Tesseract.txt")


class TestDCUEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _ensure_db()
        # Reset any stale user overrides so tests start clean
        conn = sqlite3.connect(TEST_DB)
        cur = conn.cursor()
        cur.execute("DELETE FROM user_overrides WHERE root = 'l-s-n'")
        conn.commit()
        conn.close()

    def test_verse_exists_20_27(self):
        conn = sqlite3.connect(TEST_DB)
        cur = conn.cursor()
        cur.execute("SELECT text_uthmani FROM verses WHERE surah=20 AND ayah=27")
        row = cur.fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertIn("عُقْدَةً", row[0])

    def test_verse_exists_44_58(self):
        conn = sqlite3.connect(TEST_DB)
        cur = conn.cursor()
        cur.execute("SELECT text_uthmani FROM verses WHERE surah=44 AND ayah=58")
        row = cur.fetchone()
        conn.close()
        self.assertIsNotNone(row)
        self.assertIn("لِسَانِكَ", row[0])

    def test_morphology_20_27(self):
        eng = MorphologyEngine(TEST_DB)
        conn = sqlite3.connect(TEST_DB)
        cur = conn.cursor()
        cur.execute("SELECT text_uthmani FROM verses WHERE surah=20 AND ayah=27")
        text = cur.fetchone()[0]
        conn.close()
        results = eng.analyze_verse(text)
        roots = [r["root"] for r in results if r["root"]]
        self.assertIn("ʿ-q-d", roots)   # knot
        self.assertIn("l-s-n", roots)   # tongue/articulation
        # Note: f-q-h is in 20:28, not 20:27

    def test_lexicon_roles(self):
        self.assertEqual(get_role(TEST_DB, "l-s-n"), "articulation-bridge")
        self.assertEqual(get_role(TEST_DB, "f-q-h"), "penetrating-understanding")
        self.assertEqual(get_role(TEST_DB, "ʿ-q-d"), "knot-binding")

    def test_assemble_20_27(self):
        result = assemble_verse(TEST_DB, 20, 27)
        self.assertIsNotNone(result)
        self.assertIn("knot-binding", str(result["root_sequence"]))
        # functional_output should contain mapped roles
        self.assertTrue(len(result["functional_output"]) > 0)

    def test_assemble_44_58(self):
        result = assemble_verse(TEST_DB, 44, 58)
        self.assertIsNotNone(result)
        self.assertIn("articulation-bridge", str(result["root_sequence"]))

    def test_connected_verses(self):
        results = get_connected_verses(TEST_DB, 20, 27, max_hops=2, top_n=5)
        self.assertIsInstance(results, list)

    def test_user_override(self):
        add_override(TEST_DB, "l-s-n", "speech-organ-override", "test")
        role = get_role(TEST_DB, "l-s-n")
        self.assertEqual(role, "speech-organ-override")

    def test_verse_count(self):
        conn = sqlite3.connect(TEST_DB)
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM verses")
        count = cur.fetchone()[0]
        conn.close()
        self.assertGreaterEqual(count, 6200)


if __name__ == "__main__":
    unittest.main(verbosity=2)

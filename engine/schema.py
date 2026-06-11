"""
DCU Quran Translator — SQLite Schema
Creates all tables for Seed, Tree-3, D10, I9, and 7 layers.
"""

import sqlite3
import os

SCHEMA_SQL = """
-- ============================================================
-- LAYER 1: SEED [3] — Quranic Text
-- ============================================================
CREATE TABLE IF NOT EXISTS verses (
    id INTEGER PRIMARY KEY,
    surah INTEGER NOT NULL,
    ayah INTEGER NOT NULL,
    text_uthmani TEXT NOT NULL,
    text_plain TEXT,
    text_simple TEXT,
    text_noun_translation TEXT,   -- English with nouns transliterated (e.g. Allāh, Raḥmān)
    UNIQUE(surah, ayah)
);

CREATE INDEX IF NOT EXISTS idx_verses_surah_ayah ON verses(surah, ayah);

-- ============================================================
-- LAYER 2: TREE-3 — Morphological Decomposition
-- ============================================================
CREATE TABLE IF NOT EXISTS morphology (
    id INTEGER PRIMARY KEY,
    verse_id INTEGER NOT NULL,
    word_position INTEGER NOT NULL,
    word_form TEXT NOT NULL,
    root TEXT,
    lemma TEXT,
    part_of_speech TEXT,
    features TEXT,           -- JSON: {gender, number, person, tense, etc.}
    FOREIGN KEY (verse_id) REFERENCES verses(id)
);

CREATE INDEX IF NOT EXISTS idx_morph_root ON morphology(root);
CREATE INDEX IF NOT EXISTS idx_morph_verse ON morphology(verse_id);

-- ============================================================
-- LAYER 3: D10 — DCU Function Lexicon
-- ============================================================
CREATE TABLE IF NOT EXISTS dcu_lexicon (
    id INTEGER PRIMARY KEY,
    root TEXT UNIQUE NOT NULL,
    functional_role TEXT NOT NULL,
    topology_tag TEXT,       -- Seed, Tree, D10, I9, 7, R19, etc.
    frequency_rank INTEGER,
    notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_dcu_root ON dcu_lexicon(root);
CREATE INDEX IF NOT EXISTS idx_dcu_topology ON dcu_lexicon(topology_tag);

-- Expanded examples of root usage across verses
CREATE TABLE IF NOT EXISTS dcu_examples (
    id INTEGER PRIMARY KEY,
    root TEXT NOT NULL,
    verse_id INTEGER NOT NULL,
    context_note TEXT,
    FOREIGN KEY (root) REFERENCES dcu_lexicon(root),
    FOREIGN KEY (verse_id) REFERENCES verses(id)
);

-- User overrides: any functional_role can be changed by the user
CREATE TABLE IF NOT EXISTS user_overrides (
    id INTEGER PRIMARY KEY,
    root TEXT UNIQUE NOT NULL,
    functional_role TEXT NOT NULL,
    reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (root) REFERENCES dcu_lexicon(root)
);

-- ============================================================
-- LAYER 4: I9 — Verse-Web Graph (edges table)
-- ============================================================
CREATE TABLE IF NOT EXISTS verse_edges (
    id INTEGER PRIMARY KEY,
    source_verse_id INTEGER NOT NULL,
    target_verse_id INTEGER NOT NULL,
    edge_type TEXT NOT NULL,   -- SHARED_ROOT, SHARED_TOPOLOGY, PROXIMITY, THEMATIC
    weight REAL NOT NULL,
    metadata TEXT,             -- JSON: {root, topology_tag, note}
    UNIQUE(source_verse_id, target_verse_id, edge_type)
);

CREATE INDEX IF NOT EXISTS idx_edges_source ON verse_edges(source_verse_id);
CREATE INDEX IF NOT EXISTS idx_edges_target ON verse_edges(target_verse_id);

-- Topology tags extracted from knowledgebase (e.g., [T3], [D10], [I9])
CREATE TABLE IF NOT EXISTS verse_topology (
    id INTEGER PRIMARY KEY,
    verse_id INTEGER NOT NULL,
    topology_tag TEXT NOT NULL,
    source TEXT,               -- 'memory_tesseract', 'user', 'inferred'
    note TEXT,
    UNIQUE(verse_id, topology_tag)
);

CREATE INDEX IF NOT EXISTS idx_vt_tag ON verse_topology(topology_tag);
CREATE INDEX IF NOT EXISTS idx_vt_verse ON verse_topology(verse_id);

-- ============================================================
-- LAYER 5: 7 — Output / Session Cache
-- ============================================================
CREATE TABLE IF NOT EXISTS translations (
    id INTEGER PRIMARY KEY,
    verse_id INTEGER NOT NULL,
    target_language TEXT DEFAULT 'en',
    functional_output TEXT NOT NULL,
    root_sequence TEXT,        -- JSON array of root analyses
    connected_verses TEXT,     -- JSON array of top connected verse IDs
    model_version TEXT DEFAULT 'rule-based-1.0',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (verse_id) REFERENCES verses(id)
);

-- ============================================================
-- Online module cache (read-only supplement)
-- ============================================================
CREATE TABLE IF NOT EXISTS tafsir_cache (
    id INTEGER PRIMARY KEY,
    surah INTEGER NOT NULL,
    ayah INTEGER NOT NULL,
    source TEXT NOT NULL,      -- 'ibn_kathir', 'qurtubi', 'tabari'
    content TEXT NOT NULL,
    fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(surah, ayah, source)
);
"""


def get_db_path():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "data", "quran_dcu.db")


def init_db(db_path=None):
    if db_path is None:
        db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()
    return db_path


if __name__ == "__main__":
    path = init_db()
    print(f"Database initialized at: {path}")

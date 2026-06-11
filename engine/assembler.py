"""
DCU Quran Translator — 7 Output Assembly
Rule-based assembler: takes a verse, its root-sequence, functional roles,
and top connected verses → produces functional translation.
"""

import sqlite3
import json

from .dcu_lexicon import get_role
from .verse_web import get_connected_verses


CONNECTORS = {
    "imperative": " → ",
    "subjunctive": " so that ",
    "conditional": " if ",
    "sequential": " then ",
    "default": " + ",
}


def _get_connector(pos, features):
    if features.get("tense") == "imperative":
        return CONNECTORS["imperative"]
    if features.get("mood") == "subjunctive":
        return CONNECTORS["subjunctive"]
    if features.get("type") == "conditional":
        return CONNECTORS["conditional"]
    if features.get("type") == "sequent":
        return CONNECTORS["sequential"]
    return CONNECTORS["default"]


def assemble_verse(db_path, surah, ayah, target_lang="en"):
    """
    Main assembly pipeline for a single verse.
    Returns dict with:
      - verse (surah, ayah, text)
      - root_sequence: list of word analyses
      - functional_roles: mapped roles
      - connected_verses: top 5 from I9 graph
      - functional_output: assembled string
    """
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # 1. Fetch verse
    cur.execute("SELECT id, text_uthmani FROM verses WHERE surah = ? AND ayah = ?", (surah, ayah))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None
    verse_id, text = row

    # 2. Fetch morphology (precomputed or fallback)
    cur.execute("""
        SELECT word_position, word_form, root, lemma, part_of_speech, features
        FROM morphology WHERE verse_id = ? ORDER BY word_position
    """, (verse_id,))
    morph_rows = cur.fetchall()

    if not morph_rows:
        # Fallback: use engine directly
        from .morphology import MorphologyEngine
        eng = MorphologyEngine(db_path)
        analyses = eng.analyze_verse(text)
    else:
        analyses = []
        for wp, wf, root, lemma, pos, feats in morph_rows:
            try:
                features = json.loads(feats) if feats else {}
            except Exception:
                features = {}
            analyses.append({
                "word_position": wp,
                "word_form": wf,
                "root": root,
                "lemma": lemma,
                "part_of_speech": pos,
                "features": features,
            })

    # 3. Map roots to functional roles
    role_sequence = []
    for a in analyses:
        role = None
        if a["root"]:
            role = get_role(db_path, a["root"])
        role_sequence.append({
            **a,
            "functional_role": role,
        })

    # 4. Get connected verses from I9
    connected = get_connected_verses(db_path, surah, ayah, max_hops=2, top_n=5)

    # 5. Assemble output string
    # Strategy: collect functional roles for content words, join with connectors
    content_parts = []
    for r in role_sequence:
        if r["functional_role"] and r["part_of_speech"] not in ("particle", "preposition", "conjunction"):
            content_parts.append(r["functional_role"])
        elif r["part_of_speech"] == "preposition" and r["root"]:
            # Some prepositions carry root meaning (e.g., min = from/source)
            prep_role = get_role(db_path, r["root"])
            if prep_role:
                content_parts.append(f"[{prep_role}]")

    # Simple assembly: content roles joined by arrows
    if content_parts:
        # Deduplicate while preserving order
        seen = set()
        deduped = []
        for p in content_parts:
            if p.lower() not in seen:
                deduped.append(p)
                seen.add(p.lower())
        functional_output = " → ".join(deduped)
    else:
        # If no roles mapped, output root sequence
        roots = [r["root"] or r["word_form"] for r in role_sequence if r["root"]]
        functional_output = " → ".join(roots) if roots else "[unmapped]"

    # Append context hint from top connected verse
    if connected:
        top = connected[0]
        functional_output += f"  |  Context: [{top['surah']}:{top['ayah']}] {top['text'][:60]}..."

    # Fetch noun-preserving translation if available
    cur.execute("SELECT text_noun_translation FROM verses WHERE id = ?", (verse_id,))
    noun_row = cur.fetchone()
    noun_translation = noun_row[0] if noun_row and noun_row[0] else None
    conn.close()

    return {
        "surah": surah,
        "ayah": ayah,
        "text": text,
        "noun_translation": noun_translation,
        "root_sequence": role_sequence,
        "connected_verses": connected,
        "functional_output": functional_output,
    }


def batch_assemble(db_path, verses, target_lang="en"):
    """Assemble multiple verses. verses = list of (surah, ayah)."""
    results = []
    for s, a in verses:
        res = assemble_verse(db_path, s, a, target_lang)
        if res:
            results.append(res)
    return results


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Usage: python assembler.py <db_path> <surah> <ayah>")
        sys.exit(1)
    db = sys.argv[1]
    s, a = int(sys.argv[2]), int(sys.argv[3])
    result = assemble_verse(db, s, a)
    print(json.dumps(result, ensure_ascii=False, indent=2))

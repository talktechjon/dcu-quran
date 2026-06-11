#!/usr/bin/env python3
"""
DCU Quran Translator — Command-Line Interface
Usage:
  python -m engine.cli --db data/quran_dcu.db translate 20 27
  python -m engine.cli --db data/quran_dcu.db translate 44 58
  python -m engine.cli --db data/quran_dcu.db analyze 1 1
  python -m engine.cli --db data/quran_dcu.db lexicon --root k-t-b
  python -m engine.cli --db data/quran_dcu.db connected 20 27
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.assembler import assemble_verse
from engine.dcu_lexicon import get_full_entry, list_lexicon, add_override
from engine.verse_web import get_connected_verses
from engine.schema import init_db
from engine.ingest import run_full_ingestion


def cmd_init(args):
    init_db(args.db)
    print(f"Initialized empty database at {args.db}")


def cmd_ingest(args):
    run_full_ingestion(args.db, args.verses, args.tesseract)


def cmd_translate(args):
    result = assemble_verse(args.db, args.surah, args.ayah, target_lang=args.lang)
    if not result:
        print(f"Verse {args.surah}:{args.ayah} not found.")
        return
    print(f"\n{'='*60}")
    print(f"SURAH {result['surah']}:{result['ayah']}")
    print(f"{'='*60}")
    print(f"\nArabic:\n  {result['text']}")
    if result.get("noun_translation"):
        print(f"\n--- Direct Translation (Nouns Preserved) ---")
        print(f"  {result['noun_translation']}")
    print(f"\n--- Root Breakdown (Tree-3) ---")
    for r in result["root_sequence"]:
        role_str = f"  → {r['functional_role']}" if r["functional_role"] else ""
        print(f"  [{r['word_position']}] {r['word_form']:<18}  root: {r['root'] or '-':<10}  pos: {r['part_of_speech']:<12}{role_str}")
    print(f"\n--- Verse-Web Connections (I9) ---")
    for c in result["connected_verses"]:
        print(f"  [{c['surah']}:{c['ayah']}] (score={c['score']:.1f})")
        print(f"    {c['text'][:80]}...")
        if c.get("noun_translation"):
            print(f"    → {c['noun_translation'][:100]}")
    print(f"\n--- DCU Functional Output (7) ---")
    print(f"  {result['functional_output']}")
    print(f"{'='*60}\n")


def cmd_analyze(args):
    from engine.morphology import MorphologyEngine
    eng = MorphologyEngine(args.db)
    import sqlite3
    conn = sqlite3.connect(args.db)
    cur = conn.cursor()
    cur.execute("SELECT text_uthmani FROM verses WHERE surah = ? AND ayah = ?", (args.surah, args.ayah))
    row = cur.fetchone()
    conn.close()
    if not row:
        print(f"Verse {args.surah}:{args.ayah} not found.")
        return
    text = row[0]
    print(f"\nArabic: {text}\n")
    for a in eng.analyze_verse(text):
        print(f"  {a['word_position']:2}. {a['word_form']:<20}  root={a['root'] or '-':<12}  pos={a['part_of_speech']:<12}  lemma={a['lemma']}")


def cmd_connected(args):
    results = get_connected_verses(args.db, args.surah, args.ayah, max_hops=args.hops, top_n=args.top)
    print(f"\nTop {len(results)} verses connected to {args.surah}:{args.ayah} (max_hops={args.hops}):\n")
    for r in results:
        print(f"  [{r['surah']}:{r['ayah']}] score={r['score']:.1f}")
        print(f"    {r['text'][:100]}...")
        if r.get("noun_translation"):
            print(f"    → {r['noun_translation'][:100]}")
        print()


def cmd_lexicon(args):
    if args.root:
        entry = get_full_entry(args.db, args.root)
        if entry:
            print(json.dumps(entry, ensure_ascii=False, indent=2))
        else:
            print(f"Root '{args.root}' not found in lexicon.")
    else:
        rows = list_lexicon(args.db, topology_tag=args.tag, limit=args.limit)
        print(f"{'Root':<12} {'Topology':<8} {'Functional Role'}")
        print("-" * 60)
        for root, role, tag in rows:
            print(f"{root:<12} {tag:<8} {role}")


def cmd_override(args):
    add_override(args.db, args.root, args.role, args.reason or "")
    print(f"Override added: {args.root} → '{args.role}'")


def main():
    parser = argparse.ArgumentParser(description="DCU Quran Translator CLI")
    parser.add_argument("--db", default=os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "quran_dcu.db"),
                        help="Path to SQLite database")
    parser.add_argument("--lang", default="en", help="Target language code (default: en)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize empty database schema")
    p_init.set_defaults(func=cmd_init)

    p_ingest = sub.add_parser("ingest", help="Run full ingestion")
    p_ingest.add_argument("verses", help="Path to 6236 verses file")
    p_ingest.add_argument("--tesseract", help="Path to Memory Tesseract.txt")
    p_ingest.set_defaults(func=cmd_ingest)

    p_translate = sub.add_parser("translate", help="Translate/analyze a verse through full pipeline")
    p_translate.add_argument("surah", type=int)
    p_translate.add_argument("ayah", type=int)
    p_translate.set_defaults(func=cmd_translate)

    p_analyze = sub.add_parser("analyze", help="Show morphological analysis only")
    p_analyze.add_argument("surah", type=int)
    p_analyze.add_argument("ayah", type=int)
    p_analyze.set_defaults(func=cmd_analyze)

    p_connected = sub.add_parser("connected", help="Show connected verses from I9 graph")
    p_connected.add_argument("surah", type=int)
    p_connected.add_argument("ayah", type=int)
    p_connected.add_argument("--hops", type=int, default=2)
    p_connected.add_argument("--top", type=int, default=5)
    p_connected.set_defaults(func=cmd_connected)

    p_lex = sub.add_parser("lexicon", help="List or query DCU lexicon")
    p_lex.add_argument("--root", help="Query specific root")
    p_lex.add_argument("--tag", help="Filter by topology tag")
    p_lex.add_argument("--limit", type=int, default=100)
    p_lex.set_defaults(func=cmd_lexicon)

    p_over = sub.add_parser("override", help="Override a functional role")
    p_over.add_argument("root", help="Arabic root (e.g., k-t-b)")
    p_over.add_argument("role", help="New functional role string")
    p_over.add_argument("--reason", help="Optional reason")
    p_over.set_defaults(func=cmd_override)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

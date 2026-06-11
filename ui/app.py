#!/usr/bin/env python3
"""
DCU Quran Translator — Minimal Flask UI
Runs on localhost only. Displays:
  - Arabic verse
  - Root breakdown
  - Functional roles
  - Verse-web connections
  - Final functional output
"""

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, jsonify
from engine.assembler import assemble_verse
from engine.dcu_lexicon import get_full_entry, list_lexicon
from engine.verse_web import get_connected_verses
from engine.schema import get_db_path

app = Flask(__name__)
DB_PATH = get_db_path()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/translate/<int:surah>/<int:ayah>")
def api_translate(surah, ayah):
    result = assemble_verse(DB_PATH, surah, ayah)
    if not result:
        return jsonify({"error": "Verse not found"}), 404
    return jsonify(result)


@app.route("/api/connected/<int:surah>/<int:ayah>")
def api_connected(surah, ayah):
    hops = request.args.get("hops", 2, type=int)
    top = request.args.get("top", 5, type=int)
    results = get_connected_verses(DB_PATH, surah, ayah, max_hops=hops, top_n=top)
    return jsonify(results)


@app.route("/api/lexicon")
def api_lexicon():
    tag = request.args.get("tag", None)
    limit = request.args.get("limit", 100, type=int)
    rows = list_lexicon(DB_PATH, topology_tag=tag, limit=limit)
    return jsonify([{"root": r, "role": role, "tag": tag} for r, role, tag in rows])


@app.route("/api/lexicon/<root>")
def api_lexicon_root(root):
    entry = get_full_entry(DB_PATH, root)
    if not entry:
        return jsonify({"error": "Root not found"}), 404
    return jsonify(entry)


if __name__ == "__main__":
    import socket
    hostname = socket.gethostname()
    local_ip = socket.getaddrinfo(hostname, None, socket.AF_INET)[0][4][0]
    print("=" * 60)
    print("DCU Quran Translator UI")
    print("=" * 60)
    print(f"Local:     http://127.0.0.1:5000")
    print(f"Network:   http://{local_ip}:5000")
    print("=" * 60)
    app.run(host="0.0.0.0", port=5000, debug=False)

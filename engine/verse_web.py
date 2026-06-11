"""
DCU Quran Translator — I9 Verse-Web Graph Builder
Builds edges between verses based on:
  - Shared roots (weight +3)
  - Shared DCU topology tags (weight +2)
  - Sequential proximity (same surah, weight +1)
  - Cross-surah thematic links from Memory Tesseract (weight +5)
"""

import sqlite3
import re
import json


def extract_verse_refs(text):
    """Extract verse references like '2:255', '4:1', '112:1-4' from text."""
    refs = []
    for m in re.finditer(r'(\d+):(\d+)(?:-(\d+))?', text):
        surah = int(m.group(1))
        start_ayah = int(m.group(2))
        end_ayah = int(m.group(3)) if m.group(3) else start_ayah
        for ayah in range(start_ayah, end_ayah + 1):
            refs.append((surah, ayah))
    return refs


def extract_topology_tags(text):
    """Extract topology tags like [T3], [D10], [I9], [7], [1], [R19] from text."""
    tags = re.findall(r'\[([A-Za-z0-9]+)\]', text)
    return tags


def parse_memory_tesseract(filepath, db_path):
    """Parse Memory Tesseract.txt and store topology tags + thematic links."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Get verse_id lookup
    cur.execute("SELECT id, surah, ayah FROM verses")
    vid = {(s, a): i for i, s, a in cur.fetchall()}

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.splitlines()
    for line in lines:
        line = line.strip()
        if not line:
            continue
        refs = extract_verse_refs(line)
        tags = extract_topology_tags(line)
        if not refs:
            continue

        # Store topology tags for each referenced verse
        for surah, ayah in refs:
            verse_id = vid.get((surah, ayah))
            if verse_id is None:
                continue
            for tag in tags:
                cur.execute("""
                    INSERT OR IGNORE INTO verse_topology (verse_id, topology_tag, source, note)
                    VALUES (?, ?, ?, ?)
                """, (verse_id, tag, 'memory_tesseract', line[:200]))

        # Create thematic edges between all verse pairs in this line
        vids = [vid.get(r) for r in refs if vid.get(r) is not None]
        for i, src in enumerate(vids):
            for tgt in vids[i+1:]:
                if src == tgt:
                    continue
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (src, tgt, 'THEMATIC', 5.0, json.dumps({"source": "memory_tesseract"})))
                # Undirected: add reverse edge too
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (tgt, src, 'THEMATIC', 5.0, json.dumps({"source": "memory_tesseract"})))

    conn.commit()
    conn.close()


def build_proximity_edges(db_path):
    """Create sequential proximity edges within each surah."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT id, surah, ayah FROM verses ORDER BY surah, ayah")
    rows = cur.fetchall()

    prev_surah = None
    prev_id = None
    for vid, surah, ayah in rows:
        if prev_surah == surah and prev_id is not None:
            # Link previous to current
            for src, tgt in [(prev_id, vid), (vid, prev_id)]:
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (src, tgt, 'PROXIMITY', 1.0, json.dumps({"surah": surah})))
        prev_surah = surah
        prev_id = vid

    conn.commit()
    conn.close()


def build_shared_root_edges(db_path, max_verses_per_root=150):
    """Create edges between verses sharing the same root."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Find all verses that have each root
    cur.execute("SELECT verse_id, root FROM morphology WHERE root IS NOT NULL")
    root_to_verses = {}
    for vid, root in cur.fetchall():
        root_to_verses.setdefault(root, set()).add(vid)

    for root, vids in root_to_verses.items():
        vids = list(vids)
        # If too many verses share this root, limit to avoid n^2 explosion
        if len(vids) > max_verses_per_root:
            vids = vids[:max_verses_per_root]
        for i, src in enumerate(vids):
            for tgt in vids[i+1:]:
                if src == tgt:
                    continue
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (src, tgt, 'SHARED_ROOT', 3.0, json.dumps({"root": root})))
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (tgt, src, 'SHARED_ROOT', 3.0, json.dumps({"root": root})))

    conn.commit()
    conn.close()


def build_shared_topology_edges(db_path, max_verses_per_tag=200):
    """Create edges between verses sharing DCU topology tags."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("SELECT verse_id, topology_tag FROM verse_topology")
    tag_to_verses = {}
    for vid, tag in cur.fetchall():
        tag_to_verses.setdefault(tag, set()).add(vid)

    for tag, vids in tag_to_verses.items():
        vids = list(vids)
        if len(vids) > max_verses_per_tag:
            vids = vids[:max_verses_per_tag]
        for i, src in enumerate(vids):
            for tgt in vids[i+1:]:
                if src == tgt:
                    continue
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (src, tgt, 'SHARED_TOPOLOGY', 2.0, json.dumps({"topology_tag": tag})))
                cur.execute("""
                    INSERT INTO verse_edges (source_verse_id, target_verse_id, edge_type, weight, metadata)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(source_verse_id, target_verse_id, edge_type) DO UPDATE SET
                        weight = MAX(verse_edges.weight, excluded.weight)
                """, (tgt, src, 'SHARED_TOPOLOGY', 2.0, json.dumps({"topology_tag": tag})))

    conn.commit()
    conn.close()


def get_connected_verses(db_path, surah, ayah, max_hops=2, top_n=5):
    """
    Return top N connected verses within max_hops.
    Uses weighted BFS with cumulative edge weights.
    """
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("SELECT id FROM verses WHERE surah = ? AND ayah = ?", (surah, ayah))
    row = cur.fetchone()
    if not row:
        conn.close()
        return []
    start_id = row[0]

    # Weighted BFS / Dijkstra-like exploration
    visited = {start_id: 0.0}
    frontier = {start_id}
    for hop in range(max_hops):
        next_frontier = set()
        for node in frontier:
            cur.execute("""
                SELECT target_verse_id, weight FROM verse_edges WHERE source_verse_id = ?
            """, (node,))
            for tgt, w in cur.fetchall():
                score = visited[node] + w
                if tgt not in visited or score > visited[tgt]:
                    visited[tgt] = score
                    next_frontier.add(tgt)
        frontier = next_frontier
        if not frontier:
            break

    del visited[start_id]
    if not visited:
        conn.close()
        return []

    # Sort by score descending
    sorted_ids = sorted(visited.items(), key=lambda x: x[1], reverse=True)
    top_ids = [vid for vid, _ in sorted_ids[:top_n]]

    # Fetch verse details
    placeholders = ','.join('?' for _ in top_ids)
    cur.execute(f"SELECT id, surah, ayah, text_uthmani, text_noun_translation FROM verses WHERE id IN ({placeholders})", top_ids)
    rows = {r[0]: r for r in cur.fetchall()}
    conn.close()

    result = []
    for vid, score in sorted_ids[:top_n]:
        if vid in rows:
            _, s, a, text, noun_trans = rows[vid]
            result.append({"verse_id": vid, "surah": s, "ayah": a, "text": text, "noun_translation": noun_trans, "score": score})
    return result


def build_graph(db_path, tesseract_path=None):
    """Run all graph-building steps."""
    print("Building proximity edges...")
    build_proximity_edges(db_path)
    print("Building shared-root edges...")
    build_shared_root_edges(db_path)
    if tesseract_path:
        print("Parsing Memory Tesseract topology...")
        parse_memory_tesseract(tesseract_path, db_path)
    print("Building shared-topology edges...")
    build_shared_topology_edges(db_path)
    print("Graph build complete.")


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python verse_web.py <db_path> [memory_tesseract.txt]")
        sys.exit(1)
    db = sys.argv[1]
    tess = sys.argv[2] if len(sys.argv) > 2 else None
    build_graph(db, tess)

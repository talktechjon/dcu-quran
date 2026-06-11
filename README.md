# DCU Quran Translator

Offline-first, Arabic-to-Function Quran translation engine with noun-preserving English output.

## What it does

- **Arabic Input**: Any verse from the 6236 verses of the Quran
- **Functional Role Translation**: Each root is mapped to its DCU (Dynamically Connected Universe) functional role, not an English gloss
- **Noun-Preserving English**: Proper nouns and Islamic concepts remain as transliterations (e.g., Allāh, Jannah, Ṣalāh)
- **Verse-Web Connections (I9)**: Each verse shows connected verses via shared roots, topology, proximity, and thematic links
- **100% Offline**: No internet required after initial setup

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Install & Run

```bash
# Clone or extract the project
cd dcu_quran

# Install dependencies
pip install -r requirements.txt

# Build the database from source data (one-time)
python build.py

# Start the Web UI
python -m ui.app
# Open http://localhost:5000 in your browser

# Or use the CLI
python -m engine.cli translate 1 1
python -m engine.cli translate 2 255
```

## Project Structure

```
dcu_quran/
├── data/                           # Source data & generated database
│   ├── 6236_verses.txt             # Arabic text (source of truth)
│   ├── memory_tesseract.txt        # DCU topology framework
│   ├── quran_noun_translation.txt  # Noun-preserving English translation
│   └── quran_dcu.db               # Generated SQLite database (not in git)
├── engine/                         # Core translation engine
│   ├── schema.py                  # Database schema
│   ├── ingest.py                  # Data ingestion pipeline
│   ├── morphology.py              # Tree-3 morphological analyzer
│   ├── dcu_lexicon.py             # DCU functional lexicon
│   ├── verse_web.py               # I9 graph builder
│   ├── assembler.py               # Output assembly (Layer 7)
│   ├── cli.py                     # Command-line interface
│   └── build_noun_translation.py  # Rebuild noun translation from Clear Quran
├── ui/                            # Flask web application
│   ├── app.py                     # Flask server
│   └── templates/index.html       # Web UI
├── build.py                       # Unified database build script
├── requirements.txt               # Python dependencies
├── setup.bat                      # Windows setup script
├── Start_DCU_Quran_WebUI.bat      # Windows web launcher
├── DCU_Quran_CLI.bat             # Windows CLI launcher
└── README.md                      # This file
```

## Architecture

The engine follows a 7-layer pipeline:

1. **SEED** — Arabic verse input
2. **Tokenization** — Word-level segmentation with morphology tagging
3. **Morphology Engine** — Built-in cache + regex-based root extraction
4. **DCU Lexicon** — 80+ roots mapped to functional roles (not English glosses)
5. **Context Assembly** — Grammatical role resolution
6. **Verse-Web (I9)** — Graph connections by shared roots, topology, proximity
7. **Output Assembly** — Functional translation + English noun overlay

### Key Principle: DCU Functional Roles

Root → Functional Role, NOT Arabic → English.

Examples:
- `k-t-b` → "inscription-as-witness" (not "write")
- `r-ḥ-m` → "womb-compassion" (not "mercy")
- `s-m-w` → "raised-canopy" (not "sky/heaven")

### Database Schema

- `verses` — 6236 verses with Arabic, plain text, noun translation
- `morphology` — Word-level analysis (root, lemma, POS, features)
- `dcu_lexicon` — Functional roles per root
- `verse_edges` — Graph edges between verses (shared roots, topology, proximity, thematic)
- `verse_topology` — Topological signatures for structural matching
- `user_overrides` — User-customizable functional roles

## Data Files

| File | Description | Size |
|------|-------------|------|
| `6236_verses.txt` | Arabic Uthmani text, tab-separated | ~1.4 MB |
| `memory_tesseract.txt` | DCU topology framework (12645 lines) | ~732 KB |
| `quran_noun_translation.txt` | Noun-preserving English translation | ~2.2 MB |

The SQLite database (`quran_dcu.db`) is generated from these files via `build.py`.

## Performance Notes

- Morphology lookup: O(1) via normalized cache
- Graph building: Capped at 150 verses per root to prevent n² explosion
- Full build: ~15-30 seconds for 6236 verses

## Web UI Features

- Browse any Surah and Ayah (1:1 to 114:6)
- View Arabic text, noun-preserving translation, root breakdown
- See Verse-Web Connections (I9) with scores
- Each connected verse shows its noun translation
- Fully responsive, works on mobile

## Windows Users

See `README_WINDOWS.md` for Windows-specific installation.

## License

Personal research and educational use.

## Credits

- Arabic text: Uthmani script
- English base: The Clear Quran (Mustafa Khattab) — used as clean base for noun overlay
- DCU framework: User's Memory Tesseract topology

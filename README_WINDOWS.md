# DCU Quran Translator — Windows Installation

Offline-first Arabic-to-Function Quran engine with noun-preserving English translation.

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer (download from https://www.python.org/downloads/)
  - **IMPORTANT**: During Python installation, check **"Add Python to PATH"**

## Installation

1. Extract the ZIP file to any folder (e.g., `C:\Users\YourName\DCU_Quran`)
2. Double-click **`setup.bat`**
3. Wait for setup to complete (creates virtual environment and installs Flask)
4. Two shortcuts will appear on your Desktop:
   - **DCU Quran WebUI** — Launch the web interface
   - **DCU Quran CLI** — Launch the command-line interface

## Usage

### Web UI (Recommended)

Double-click the **"DCU Quran WebUI"** shortcut on your Desktop.

- Opens automatically in your default browser at `http://localhost:5000`
- Accessible from any device on your local network (laptop, phone, tablet)
- Browse any Surah and Ayah
- View Arabic text, noun-preserving translation, root breakdown, and connected verses (I9)

### Command Line

Double-click the **"DCU Quran CLI"** shortcut on your Desktop.

Type commands like:
```
translate 1 1
translate 2 255
translate 20 27
translate 44 58
```

Type `exit` to quit.

## Files Included

| File | Description |
|------|-------------|
| `setup.bat` | One-time setup script (installs dependencies) |
| `Start_DCU_Quran_WebUI.bat` | Starts the web server |
| `DCU_Quran_CLI.bat` | Starts the command-line interface |
| `data/quran_dcu.db` | Full Quran database (6236 verses, morphology, lexicon, graph) |
| `engine/` | Core translation engine (Python) |
| `ui/` | Flask web application |

## Troubleshooting

### "Python is not installed"
Install Python 3.10+ from https://www.python.org/downloads/ and make sure to check **"Add Python to PATH"** during installation.

### "Virtual environment not found"
Run `setup.bat` first before launching the app.

### Port 5000 is already in use
Edit `Start_DCU_Quran_WebUI.bat` and change `port=5000` to another port like `port=8080`.

## License

Personal use. This is an offline-first Quran research tool.

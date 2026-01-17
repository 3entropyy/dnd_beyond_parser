# D&D Beyond PDF Parser

A specialized tool for extracting character data from **D&D Beyond** PDFs into structured JSON.
Designed for integration with Java backends and AI Game Masters.

## ⚡ Features

- **Form & Text Parsing:** Works with both fillable forms and flattened PDFs.
- **Strict Typing:** Outputs validated JSON via Pydantic (Stats, Skills, HP, Inventory).
- **AI-Ready:** Extracts extensive lore (Backstory, Personality, Features) for LLM context.
- **Dockerized:** Ready for deployment on any OS without dependency hell.

## 🛠 Tech Stack

- **Python 3.11**
- **PyMuPDF (fitz)** - High-performance PDF processing.
- **Pydantic** - Data validation and schema enforcement.
- **Docker** - Containerization and isolation.

## 🚀 Quick Start (Docker)

This is the recommended way to run the parser.

### 1. Build the Image
```bash
docker build -t dnd-parser .
```

### 2. Run the Parser
You need to mount the directory containing your PDF to the container.

**For Fedora / CentOS (SELinux enabled):**
*Note the `:z` flag — required to grant container permissions on Linux.*
```bash
docker run --rm -v $(pwd)/tests:/data:z dnd-parser /data/test_character.pdf
```

**For Ubuntu / Debian / macOS:**
```bash
docker run --rm -v $(pwd)/tests:/data dnd-parser /data/test_character.pdf
```

**For Windows (PowerShell):**
```powershell
docker run --rm -v ${PWD}/tests:/data dnd-parser /data/test_character.pdf
```

## 💻 Local Development

If you want to run it without Docker:

1.  **Setup Environment:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

2.  **Run:**
    ```bash
    python main.py tests/test_character.pdf
    ```

## 📦 Output Example

The tool prints a strictly structured JSON object to `stdout`:

```json
{
  "name": "Kayr Asari",
  "level": 1,
  "class_name": "Blood Hunter",
  "hp_max": 12,
  "armor_class": 13,
  "stats": {
    "strength": 8,
    "dexterity": 16,
    "constitution": 14,
    "intelligence": 16,
    "wisdom": 10,
    "charisma": 8
  },
  "skills": {
    "Acrobatics": 3,
    "Stealth": 3,
    "Arcana": 5
  },
  "equipment": [
    "Rapier (x1)",
    "Crossbow, Light (x1)",
    "Studded Leather (x1)"
  ],
  "raw_bio": "Race: Variant Human\nBackground: Haunted One\nBackstory: I was never a warrior..."
}
```

## 📂 Project Structure

```text
.
├── src/
│   ├── models.py      # Pydantic data schemas
│   └── parser.py      # Core extraction logic
├── tests/             # Sample PDFs
├── main.py            # CLI Entrypoint
├── Dockerfile         # Docker configuration
├── requirements.txt   # Python dependencies
└── README.md          # Documentation
```

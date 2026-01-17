import sys
import json
import argparse
from src.parser import DndPdfParser

def main():
    parser = argparse.ArgumentParser(description="DnD 5e PDF Parser")
    parser.add_argument("filepath", nargs="?", default="tests/test_character.pdf", help="Path to PDF")
    args = parser.parse_args()

    try:
        tool = DndPdfParser(args.filepath)
        character = tool.parse()
        tool.close()
        
        print(json.dumps(character.model_dump(), indent=2, ensure_ascii=False))
        
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
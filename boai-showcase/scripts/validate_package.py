"""Keep the existing public CI command working after the migration to boai-case."""
from pathlib import Path
import runpy
import sys

if __name__ == "__main__":
    script = Path(__file__).resolve().parents[2] / "boai-case" / "scripts" / Path(__file__).name
    sys.path.insert(0, str(script.parent))
    runpy.run_path(str(script), run_name="__main__")

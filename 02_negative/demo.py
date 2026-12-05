"""Run the negative task independently from any working directory."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    raise SystemExit(subprocess.call([sys.executable, str(Path(__file__).resolve().parents[1] / "main.py"), "--task", "negative", *sys.argv[1:]]))

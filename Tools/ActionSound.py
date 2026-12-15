"""Mix or import only the three Wynd shot variations, two swishes and contact."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SidearmSound import main

main(action_only=True)

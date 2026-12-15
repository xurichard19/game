"""Mix or import only the two movement sounds for the knight's armour."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from SidearmSound import main

main(armour=True)

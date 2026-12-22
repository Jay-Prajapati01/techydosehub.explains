import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_template"))
import voice
voice.main(Path(__file__).resolve().parent)

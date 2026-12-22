import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_template"))
import engine
from visuals import VIS
engine.run(Path(__file__).resolve().parent, VIS, "day29_video_compression")

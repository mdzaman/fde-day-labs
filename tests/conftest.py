import os
import sys
import pathlib

os.environ.setdefault("FDE_FAKE_LLM", "1")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

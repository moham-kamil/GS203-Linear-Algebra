"""Import every registered scene with the public dependency set."""
import importlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "course"))

for identifier, entry in json.loads((ROOT / "lectures.json").read_text()).items():
    module = importlib.import_module(Path(entry["file"]).stem)
    if not isinstance(getattr(module, entry["scene"]), type):
        raise TypeError(f"{identifier}: expected a scene class")
    print(f"{identifier}: {entry['scene']}")

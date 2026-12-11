import sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
for folder in ("source", "deployment", "legacy"):
    sys.path.insert(0, str(ROOT / folder))

from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("PROJECT_DATA_DIR", ROOT / "data"))
ARTIFACTS = Path(os.environ.get("PROJECT_ARTIFACTS_DIR", ROOT / "artifacts"))
TITLE = "Semantic Image Search"
KIND = "images"

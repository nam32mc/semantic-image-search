"""Reproducible small COCO retrieval benchmark; keep all source attributions."""

import hashlib
import io
import json
import random
import sys
import zipfile
from pathlib import Path
import requests
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.search import add
from app.search import connection, MODEL_KEY
from app.settings import DATA
from contextlib import closing

folder = ROOT / "data/coco-sample"
folder.mkdir(parents=True, exist_ok=True)
archive = folder / "annotations.zip"
url = "https://s3.amazonaws.com/images.cocodataset.org/annotations/annotations_trainval2017.zip"
if not archive.exists():
    with requests.get(url, stream=True, timeout=120) as response:
        response.raise_for_status()
        temp = archive.with_suffix(".part")
        with temp.open("wb") as file:
            for chunk in response.iter_content(1024 * 1024):
                file.write(chunk)
        temp.replace(archive)
with archive.open("rb") as handle:
    digest = hashlib.file_digest(handle, "sha256").hexdigest()
if digest != "113a836d90195ee1f884e704da6304dfaaecff1f023f49b6ca93c4aaae470268":
    raise ValueError("COCO annotations differ from the verified release")
with zipfile.ZipFile(archive) as z:
    annotations = json.loads(z.read("annotations/captions_val2017.json"))
images = sorted(annotations["images"], key=lambda x: x["id"])
random.Random(42).shuffle(images)
images = images[:100]
state_path = folder / "indexed.json"
state = json.loads(state_path.read_text()) if state_path.exists() else {}
with closing(connection()) as database:
    available = {
        row[0]
        for row in database.execute("SELECT id FROM images WHERE model=?", (MODEL_KEY,))
    }
state = {
    key: value
    for key, value in state.items()
    if value in available and (DATA / "images" / (value + ".jpg")).is_file()
}
for index, item in enumerate(images):
    key = str(item["id"])
    if key in state:
        continue
    source = (
        item["coco_url"]
        .replace(
            "http://images.cocodataset.org/",
            "https://s3.amazonaws.com/images.cocodataset.org/",
        )
        .replace(
            "https://images.cocodataset.org/",
            "https://s3.amazonaws.com/images.cocodataset.org/",
        )
    )
    response = requests.get(source, timeout=60)
    response.raise_for_status()
    with Image.open(io.BytesIO(response.content)) as image:
        result = add(image.convert("RGB"), item["file_name"])
    state[key] = result["id"]
    state_path.write_text(json.dumps(state), encoding="utf-8")
    print(f"Indexed {index+1}/100", flush=True)
cases = [
    {"query": caption["caption"], "relevant_ids": [state[str(caption["image_id"])]]}
    for caption in annotations["annotations"]
    if str(caption["image_id"]) in state
]
(folder / "queries.jsonl").write_text(
    "\n".join(json.dumps(c) for c in cases), encoding="utf-8"
)
report = {
    "dataset": "COCO 2017 validation",
    "sample_size": 100,
    "seed": 42,
    "query_count": len(cases),
    "annotation_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
    "images": images,
    "licenses": annotations["licenses"],
    "limitations": "Small seeded subset, not the official full-COCO benchmark. Unknown overlap with CLIP pretraining. Candidate library may also contain user/demo uploads; record total index size.",
}
(ROOT / "reports/coco-provenance.json").write_text(
    json.dumps(report, indent=2), encoding="utf-8"
)
print("Prepared COCO sample queries.")

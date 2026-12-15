"""Small authored geometric image gallery; intentionally a synthetic smoke test."""

from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.search import add

folder = ROOT / "data/synthetic"
folder.mkdir(parents=True, exist_ok=True)
manifest = []
for color in ["red", "green", "blue"]:
    for shape in ["circle", "square"]:
        image = Image.new("RGB", (384, 384), "white")
        draw = ImageDraw.Draw(image)
        if shape == "circle":
            draw.ellipse((70, 70, 314, 314), fill=color)
        else:
            draw.rectangle((70, 70, 314, 314), fill=color)
        name = f"{color}-{shape}.png"
        image.save(folder / name)
        result = add(image, name)
        manifest.append(
            {
                "query": f"a {color} {shape} on a white background",
                "relevant_ids": [result["id"]],
            }
        )
(folder / "queries.jsonl").write_text(
    "\n".join(json.dumps(x) for x in manifest), encoding="utf-8"
)
print("Indexed 6 synthetic development images. This is not a real-image benchmark.")

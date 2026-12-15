"""Local CLIP index persisted in SQLite with atomic writes."""

from functools import lru_cache
from contextlib import closing
import json
import sqlite3
import threading
import uuid
import numpy as np
from app.settings import DATA, ARTIFACTS

LOCK = threading.Lock()
MODEL_ID = "openai/clip-vit-base-patch32"
MODEL_REVISION = "3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268"
MODEL_KEY = f"{MODEL_ID}@{MODEL_REVISION}"


@lru_cache(maxsize=1)
def model():
    import torch
    from transformers import CLIPModel, CLIPProcessor

    torch.set_num_threads(4)
    cache = ARTIFACTS / "huggingface"
    try:
        processor = CLIPProcessor.from_pretrained(
            MODEL_ID,
            revision=MODEL_REVISION,
            cache_dir=cache,
            local_files_only=True,
            use_fast=False,
        )
        encoder = CLIPModel.from_pretrained(
            MODEL_ID, revision=MODEL_REVISION, cache_dir=cache, local_files_only=True
        ).eval()
    except OSError:
        processor = CLIPProcessor.from_pretrained(
            MODEL_ID, revision=MODEL_REVISION, cache_dir=cache, use_fast=False
        )
        encoder = CLIPModel.from_pretrained(
            MODEL_ID, revision=MODEL_REVISION, cache_dir=cache
        ).eval()
    return encoder, processor


def encode(image=None, text=None):
    import torch

    with LOCK, torch.inference_mode():
        encoder, processor = model()
        if image is not None:
            vector = encoder.get_image_features(
                **processor(images=image, return_tensors="pt")
            )
        else:
            vector = encoder.get_text_features(
                **processor(
                    text=[text],
                    return_tensors="pt",
                    padding=True,
                    truncation=True,
                    max_length=77,
                )
            )
        vector = vector / vector.norm(dim=-1, keepdim=True)
        return vector[0].cpu().numpy().astype(np.float32)


def connection():
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATA / "index.sqlite")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS images(id TEXT PRIMARY KEY, name TEXT, model TEXT, vector BLOB)"
    )
    conn.commit()
    return conn


def add(image, name):
    vector = encode(image=image)
    identifier = uuid.uuid4().hex
    folder = DATA / "images"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (identifier + ".jpg")
    image.thumbnail((1600, 1600))
    image.save(path, format="JPEG")
    try:
        with closing(connection()) as conn, conn:
            conn.execute(
                "INSERT INTO images VALUES (?, ?, ?, ?)",
                (identifier, name[:200], MODEL_KEY, vector.tobytes()),
            )
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return {"id": identifier, "name": name[:200], "url": "/api/images/" + identifier}


def search(text, limit=12):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter a nonempty search description")
    with closing(connection()) as conn:
        rows = conn.execute(
            "SELECT id, name, vector FROM images WHERE model=?", (MODEL_KEY,)
        ).fetchall()
    if not rows:
        return {"items": []}
    query = encode(text=text)
    vectors = np.stack([np.frombuffer(row[2], dtype=np.float32) for row in rows])
    scores = vectors @ query
    order = np.argsort(-scores, kind="stable")[:limit]
    return {
        "items": [
            {
                "id": rows[i][0],
                "name": rows[i][1],
                "url": "/api/images/" + rows[i][0],
                "score": float(scores[i]),
            }
            for i in order
        ]
    }


def gallery():
    with closing(connection()) as conn:
        rows = conn.execute(
            "SELECT id,name FROM images ORDER BY rowid DESC LIMIT 100"
        ).fetchall()
    return [{"id": r[0], "name": r[1], "url": "/api/images/" + r[0]} for r in rows]

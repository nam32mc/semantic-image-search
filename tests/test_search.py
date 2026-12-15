import numpy as np
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app
from app import search


def test_index_round_trip_and_ranking(tmp_path, monkeypatch):
    monkeypatch.setattr(search, "DATA", tmp_path)

    def vector(image=None, text=None):
        if text is not None:
            return np.array([1.0, 0.0], dtype=np.float32)
        return np.array(
            [1.0, 0.0] if image.getpixel((0, 0))[0] > 100 else [0.0, 1.0],
            dtype=np.float32,
        )

    monkeypatch.setattr(search, "encode", vector)
    first = search.add(Image.new("RGB", (10, 10), "red"), "red")
    search.add(Image.new("RGB", (10, 10), "blue"), "blue")
    result = search.search("red")
    assert result["items"][0]["id"] == first["id"]
    assert len(search.gallery()) == 2


def test_empty_index_needs_no_model(tmp_path, monkeypatch):
    monkeypatch.setattr(search, "DATA", tmp_path)
    monkeypatch.setattr(
        search,
        "encode",
        lambda **kw: (_ for _ in ()).throw(AssertionError("No model should load")),
    )
    assert search.search("anything") == {"items": []}


def test_invalid_image_id():
    with TestClient(app) as client:
        assert client.get("/api/images/not-a-valid-id").status_code == 404


def test_blank_query_rejected():
    with pytest.raises(ValueError):
        search.search("   ")


def test_model_revision_mismatch_is_not_searched(tmp_path, monkeypatch):
    monkeypatch.setattr(search, "DATA", tmp_path)
    monkeypatch.setattr(
        search, "encode", lambda **kw: np.array([1.0, 0.0], dtype=np.float32)
    )
    search.add(Image.new("RGB", (10, 10), "red"), "red")
    monkeypatch.setattr(search, "MODEL_KEY", "different-revision")
    assert search.search("red") == {"items": []}

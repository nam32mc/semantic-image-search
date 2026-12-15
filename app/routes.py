import re
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from app.common import read_upload, decode_image
from app.settings import DATA
from app import search

router = APIRouter()


class Query(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    limit: int = Field(default=12, ge=1, le=30)


@router.post("/api/index")
async def index(file: UploadFile = File(...)):
    name = file.filename or "image"
    image = decode_image(await read_upload(file))
    from starlette.concurrency import run_in_threadpool

    return await run_in_threadpool(search.add, image, name)


@router.post("/api/search")
def query(request: Query):
    return search.search(request.text, request.limit)


@router.get("/api/gallery")
def gallery():
    return search.gallery()


@router.get("/api/images/{identifier}")
def image(identifier: str):
    if not re.fullmatch("[a-f0-9]{32}", identifier):
        raise HTTPException(404)
    path = DATA / "images" / (identifier + ".jpg")
    if not path.exists():
        raise HTTPException(404)
    return FileResponse(path, media_type="image/jpeg")


@router.get("/api/info")
def info():
    return {
        "model": search.MODEL_ID,
        "limitations": "Use English descriptions for this baseline. Cosine similarity is not confidence. Model download is required on first use; subsequent inference is local. Exact search is designed for small collections.",
    }

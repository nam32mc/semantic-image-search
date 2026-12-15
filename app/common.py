from pathlib import Path
from io import BytesIO
import warnings
from PIL import Image, ImageOps
from fastapi import HTTPException, UploadFile

MAX_UPLOAD = 10 * 1024 * 1024


async def read_upload(file: UploadFile, limit=MAX_UPLOAD):
    content = await file.read(limit + 1)
    await file.close()
    if len(content) > limit:
        raise HTTPException(413, "Upload exceeds 10 MB")
    if not content:
        raise HTTPException(422, "The uploaded file is empty")
    return content


def decode_image(content):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(content)) as source:
                if source.width * source.height > 20_000_000:
                    raise ValueError("Image exceeds 20 megapixels")
                source.load()
                return ImageOps.exif_transpose(source).convert("RGB")
    except (
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as error:
        raise ValueError("Upload a valid PNG, JPEG or WebP image") from error

import logging
import requests
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from app.settings import ROOT, TITLE, KIND
from app.routes import router

app = FastAPI(title=TITLE, version="0.1.0")
app.mount("/static", StaticFiles(directory=ROOT / "web"), name="static")
app.include_router(router)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "web/index.html")


@app.get("/health")
def health():
    return {"status": "ok", "project": KIND}


@app.exception_handler(FileNotFoundError)
async def missing(request: Request, error):
    return JSONResponse(
        status_code=503,
        content={
            "detail": "Required dataset or model is missing. Follow the setup steps in README."
        },
    )


@app.exception_handler(ValueError)
async def invalid(request: Request, error):
    return JSONResponse(status_code=422, content={"detail": str(error)})


@app.exception_handler(RuntimeError)
async def unavailable(request: Request, error):
    logging.getLogger(__name__).warning("Model unavailable: %s", error)
    return JSONResponse(status_code=503, content={"detail": str(error)})


@app.exception_handler(requests.RequestException)
async def upstream(request: Request, error):
    return JSONResponse(
        status_code=502,
        content={
            "detail": "Local model server is unavailable or timed out. Check the configured endpoint."
        },
    )


# Serve the same relative assets as the standalone offline page. Keep API routes first.
app.mount("/", StaticFiles(directory=ROOT / "web"), name="web")

# Semantic Image Search

## Offline demo

Open [web/index.html](web/index.html) in a browser after downloading the repository. Rank six original illustrated prints using the saved CLIP cosine scores for six English queries. The COCO benchmark and the local upload index are separate from these examples. All sample outputs are precomputed. Run the server for new inputs.

![Interactive example](reports/demo.jpg)


Search a local image library with natural-language descriptions rather than filenames.

An independent Python/FastAPI application with a responsive HTML/CSS/JavaScript interface. It does not import another portfolio project or require the parent workspace. This repository is intended to demonstrate applied AI engineering with explicit data provenance, model limitations and reproducible evaluation.

**Measured results:** [reports/RESULTS.md](reports/RESULTS.md). **CV wording:** [CV_BULLETS.md](CV_BULLETS.md).

## Windows: double-click launch

Double-click `run.bat` to start the local API and browser. The launcher checks this repository's virtual environment, the parent workspace and then the shared environment in `%LOCALAPPDATA%/CV_AI_E/venv`. If none is installed, it opens the offline example. To process new inputs on a fresh machine, follow the setup and preparation steps below. Press Ctrl+C in the console to stop the web server.

## Quick start

Python 3.11–3.13 recommended. Commands below run from this repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -c constraints-tested.txt -r requirements.txt -r requirements-dev.txt
```

On Linux/macOS use `source .venv/bin/activate`. Then prepare the data/model:

```text
# First image indexing request downloads openai/clip-vit-base-patch32.
# Upload your own image collection in the browser, then search in English.
```

For a small self-generated starter gallery, run `python scripts/make_demo.py` once, then search for `a red circle`. This adds six synthetic images; do not run it repeatedly against an existing index unless you want duplicates. Synthetic examples are for integration checks, not model-accuracy claims.

Launch:

```text
python -m uvicorn app.main:app --host 127.0.0.1 --port 8108
```

Open **http://127.0.0.1:8108**. API documentation: **http://127.0.0.1:8108/docs**.

`setup.ps1` creates an isolated environment and runs tests on Windows; it does not download large datasets automatically. `constraints-tested.txt` records the direct dependency versions used for verification.

`run.ps1` provides the Windows launch command after dependencies are installed. `.env.example` documents environment variables; it is not loaded automatically. Set variables in the terminal before launching.

Design decisions, tradeoffs and interview prompts: [DESIGN.md](DESIGN.md).

## Architecture

Image → CLIP normalized embedding → transactional SQLite index. Query text → CLIP embedding → cosine ranking → local image gallery.

```text
app/          API routes, model logic, validation and settings
web/          Self-contained frontend, no CDN or frontend build step
scripts/      Dataset preparation and evaluation commands
tests/        Offline regression tests, no model downloads
reports/      Committable metrics and evaluation protocols
data/         Ignored local datasets and user uploads
artifacts/    Ignored models and generated outputs
```

API surface: `POST /api/index` (multipart image), `POST /api/search` (`{"text":"a red car","limit":12}`), `GET /api/gallery`, `GET /api/images/{id}`.

## Reproduce the small COCO benchmark

```text
python scripts/prepare_coco.py
python scripts/evaluate.py data/coco-sample/queries.jsonl --k 5
```

The preparation script resumes downloading/indexing a seeded 100-image sample. Five captions per image produce 500 queries. The recorded run included six earlier synthetic images (106 candidates total); a fresh index with only COCO has 100 candidates and is a different evaluation setting. Record index size with every comparison. Data and individual image attribution are documented in `reports/coco-provenance.json`.

## Evaluation

Use `python scripts/evaluate.py manifest.jsonl` with records `{"query":"a red car","relevant_ids":["indexed-image-id"]}`. The tool computes Recall@K and reciprocal rank against the current index. Keep evaluation queries independent from development prompts.

Read `reports/STATUS.md` for what has actually been verified. Tests do not establish model accuracy. Do not quote a development/synthetic score as an independent benchmark.

```text
python -m pytest -q
```

`requirements-dev.txt` installs the lightweight offline test dependencies; `requirements.txt` adds model runtimes for actual inference.

GitHub Actions runs offline tests on pushes and pull requests. A CI configuration is included; a successful hosted GitHub Actions run has not been claimed.

## Configuration and data

The application resolves data and artifacts relative to its own repository, not the caller's current directory. Override with `PROJECT_DATA_DIR` and `PROJECT_ARTIFACTS_DIR` when needed. Inference is local; no paid API is required by default. See `DATA_SOURCES.md` for dataset/model attribution and usage conditions.

## Docker

```text
docker compose up --build
```

Docker files are supplied; see STATUS for whether image builds were executed. Bind mounts preserve local data and model artifacts between runs.

## Limitations

English is the baseline query language. Scores are similarities, not probabilities. Exact linear search is intended for small libraries. Images and index remain on disk until you remove them. First-use model downloads require internet. No authentication or cross-user isolation is provided.

The web app is a local portfolio demo. Public deployment requires authentication, request quotas and a deployment-specific data/privacy review. Uploads are size-limited and image content is validated. Outputs are rendered as text rather than injected HTML.

## Publishing this repository

Create a separate GitHub repository for this folder. Commit source, tests and reports; do not commit `.env`, `.venv`, raw datasets or model caches. Verify the README commands in a clean environment, review data terms and add screenshots of an actual run. No remote repository has been created or pushed automatically.

Source code license: MIT. Third-party data, models and libraries retain their own terms.

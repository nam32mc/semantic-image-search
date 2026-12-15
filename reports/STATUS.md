# Verification status

- Source-only isolated-copy tests passed in a fresh lightweight environment without Torch, Transformers, Ultralytics or RapidOCR; see source-only-tests.json. This verifies offline CI dependencies, not six fresh installations of every model runtime.
- HTML/CSS/JS are self-contained; JavaScript syntax checked with Node.
- Edge offline interaction checks passed at 1360 and 390 CSS pixels on 2026-12-13. See [desktop preview](demo.jpg). The examples replay stored outputs.
- Docker/Compose files provided; image builds unverified because the Docker daemon is not running.
- GitHub Actions workflow provided; hosted CI has not run and no repository has been pushed.
- Data and model weights are ignored. Follow README preparation commands on a fresh clone.

- Actual local HTTP/model integration passed; see http-smoke.json.
- Git initialized on main; source candidates inspected, no raw data or model binaries included.

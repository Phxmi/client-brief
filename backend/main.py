import json
import os
import threading
import time
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.pipeline import config

BRIEF_PATH = config.OUTPUT_DIR / "brief.json"
DIST = config.ROOT / "frontend" / "dist"
REGEN_COOLDOWN_SECONDS = 300

app = FastAPI(title="Morning Brief API")

_regen_lock = threading.Lock()
_regen_state = {"running": False, "last_started": 0.0, "last_error": None}


def load_brief() -> dict:
    if not BRIEF_PATH.exists():
        raise HTTPException(503, "No brief generated yet. Run: python -m backend.run_pipeline")
    return json.loads(BRIEF_PATH.read_text())


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "brief_ready": BRIEF_PATH.exists()}


@app.get("/api/brief")
def get_brief() -> dict:
    """The morning brief without the per-article table."""
    brief = load_brief()
    brief.pop("articles", None)
    return brief


@app.get("/api/articles")
def get_articles() -> dict:
    """Every article next to its AI output, for manual review."""
    brief = load_brief()
    return {"articles": brief["articles"], "filtered_out": brief["filtered_out"]}


def _regenerate() -> None:
    from backend.pipeline.run import run

    try:
        brief = run()
        config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        tmp = Path(str(BRIEF_PATH) + ".tmp")
        tmp.write_text(json.dumps(brief, indent=2, ensure_ascii=False))
        tmp.replace(BRIEF_PATH)
        _regen_state["last_error"] = None
    except Exception as e:  # surfaced via the status endpoint
        _regen_state["last_error"] = str(e)
    finally:
        _regen_state["running"] = False


@app.post("/api/regenerate", status_code=202)
def regenerate(x_admin_token: str | None = Header(default=None)) -> dict:
    token = os.getenv("ADMIN_TOKEN")
    if not token:
        raise HTTPException(403, "Regeneration is disabled on this deployment.")
    if x_admin_token != token:
        raise HTTPException(401, "Invalid admin token.")
    with _regen_lock:
        if _regen_state["running"]:
            raise HTTPException(409, "A run is already in progress.")
        wait = REGEN_COOLDOWN_SECONDS - (time.time() - _regen_state["last_started"])
        if wait > 0:
            raise HTTPException(429, f"Try again in {int(wait)}s.")
        _regen_state.update(running=True, last_started=time.time(), last_error=None)
    threading.Thread(target=_regenerate, daemon=True).start()
    return {"status": "started"}


@app.get("/api/regenerate/status")
def regenerate_status() -> dict:
    return {"running": _regen_state["running"], "last_error": _regen_state["last_error"]}


if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{path:path}", include_in_schema=False)
    def spa(path: str) -> FileResponse:
        if path.startswith("api/"):
            raise HTTPException(404)
        file = (DIST / path).resolve()
        if path and file.is_file() and DIST.resolve() in file.parents:
            return FileResponse(file)
        return FileResponse(DIST / "index.html")

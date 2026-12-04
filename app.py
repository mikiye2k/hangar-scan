"""Web link for the judges: upload an object STL, the full simulation runs, download the
stitched point cloud (PLY) and watch the run in the 3-D playback.

Local:   uvicorn app:app --port 7860
Hosted:  modal deploy modal_app.py   (same app; runs execute on their own 8-CPU workers)

Modes
* background: the run is queued and processed in the background; the job page
  (bookmarkable link) shows progress and offers the PLY and the report as
  downloads when the run is complete.
* live: the same run, and the page opens the 3-D playback of the run with a
  fast-forward control as soon as the results exist.

Job state lives in files (job.json, log.txt) next to each run, so the web
front end and the run workers can be separate machines. Runs are kept 6 days
(the link must stay live 120 hours after submission).
"""
import json
import os
import queue
import shutil
import threading
import time
import traceback
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from hangarscan import executor

ROOT = Path(__file__).resolve().parent
RUNS = Path(os.environ.get("HANGAR_RUNS", ROOT / "runs_web"))
RUNS.mkdir(parents=True, exist_ok=True)
HANGAR = ROOT / "data" / "hangar.stl"
MAX_UPLOAD = 300 * 1024 * 1024
KEEP_S = 6 * 24 * 3600

# Hosting hooks. Defaults run jobs in a local worker thread; modal_app.py replaces them.
RELOAD = lambda: None   # noqa: E731  refresh shared storage before reading job state
COMMIT = lambda: None   # noqa: E731  publish writes to shared storage


def read_job(jid, tries=5):
    """job.json, or None if the job does not exist. Retries briefly: shared storage can
    swap a file in place while it refreshes."""
    p = RUNS / jid / "job.json"
    for i in range(tries):
        try:
            return json.loads(p.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            if not (RUNS / jid).exists() and i == tries - 1:
                return None
            time.sleep(0.2)
    return None


def write_job(job):
    (RUNS / job["id"] / "job.json").write_text(json.dumps(job, indent=1))


def run_job(jid, commit=None):
    """Execute one queued job and keep job.json / log.txt current. Used by every backend."""
    commit = commit or COMMIT
    out = RUNS / jid
    job = read_job(jid)
    job.update(status="running", started=time.time())
    write_job(job)
    commit()
    lines, last = [], [0.0]
    logf = open(out / "log.txt", "a", encoding="utf-8")

    def hook(line):
        lines.append(line)
        logf.write(line + "\n")
        logf.flush()
        if time.time() - last[0] > 3:  # publish progress every few seconds
            last[0] = time.time()
            commit()

    executor.LOG_HOOK = hook
    try:
        score = executor.run(out / "object.stl", HANGAR, out, seed=job["seed"], quality=job["quality"],
                             random_pose=job.get("placement") == "random")
        report = json.loads((out / "run_log.json").read_text())
        report["simulator_audit"] = score
        (out / "report.json").write_text(json.dumps(report, indent=1))
        job.update(status="done", finished=time.time(), audit=score)
    except Exception as e:  # shown on the job page
        logf.write(traceback.format_exc())
        job.update(status="failed", finished=time.time(), error=f"{type(e).__name__}: {e}")
    finally:
        executor.LOG_HOOK = None
        logf.close()
        write_job(job)
        commit()


def cleanup():
    now = time.time()
    for d in RUNS.iterdir():
        if d.is_dir() and now - d.stat().st_mtime > KEEP_S:
            shutil.rmtree(d, ignore_errors=True)


# ---- local backend: one worker thread, runs one job at a time ----
_work = queue.Queue()


def _local_worker():
    while True:
        run_job(_work.get())


def _local_janitor():
    while True:
        cleanup()
        time.sleep(3600)


def local_submit(jid):
    _work.put(jid)


SUBMIT = local_submit


def start_local_backend():
    threading.Thread(target=_local_worker, daemon=True).start()
    threading.Thread(target=_local_janitor, daemon=True).start()


# ---- web front end ----
app = FastAPI(title="Hangar Scan Challenge - simulation link")


@app.post("/api/jobs")
async def create_job(file: UploadFile = File(...), quality: str = Form("standard"), seed: int = Form(0),
                     mode: str = Form("live"), placement: str = Form("as_is")):
    allowed = ["quick", "standard"] if os.environ.get("HANGAR_BACKEND") == "modal" else list(executor.QUALITY)
    if quality not in allowed:
        raise HTTPException(400, f"quality must be one of {allowed}")
    if not file.filename.lower().endswith(".stl"):
        raise HTTPException(400, "upload an .stl file")
    jid = uuid.uuid4().hex[:12]
    out = RUNS / jid
    out.mkdir(parents=True)
    size = 0
    with open(out / "object.stl", "wb") as f:  # read by the simulator only, never by the pipeline
        while chunk := await file.read(1 << 20):
            size += len(chunk)
            if size > MAX_UPLOAD:
                shutil.rmtree(out, ignore_errors=True)
                raise HTTPException(413, "STL larger than 300 MB")
            f.write(chunk)
    write_job({"id": jid, "name": file.filename, "quality": quality, "seed": seed, "mode": mode,
               "placement": placement, "status": "queued", "created": time.time()})
    COMMIT()
    SUBMIT(jid)
    return {"id": jid, "job_page": f"/job/{jid}"}


@app.get("/api/jobs/{jid}")
def job_status(jid: str, since: int = 0):
    RELOAD()
    job = read_job(jid)
    if job is None:
        raise HTTPException(404, "unknown job")
    lp = RUNS / jid / "log.txt"
    try:
        log = lp.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        log = []
    ahead = 0
    if job["status"] == "queued":
        for d in RUNS.iterdir():
            o = read_job(d.name) if d.is_dir() else None
            ahead += bool(o and o["status"] in ("queued", "running") and o["created"] < job["created"])
    files = {}
    if job["status"] == "done":
        files = {"ply": f"/runs/{jid}/scan.ply", "report": f"/runs/{jid}/report.json",
                 "playback": f"/viewer/?run=/runs/{jid}&autoplay=1"}
    return job | {"queue_ahead": ahead, "log": log[since:], "log_len": len(log), "files": files}


# HEAD too: link checkers and link previews ask HEAD before GET
@app.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
@app.api_route("/job/{jid}", methods=["GET", "HEAD"], response_class=HTMLResponse)
def page(jid: str = ""):
    return (ROOT / "web" / "index.html").read_text(encoding="utf-8")


@app.api_route("/data/hangar.stl", methods=["GET", "HEAD"])
def hangar_stl():
    return FileResponse(HANGAR)


app.mount("/runs", StaticFiles(directory=RUNS), name="runs")
app.mount("/viewer", StaticFiles(directory=ROOT / "viewer", html=True), name="viewer")

if os.environ.get("HANGAR_BACKEND", "local") == "local":
    start_local_backend()

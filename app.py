"""Web link for the judges: upload an object STL, the full simulation runs, download the
stitched point cloud (PLY) and watch the run in the 3-D playback.

    uvicorn app:app --host 0.0.0.0 --port 7860

Modes
* background: the run is queued and processed in the background; the job page
  (bookmarkable link) shows progress and offers the PLY and the report as
  downloads when the run is complete.
* live: the same run, and the page opens the 3-D playback of the run with a
  fast-forward control as soon as the results exist.

Runs are kept for 6 days (the link must stay live 120 hours after submission).
"""
import json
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
RUNS = ROOT / "runs_web"
RUNS.mkdir(exist_ok=True)
HANGAR = ROOT / "data" / "hangar.stl"
MAX_UPLOAD = 300 * 1024 * 1024
KEEP_S = 6 * 24 * 3600

app = FastAPI(title="Hangar Scan Challenge - simulation link")
jobs = {}
work = queue.Queue()
lock = threading.Lock()


def _save(job):
    (RUNS / job["id"] / "job.json").write_text(json.dumps({k: v for k, v in job.items() if k != "log"}, indent=1))


def worker():
    while True:
        jid = work.get()
        job = jobs[jid]
        out = RUNS / jid
        job.update(status="running", started=time.time())
        executor.LOG_HOOK = lambda line: job["log"].append(line)
        try:
            score = executor.run(out / "object.stl", HANGAR, out, seed=job["seed"], quality=job["quality"])
            job.update(status="done", finished=time.time(), audit=score)
            # one report file for the judges: the run log plus the simulator's audit
            report = json.loads((out / "run_log.json").read_text())
            report["simulator_audit"] = score
            (out / "report.json").write_text(json.dumps(report, indent=1))
        except Exception as e:  # report the failure on the job page
            job.update(status="failed", finished=time.time(), error=f"{type(e).__name__}: {e}")
            job["log"].append(traceback.format_exc())
        finally:
            executor.LOG_HOOK = None
            _save(job)
            (out / "log.txt").write_text("\n".join(job["log"]))


def janitor():
    while True:
        now = time.time()
        for d in RUNS.iterdir():
            if d.is_dir() and now - d.stat().st_mtime > KEEP_S:
                shutil.rmtree(d, ignore_errors=True)
                jobs.pop(d.name, None)
        time.sleep(3600)


threading.Thread(target=worker, daemon=True).start()
threading.Thread(target=janitor, daemon=True).start()


@app.post("/api/jobs")
async def create_job(file: UploadFile = File(...), quality: str = Form("quick"), seed: int = Form(0),
                     mode: str = Form("background")):
    if quality not in executor.QUALITY:
        raise HTTPException(400, f"quality must be one of {list(executor.QUALITY)}")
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
    with lock:
        job = {"id": jid, "name": file.filename, "quality": quality, "seed": seed, "mode": mode,
               "status": "queued", "created": time.time(), "log": []}
        jobs[jid] = job
        work.put(jid)
    _save(job)
    return {"id": jid, "job_page": f"/job/{jid}"}


@app.get("/api/jobs/{jid}")
def job_status(jid: str, since: int = 0):
    job = jobs.get(jid)
    if job is None:
        p = RUNS / jid / "job.json"
        if not p.exists():
            raise HTTPException(404, "unknown job")
        job = json.loads(p.read_text())
        lp = RUNS / jid / "log.txt"
        job["log"] = lp.read_text().splitlines() if lp.exists() else []
    ahead = sum(1 for j in jobs.values() if j["status"] == "queued" and j["created"] < job["created"])
    files = {}
    if job["status"] == "done":
        files = {"ply": f"/runs/{jid}/scan.ply", "report": f"/runs/{jid}/report.json",
                 "playback": f"/viewer/?run=/runs/{jid}&autoplay=1"}
    return {k: v for k, v in job.items() if k != "log"} | {"queue_ahead": ahead, "log": job["log"][since:],
                                                         "log_len": len(job["log"]), "files": files}


@app.get("/", response_class=HTMLResponse)
@app.get("/job/{jid}", response_class=HTMLResponse)
def page(jid: str = ""):
    return (ROOT / "web" / "index.html").read_text(encoding="utf-8")


@app.get("/data/hangar.stl")
def hangar_stl():
    return FileResponse(HANGAR)


app.mount("/runs", StaticFiles(directory=RUNS), name="runs")
app.mount("/viewer", StaticFiles(directory=ROOT / "viewer", html=True), name="viewer")

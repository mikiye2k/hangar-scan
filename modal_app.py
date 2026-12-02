"""Hosted web link on Modal (modal.com).

    pip install modal
    modal setup                 # one-time sign-in, opens a browser
    modal deploy modal_app.py   # prints the public https URL

* `web`: the FastAPI front end (upload page, job pages, downloads, 3-D playback).
* `run_job_remote`: one simulation run on its own 8-CPU / 32 GB worker, so runs
  finish fast and keep going in background mode after the judge closes the page.
* `cleanup_runs`: deletes runs older than 6 days (the link must stay live 120 h).
* Runs live in a persistent Modal Volume, so nothing is lost when containers stop.
"""
import os
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parent
RUNS_DIR = "/runs"

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libgl1", "libegl1", "libgomp1", "libusb-1.0-0", "libx11-6", "libidn2-0", "libxext6", "libxrender1", "libsm6", "libglib2.0-0")
    .pip_install_from_requirements(str(ROOT / "requirements.txt"))
    .pip_install_from_requirements(str(ROOT / "requirements-web.txt"))
    .run_commands("python -c \"import open3d, scipy, fastapi; print('open3d', open3d.__version__)\"")
    .env({"HANGAR_RUNS": RUNS_DIR, "HANGAR_BACKEND": "modal"})
    .add_local_dir(ROOT / "hangarscan", "/app/hangarscan")
    .add_local_dir(ROOT / "config", "/app/config")
    .add_local_dir(ROOT / "viewer", "/app/viewer")
    .add_local_dir(ROOT / "web", "/app/web")
    .add_local_file(ROOT / "data" / "hangar.stl", "/app/data/hangar.stl")
    .add_local_file(ROOT / "app.py", "/app/app.py")
)

app = modal.App("hangar-scan", image=image)
runs = modal.Volume.from_name("hangar-scan-runs", create_if_missing=True)


def _import_web():
    import sys
    sys.path.insert(0, "/app")
    os.chdir("/app")
    import app as webapp
    return webapp


@app.function(cpu=8.0, memory=32768, timeout=3 * 3600, volumes={RUNS_DIR: runs})
def run_job_remote(jid: str):
    webapp = _import_web()
    runs.reload()
    webapp.run_job(jid, commit=runs.commit)


@app.function(volumes={RUNS_DIR: runs}, schedule=modal.Period(hours=6))
def cleanup_runs():
    webapp = _import_web()
    runs.reload()
    webapp.cleanup()
    runs.commit()


@app.function(volumes={RUNS_DIR: runs}, max_containers=1, scaledown_window=15 * 60, timeout=3600)
@modal.concurrent(max_inputs=50)
@modal.asgi_app()
def web():
    webapp = _import_web()
    def reload():
        try:
            runs.reload()
        except RuntimeError:  # a download still has a file open; the next poll reloads
            pass

    webapp.RELOAD = reload
    webapp.COMMIT = runs.commit
    webapp.SUBMIT = lambda jid: run_job_remote.spawn(jid)
    return webapp.app

"""End-to-end test of the web link, in-process (no server needed):
upload an STL, wait for the run, check every link the judges get."""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from fastapi.testclient import TestClient  # noqa: E402

import app as webapp  # noqa: E402

c = TestClient(webapp.app)
stl = ROOT / "data" / "test_objects" / (sys.argv[1] if len(sys.argv) > 1 else "wing_on_stands.stl")
r = c.post("/api/jobs", files={"file": (stl.name, stl.read_bytes(), "model/stl")},
           data={"quality": "quick", "seed": "5", "mode": "live"})
print("create:", r.status_code, r.json())
jid = r.json()["id"]
assert c.get(f"/job/{jid}").status_code == 200
t0 = time.time()
live_frames = []  # (scans, events) seen in the partial log while the run was still going
while True:
    j = c.get(f"/api/jobs/{jid}").json()
    if j["status"] in ("done", "failed"):
        break
    lr = c.get(f"/runs/{jid}/run_log.json")
    if lr.status_code == 200 and not lr.json().get("complete"):
        lg = lr.json()
        live_frames.append((len(lg["previews"]), len(lg["events"])))
    time.sleep(2)
print("live mode: partial logs seen while running (scans, events):", sorted(set(live_frames))[:6], "...")
print("status:", j["status"], f"after {time.time() - t0:.0f} s", j.get("error", ""))
for name, url in j["files"].items():
    resp = c.get(url)
    print(f"  {name:9s} {url:55s} -> {resp.status_code}, {len(resp.content):,} bytes")
for url in ["/", "/viewer/", "/viewer/models/husky/wheel.stl", "/data/hangar.stl",
            f"/runs/{jid}/run_log.json", f"/runs/{jid}/previews/000.bin"]:
    print(f"  {url:55s} -> {c.get(url).status_code}")
print("bad upload:", c.post("/api/jobs", files={"file": ("x.txt", b"hi")}).status_code)
print("audit:", {k: j["audit"][k] for k in ("coverage_3mm_pct", "coverage_100mm_pct", "collisions", "time_to_full_scan_s")})

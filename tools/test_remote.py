"""Test the hosted link end to end: upload an STL, wait for the run, check every download.

    python tools/test_remote.py https://...modal.run [object.stl] [quality]
"""
import json
import sys
import time
import urllib.request
import uuid
from pathlib import Path

base = sys.argv[1].rstrip("/")
stl = Path(sys.argv[2] if len(sys.argv) > 2 else "data/test_objects/small_part.stl")
quality = sys.argv[3] if len(sys.argv) > 3 else "quick"


def get(path, timeout=300):
    t = time.time()
    with urllib.request.urlopen(base + path, timeout=timeout) as r:
        return r.status, r.read(), time.time() - t


st, body, dt = get("/")
print(f"home: {st} in {dt:.1f} s")
b = uuid.uuid4().hex
parts = []
for k, v in (("quality", quality), ("seed", "3"), ("mode", "background")):
    parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
parts.append(f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{stl.name}"\r\n'
             f"Content-Type: application/octet-stream\r\n\r\n".encode() + stl.read_bytes() + b"\r\n")
parts.append(f"--{b}--\r\n".encode())
req = urllib.request.Request(base + "/api/jobs", data=b"".join(parts), method="POST",
                             headers={"Content-Type": f"multipart/form-data; boundary={b}"})
job = json.loads(urllib.request.urlopen(req, timeout=300).read())
print("job:", job)
t0 = time.time()
while True:
    j = json.loads(get(f"/api/jobs/{job['id']}")[1])
    print(f"  {time.time() - t0:5.0f} s  {j['status']:8s} log lines {j['log_len']}", flush=True)
    if j["status"] in ("done", "failed"):
        break
    time.sleep(10)
print("error:", j.get("error"))
for name, url in j["files"].items():
    st, body, dt = get(url)
    print(f"  {name:9s} {st} {len(body):>12,} bytes in {dt:.1f} s")
for url in ["/viewer/", f"/runs/{job['id']}/previews/000.bin", "/data/hangar.stl", "/viewer/models/husky/wheel.stl"]:
    print(f"  {url:40s} {get(url)[0]}")
a = j.get("audit") or {}
print("audit:", {k: a.get(k) for k in ("coverage_3mm_pct", "coverage_100mm_pct", "collisions", "time_to_full_scan_s", "wall_clock_s")})
print("job page:", base + f"/job/{job['id']}")

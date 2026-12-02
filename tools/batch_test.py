"""Run every test object at random poses and summarize the truth-side scores.

    python tools/batch_test.py [--quality quick] [--seeds 11 12]
"""
import argparse
import json
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hangarscan.executor import run  # noqa: E402

TILT = {"small_part": 25.0, "inlet_ring": 10.0}

ap = argparse.ArgumentParser()
ap.add_argument("--quality", default="quick")
ap.add_argument("--seeds", type=int, nargs="+", default=[11])
ap.add_argument("--only", nargs="*")
a = ap.parse_args()

objs = sorted((ROOT / "data" / "test_objects").glob("*.stl"))
if a.only:
    objs = [o for o in objs if o.stem in a.only]
rows = []
for o in objs:
    for seed in a.seeds:
        out = ROOT / "out" / "batch" / f"{o.stem}_s{seed}"
        try:
            s = run(o, ROOT / "data" / "hangar.stl", out, seed=seed, tilt_deg=TILT.get(o.stem, 0.0), quality=a.quality,
                    random_pose=True)
            rows.append({"object": o.stem, "seed": seed, **{k: s.get(k) for k in (
                "coverage_3mm_pct", "coverage_10mm_pct", "coverage_100mm_pct", "rms_error_mm",
                "time_to_full_scan_s", "collisions", "output_points")}})
        except Exception as e:  # keep going; a failure is a result too
            traceback.print_exc()
            rows.append({"object": o.stem, "seed": seed, "error": f"{type(e).__name__}: {e}"})

(ROOT / "out" / "batch").mkdir(parents=True, exist_ok=True)
(ROOT / "out" / "batch" / f"summary_{a.quality}.json").write_text(json.dumps(rows, indent=1))
print("\nobject              seed  cov3mm  cov10mm  cov100mm  rms_mm  time_min  coll  points")
for r in rows:
    if "error" in r:
        print(f"{r['object']:18s} {r['seed']:5d}  ERROR {r['error']}")
    else:
        print(f"{r['object']:18s} {r['seed']:5d}  {r['coverage_3mm_pct']:6.1f}  {r['coverage_10mm_pct']:7.1f}  "
              f"{r['coverage_100mm_pct']:8.1f}  {r['rms_error_mm'] or 0:6.2f}  {r['time_to_full_scan_s'] / 60:8.1f}  "
              f"{r['collisions']:4d}  {r['output_points']:,}")

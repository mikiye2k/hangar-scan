"""Run one full autonomous scan: object STL in, stitched point cloud out.

    python run.py --object data/b787_10.stl --out out/run1 [--seed 1] [--quality quick|standard|high]
"""
import argparse

from hangarscan.executor import run

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--object", required=True, help="object STL (used only by the simulator, never by the pipeline)")
    ap.add_argument("--hangar", default="data/hangar.stl")
    ap.add_argument("--out", default="out/run")
    ap.add_argument("--seed", type=int, default=0, help="sensor noise (and the pose with --random-pose)")
    ap.add_argument("--random-pose", action="store_true",
                    help="test only: move the object to a random position/heading instead of its STL placement")
    ap.add_argument("--tilt", type=float, default=0.0, help="max random tilt of the object in degrees")
    ap.add_argument("--quality", choices=["quick", "standard", "high"], default="standard",
                    help="point density: quick (15 mm), standard (8 mm), high (5 mm)")
    ap.add_argument("--rover-battery-h", type=float, help="test only: override the rover battery life")
    ap.add_argument("--without", default="", help="test only: fixed scanner ids to leave out, e.g. R1,R2,R3")
    a = ap.parse_args()
    run(a.object, a.hangar, a.out, seed=a.seed, tilt_deg=a.tilt, quality=a.quality, rover_battery_h=a.rover_battery_h,
        random_pose=a.random_pose, without=tuple(x for x in a.without.split(",") if x))

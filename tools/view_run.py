"""Quick 3-D view of a finished run: stitched cloud (colored by sensor), hangar
wireframe, scanner positions and the rover path.

    python tools/view_run.py out/std1
"""
import json
import sys
from pathlib import Path

import numpy as np
import open3d as o3d

ROOT = Path(__file__).resolve().parent.parent
run_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "out/std1")
log = json.loads((run_dir / "run_log.json").read_text())

# stitched cloud, colored by sensor tag
t = o3d.t.io.read_point_cloud(str(run_dir / "scan.ply"))
xyz = t.point.positions.numpy()
tag = t.point.sensor.numpy().ravel() if "sensor" in t.point else np.zeros(len(xyz), int)
pal = np.array([[0.90, 0.35, 0.10], [0.95, 0.60, 0.10], [0.95, 0.80, 0.20], [0.20, 0.55, 0.90],
                [0.25, 0.65, 0.95], [0.35, 0.75, 1.00], [0.30, 0.70, 0.35], [0.40, 0.80, 0.40],
                [0.50, 0.88, 0.50], [0.60, 0.35, 0.80], [0.70, 0.45, 0.88], [0.55, 0.30, 0.65],
                [0.65, 0.40, 0.70], [0.95, 0.25, 0.45]])
pc = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(xyz))
pc.colors = o3d.utility.Vector3dVector(pal[tag % len(pal)])
pc = pc.voxel_down_sample(0.02)
print(f"showing {len(pc.points):,} of {len(xyz):,} points (2 cm preview)")

geoms = [pc]
# hangar wireframe
h = o3d.io.read_triangle_mesh(str(ROOT / "data" / "hangar.stl"))
ls = o3d.geometry.LineSet.create_from_triangle_mesh(h)
ls.paint_uniform_color([0.6, 0.6, 0.6])
geoms.append(ls)
# scanners (estimated poses) as small spheres; fixed = white, rover stations = red
for e in log["events"]:
    if "est_pose" not in e:
        continue
    s = o3d.geometry.TriangleMesh.create_sphere(0.35 if e["actor"] != "M1" else 0.25)
    s.translate(e["est_pose"]["t"])
    s.paint_uniform_color([1, 1, 1] if e["actor"] != "M1" else [1, 0.1, 0.1])
    geoms.append(s)
# rover path
tr = np.array([[p["x"], p["y"], 0.05] for p in log["rover_trajectory"]])
if len(tr) > 1:
    path = o3d.geometry.LineSet(o3d.utility.Vector3dVector(tr),
                                o3d.utility.Vector2iVector([[i, i + 1] for i in range(len(tr) - 1)]))
    path.paint_uniform_color([1, 0.1, 0.1])
    geoms.append(path)

print("Colors: orange = roof scanners, blue = 12 m catwalk, green/purple = catwalk scanners, red = rover")
print("White spheres = fixed scanners, red spheres + line = rover stations and path")
o3d.visualization.draw_geometries(geoms, window_name="Hangar Scan - " + run_dir.name, width=1600, height=900)

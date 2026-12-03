"""Edge-case objects, already placed in the hangar frame (they are used as-is, like the judges' files).

* next_to_dock: a crate right beside the rover's dock (the rover must not start inside it,
  and detection must not throw its points away).
* hits_catwalk_scanner: a 14 m tower placed into catwalk scanner N2 (the audit must record it).
* in_corner: a low wide part pushed into the north-east corner next to the stairs.
* hidden_overhang: a 12 x 8 m panel at 3 m with an engine-like box hanging under it at 0.6-1.1 m,
  the height band a 2-D lidar at 0.28 m cannot see.
* b787_ladder_under_wing: the 787-10 with a 1.8 m aluminium stepladder (75 x 25 mm rails)
  under the left wing, where the rover drives to scan the wing underside.
* b787_hose_to_gear: the 787-10 with a hydraulic ground cart and a 25 mm hose lying on the
  floor from the cart to the left main gear, lower than the rover's old 4 cm floor cut-off.
"""
from pathlib import Path

import numpy as np
import open3d as o3d

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "edge_cases"
OUT.mkdir(parents=True, exist_ok=True)


def box(w, d, h, x, y, z=0.0):
    m = o3d.geometry.TriangleMesh.create_box(w, d, h)
    m.translate((x - w / 2, y - d / 2, z))
    return m


def tilted_rail(x0, y, tilt_deg, length=1.85, w=0.075, d=0.025):
    """Ladder rail standing on the floor at (x0, y), leaning by tilt_deg about the y axis."""
    m = o3d.geometry.TriangleMesh.create_box(w, d, length)
    m.translate((-w / 2, -d / 2, 0.0))
    m.rotate(o3d.geometry.get_rotation_matrix_from_xyz((0.0, np.radians(tilt_deg), 0.0)), center=(0, 0, 0))
    m.translate((x0, y, 0.0))
    return m


def stepladder(x, y):
    """A-frame stepladder, about 1.8 m tall, steps facing -x."""
    a = 13.0
    m = o3d.geometry.TriangleMesh()
    for dy in (-0.25, 0.25):
        m += tilted_rail(x - 0.43, y + dy, a)   # front rails lean toward +x
        m += tilted_rail(x + 0.43, y + dy, -a)  # back legs lean toward -x
    for z in (0.3, 0.6, 0.9, 1.2, 1.5):
        m += box(0.09, 0.5, 0.025, x - 0.43 + z * np.tan(np.radians(a)), y, z)
    m += box(0.3, 0.6, 0.05, x, y, 1.78)  # top cap
    return m


def hose(points, dia=0.025):
    """Hose lying on the floor along a polyline of (x, y) points."""
    m = o3d.geometry.TriangleMesh()
    r = dia / 2
    for p, q in zip(points[:-1], points[1:]):
        p, q = np.array(p, float), np.array(q, float)
        L = float(np.linalg.norm(q - p))
        c = o3d.geometry.TriangleMesh.create_cylinder(r, L, resolution=12)
        c.rotate(o3d.geometry.get_rotation_matrix_from_xyz((0.0, np.pi / 2, 0.0)), center=(0, 0, 0))  # along x
        c.rotate(o3d.geometry.get_rotation_matrix_from_xyz((0.0, 0.0, np.arctan2(*(q - p)[::-1]))), center=(0, 0, 0))
        mid = (p + q) / 2
        c.translate((mid[0], mid[1], r))
        m += c
        s = o3d.geometry.TriangleMesh.create_sphere(r, resolution=8)  # joint, so there is no gap at the bend
        s.translate((q[0], q[1], r))
        m += s
    return m


b787 = o3d.io.read_triangle_mesh(str(ROOT / "data" / "b787_10.stl"))


for name, mesh in {
    "next_to_dock": box(1.5, 1.2, 1.0, -35.0, -28.6),
    "hits_catwalk_scanner": box(2.0, 2.0, 14.0, 0.0, 33.4),
    "in_corner": box(6.0, 3.0, 1.2, 34.0, 20.0),
    "hidden_overhang": box(12.0, 8.0, 0.3, 0.0, -10.0, 3.0) + box(0.3, 0.3, 3.0, -5.8, -13.8) + box(0.3, 0.3, 3.0, 5.8, -13.8)
                       + box(0.3, 0.3, 3.0, -5.8, -6.2) + box(0.3, 0.3, 3.0, 5.8, -6.2)
                       + box(2.4, 1.2, 0.5, 1.5, -10.0, 0.6) + box(0.15, 0.15, 1.9, 1.5, -10.0, 1.1),
    "b787_ladder_under_wing": b787 + stepladder(-1.0, -14.0),
    "b787_hose_to_gear": b787 + box(1.2, 0.8, 1.0, -3.0, -24.0)
                         + hose([(-3.0, -23.55), (-2.0, -16.0), (-1.2, -9.0), (-0.6, -6.1)]),
}.items():
    mesh.compute_triangle_normals()
    o3d.io.write_triangle_mesh(str(OUT / f"{name}.stl"), mesh)
    print("wrote", name)

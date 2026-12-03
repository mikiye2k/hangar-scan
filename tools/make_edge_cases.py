"""Edge-case objects, already placed in the hangar frame (they are used as-is, like the judges' files).

* next_to_dock: a crate right beside the rover's dock (the rover must not start inside it,
  and detection must not throw its points away).
* hits_catwalk_scanner: a 14 m tower placed into catwalk scanner N2 (the audit must record it).
* in_corner: a low wide part pushed into the north-east corner next to the stairs.
* hidden_overhang: a 12 x 8 m panel at 3 m with an engine-like box hanging under it at 0.6-1.1 m,
  the height band a 2-D lidar at 0.28 m cannot see.
"""
from pathlib import Path

import open3d as o3d

OUT = Path(__file__).resolve().parent.parent / "data" / "edge_cases"
OUT.mkdir(parents=True, exist_ok=True)


def box(w, d, h, x, y, z=0.0):
    m = o3d.geometry.TriangleMesh.create_box(w, d, h)
    m.translate((x - w / 2, y - d / 2, z))
    return m


for name, mesh in {
    "next_to_dock": box(1.5, 1.2, 1.0, -35.0, -28.6),
    "hits_catwalk_scanner": box(2.0, 2.0, 14.0, 0.0, 33.4),
    "in_corner": box(6.0, 3.0, 1.2, 34.0, 20.0),
    "hidden_overhang": box(12.0, 8.0, 0.3, 0.0, -10.0, 3.0) + box(0.3, 0.3, 3.0, -5.8, -13.8) + box(0.3, 0.3, 3.0, 5.8, -13.8)
                       + box(0.3, 0.3, 3.0, -5.8, -6.2) + box(0.3, 0.3, 3.0, 5.8, -6.2)
                       + box(2.4, 1.2, 0.5, 1.5, -10.0, 0.6) + box(0.15, 0.15, 1.9, 1.5, -10.0, 1.1),
}.items():
    mesh.compute_triangle_normals()
    o3d.io.write_triangle_mesh(str(OUT / f"{name}.stl"), mesh)
    print("wrote", name)

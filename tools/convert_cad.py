"""Convert a manufacturer CAD file (STEP or STL) into a light STL for the 3-D viewer.

    python tools/convert_cad.py cad/nanoScan3.step viewer/models/sick/nanoscan3.stl --faces 12000
    python tools/convert_cad.py cad/faro_focus.step viewer/models/faro/head.stl --faces 20000

Options move the part into its URDF link frame: --rotate "rx ry rz" (degrees, applied in
that order), then --anchor sets which point of the bounding box lands at the origin
(e.g. "c c 0" = centred in x and y, bottom at z = 0). Lengths in millimetres are detected
and converted to metres. Then run tools/make_urdf.py so the URDFs use the new meshes.
"""
import argparse
from pathlib import Path

import numpy as np
import open3d as o3d


def read(path):
    p = Path(path)
    if p.suffix.lower() in (".step", ".stp", ".iges", ".igs"):
        import gmsh
        gmsh.initialize()
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.open(str(p))
        size = max(gmsh.model.getBoundingBox(-1, -1)[3:]) or 1.0
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 24)
        gmsh.option.setNumber("Mesh.MeshSizeMax", size / 15)
        gmsh.model.mesh.generate(2)
        tmp = p.with_suffix(".tmp.stl")
        gmsh.write(str(tmp))
        gmsh.finalize()
        m = o3d.io.read_triangle_mesh(str(tmp))
        tmp.unlink()
    else:
        m = o3d.io.read_triangle_mesh(str(p))
    m.remove_duplicated_vertices()
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--faces", type=int, default=15000)
    ap.add_argument("--rotate", default="0 0 0")
    ap.add_argument("--anchor", default="c c 0", help="per axis: c = centre, 0 = min, 1 = max, or a number in metres")
    a = ap.parse_args()
    m = read(a.src)
    if np.max(m.get_axis_aligned_bounding_box().get_extent()) > 5:  # millimetres
        m.scale(0.001, center=(0, 0, 0))
    rx, ry, rz = np.radians([float(v) for v in a.rotate.split()])
    m.rotate(o3d.geometry.get_rotation_matrix_from_xyz((rx, ry, rz)), center=(0, 0, 0))
    lo, hi = m.get_min_bound(), m.get_max_bound()
    shift = []
    for i, s in enumerate(a.anchor.split()):
        shift.append({"c": (lo[i] + hi[i]) / 2, "0": lo[i], "1": hi[i]}.get(s, None))
        if shift[-1] is None:
            shift[-1] = -float(s)
    m.translate(-np.array(shift))
    if len(m.triangles) > a.faces:
        m = m.simplify_quadric_decimation(a.faces)
    m.compute_triangle_normals()
    Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
    o3d.io.write_triangle_mesh(a.dst, m)
    e = m.get_axis_aligned_bounding_box().get_extent()
    print(f"wrote {a.dst}: {len(m.triangles)} faces, {e[0] * 1000:.0f} x {e[1] * 1000:.0f} x {e[2] * 1000:.0f} mm")


if __name__ == "__main__":
    main()

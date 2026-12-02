"""Make a set of varied test objects (STL) that stress different parts of the system.

Each one targets a failure mode: tiny parts (detection), overhangs on stands
(rover under the object), holes, tall thin shapes, long low shapes, curved
surfaces. Output: data/test_objects/*.stl
"""
from pathlib import Path

import numpy as np
import open3d as o3d

OUT = Path(__file__).resolve().parent.parent / "data" / "test_objects"
OUT.mkdir(parents=True, exist_ok=True)
G = o3d.geometry.TriangleMesh


def box(w, d, h, x=0, y=0, z=0):
    m = G.create_box(w, d, h)
    m.translate((x - w / 2, y - d / 2, z))
    return m


def cyl_x(r, L, z, x=0):
    m = G.create_cylinder(r, L, resolution=64, split=8)
    m.rotate(m.get_rotation_matrix_from_xyz((0, np.pi / 2, 0)), center=(0, 0, 0))
    m.translate((x, 0, z))
    return m


def save(name, *parts):
    m = G()
    for p in parts:
        m += p
    m.merge_close_vertices(1e-6)
    m.compute_triangle_normals()
    v = np.asarray(m.vertices)
    print(f"{name:18s} size {np.round(v.max(0) - v.min(0), 2)}  area {m.get_surface_area():8.1f} m2  tris {len(m.triangles):,}")
    o3d.io.write_triangle_mesh(str(OUT / f"{name}.stl"), m)


# 1 small part on the floor (bracket-size)
save("small_part", box(0.8, 0.4, 0.25), box(0.15, 0.4, 0.5, x=0.325, z=0.25))
# 2 wing panel on two stands: overhang, underside only visible from below
save("wing_on_stands", box(14, 3.5, 0.35, z=1.8), box(0.4, 0.4, 1.8, x=-4.5), box(0.4, 0.4, 1.8, x=4.5))
# 3 fuselage section on cradles: curved, belly hidden from catwalks
save("fuselage_cradle", cyl_x(2.4, 22, z=3.2, x=0), box(1.0, 4.0, 1.2, x=-6), box(1.0, 4.0, 1.2, x=6))
# 4 large sphere (radome-like): curved, contact point at the floor
s = G.create_sphere(3.0, resolution=60)
s.translate((0, 0, 3.0))
save("radome_sphere", s)
# 5 ring with a hole (engine inlet ring)
t = G.create_torus(torus_radius=3.0, tube_radius=0.6, radial_resolution=60, tubular_resolution=30)
t.rotate(t.get_rotation_matrix_from_xyz((np.pi / 2, 0, 0)), center=(0, 0, 0))
t.translate((0, 0, 3.6))
save("inlet_ring", t, box(1.2, 1.4, 0.4))
# 6 tall thin tail fin
save("tail_fin", box(6.0, 0.5, 12.0), box(7.0, 2.5, 0.4))
# 7 rotor blade: very long, very thin, low
save("rotor_blade", box(25.0, 0.7, 0.12, z=0.6), box(0.3, 0.3, 0.6, x=-8), box(0.3, 0.3, 0.6, x=8))
# 8 vehicle-like block with wheels and a gap underneath
wheels = []
for x in (-1.6, 1.6):
    for y in (-0.9, 0.9):
        w = G.create_cylinder(0.4, 0.3, resolution=32)
        w.rotate(w.get_rotation_matrix_from_xyz((np.pi / 2, 0, 0)), center=(0, 0, 0))
        w.translate((x, y, 0.4))
        wheels.append(w)
save("ground_vehicle", box(5.0, 2.2, 1.4, z=0.5), box(2.5, 2.0, 0.8, x=-0.5, z=1.9), *wheels)

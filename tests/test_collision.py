"""Collision checker: thin obstacles between sample points, things inside the body, clear space.

    python -m pytest tests/test_collision.py -q
"""
import tempfile
from pathlib import Path

import numpy as np
import open3d as o3d

from hangarscan.common import load_json
from hangarscan.truth.audit import CollisionChecker
from hangarscan.truth.scene import TruthScene

ROOT = Path(__file__).resolve().parents[1]
HANGAR = ROOT / "data" / "hangar.stl"
BODY = [("chassis", (-0.5, -0.35, 0.05), (0.5, 0.35, 0.40)),
        ("scanner mast", (-0.12, -0.12, 0.40), (0.12, 0.12, 1.05))]


def _scene(mesh):
    site = load_json("site.json")
    f = Path(tempfile.mkdtemp()) / "obj.stl"
    mesh.compute_triangle_normals()
    o3d.io.write_triangle_mesh(str(f), mesh)
    return TruthScene(HANGAR, f, site, np.random.default_rng(0))


def _pole(x, y, dia=0.02, h=1.5):
    m = o3d.geometry.TriangleMesh.create_cylinder(dia / 2, h, resolution=16)
    m.translate((x, y, h / 2))
    return m


def test_thin_pole_between_old_sample_points_is_a_collision():
    # 2 cm pole through the chassis, in the middle of 4 of the old 8 cm sample columns
    # (x = -0.5 + 0.08 k, y = -0.35 + 0.08 k): 4.7 cm from the nearest old sample point
    ck = CollisionChecker(_scene(_pole(0.10, 0.09)), BODY)
    hit, clr, what, part = ck.check(0.0, 0.0, 0.0)
    assert hit and what == "object" and part in ("chassis", "scanner mast")


def test_small_box_inside_the_body_is_a_collision():
    m = o3d.geometry.TriangleMesh.create_box(0.03, 0.03, 0.03)
    m.translate((0.085, 0.075, 0.155))  # floats inside the chassis, centred between old sample points
    hit, _, what, _ = CollisionChecker(_scene(m), BODY).check(0.0, 0.0, 0.0)
    assert hit and what == "object"


def test_clear_space_is_not_a_collision():
    ck = CollisionChecker(_scene(_pole(0.60, 0.0)), BODY)  # 10 cm in front of the chassis
    hit, clr, _, _ = ck.check(0.0, 0.0, 0.0)
    assert not hit and 0.05 < clr < 0.15


def test_contact_with_the_hangar_wall():
    site = load_json("site.json")
    ck = CollisionChecker(_scene(_pole(0.0, 0.0)), BODY)
    x_wall = site["hangar"]["interior_x"][1]
    hit, _, what, _ = ck.check(x_wall - 0.49, 5.0, 0.0)  # chassis front 1 cm from the wall
    assert hit and what == "hangar"
    hit, _, _, _ = ck.check(x_wall - 0.70, 5.0, 0.0)     # 20 cm away
    assert not hit


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)

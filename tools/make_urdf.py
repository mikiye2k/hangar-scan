"""Write the URDF robot models that the 3-D viewer loads:

    viewer/models/faro_focus.urdf   FARO Focus Premium: base, pan head (continuous), mirror (continuous)
    viewer/models/rover.urdf        Clearpath Husky A200 + mast + FARO + Ouster OS0-32 + SICK nanoScan3

Meshes: Husky from Clearpath's husky_description (BSD-3), Ouster from Clearpath's
clearpath_sensors_description (BSD-3; the OS1 mesh, which has the same housing as the OS0).
The SICK nanoScan3 mesh comes from SICK's STEP file (part 1100334). FARO publishes no CAD of the
Focus Premium, so it is built to FARO's published dimensions, with its two real joints.

    python tools/make_urdf.py
"""
import json
from pathlib import Path

import numpy as np
import open3d as o3d

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "viewer" / "models"
HW = json.loads((ROOT / "config" / "hardware.json").read_text(encoding="utf-8"))

COLORS = {"husky_yellow": "0.949 0.718 0.020 1", "husky_black": "0.106 0.114 0.125 1",
          "metal": "0.545 0.576 0.612 1", "faro_body": "0.231 0.251 0.282 1", "faro_blue": "0.122 0.435 0.820 1",
          "faro_dark": "0.082 0.094 0.110 1", "faro_mirror": "0.788 0.839 0.890 1", "ouster_grey": "0.80 0.80 0.80 1",
          "sick_yellow": "0.957 0.765 0.000 1", "sick_black": "0.13 0.13 0.14 1"}


def materials():
    return "".join(f'  <material name="{n}"><color rgba="{c}"/></material>\n' for n, c in COLORS.items())


def visual(geom, mat, xyz=(0, 0, 0), rpy=(0, 0, 0)):
    f = lambda v: " ".join(f"{x:.5g}" for x in v)
    return (f'    <visual><origin xyz="{f(xyz)}" rpy="{f(rpy)}"/><geometry>{geom}</geometry>'
            f'<material name="{mat}"/></visual>\n')


def box(x, y, z):
    return f'<box size="{x:.5g} {y:.5g} {z:.5g}"/>'


def cyl(r, length):
    return f'<cylinder radius="{r:.5g}" length="{length:.5g}"/>'


def mesh(path):
    return f'<mesh filename="{path}"/>'


def link(name, visuals=""):
    return f'  <link name="{name}">\n{visuals}  </link>\n'


def joint(name, kind, parent, child, xyz=(0, 0, 0), rpy=(0, 0, 0), axis=None):
    f = lambda v: " ".join(f"{x:.5g}" for x in v)
    ax = f'<axis xyz="{f(axis)}"/>' if axis else ""
    return (f'  <joint name="{name}" type="{kind}"><parent link="{parent}"/><child link="{child}"/>'
            f'<origin xyz="{f(xyz)}" rpy="{f(rpy)}"/>{ax}</joint>\n')


def cad(folder, part):
    """A converted manufacturer CAD mesh, if present (relative to viewer/models)."""
    p = MODELS / folder / f"{part}.stl"
    return f"{folder}/{part}.stl" if p.exists() else None


def faro(prefix, parent, xyz):
    """FARO Focus Premium: 230 x 183 x 103 mm. Frame: z = vertical axis, x = scan direction at pan 0.
    Joints: pan (head about z) and mirror (about y)."""
    s = ""
    base = cad("faro", "base")
    s += link(f"{prefix}base", visual(mesh(base), "faro_dark") if base else
              visual(cyl(0.065, 0.03), "faro_dark", (0, 0, -0.105)))
    head = cad("faro", "head")
    if head:
        hv = visual(mesh(head), "faro_body")
    else:
        hv = "".join(visual(box(0.103, 0.068, 0.183), "faro_body", (0, sy * 0.081, 0)) +
                     visual(box(0.104, 0.069, 0.012), "faro_blue", (0, sy * 0.081, 0.06)) for sy in (-1, 1))
        hv += visual(box(0.103, 0.23, 0.03), "faro_body", (0, 0, -0.0765))
        hv += visual(box(0.004, 0.06, 0.05), "faro_dark", (-0.053, 0.081, 0.01))
    s += link(f"{prefix}head", hv)
    mir = cad("faro", "mirror")
    s += link(f"{prefix}mirror", visual(mesh(mir), "faro_mirror") if mir else
              visual(cyl(0.035, 0.006), "faro_mirror", rpy=(-np.pi / 2, 0, np.pi / 4)) +
              visual(cyl(0.012, 0.094), "faro_dark", rpy=(-np.pi / 2, 0, 0)))
    s += joint(f"{prefix}mount", "fixed", parent, f"{prefix}base", xyz)
    s += joint(f"{prefix}pan", "continuous", f"{prefix}base", f"{prefix}head", axis=(0, 0, 1))
    s += joint(f"{prefix}mirror", "continuous", f"{prefix}head", f"{prefix}mirror", (0, 0, 0.01), axis=(0, 1, 0))
    return s


def write(name, body):
    out = MODELS / name
    out.write_text(f'<?xml version="1.0"?>\n<robot name="{name[:-5]}">\n{materials()}{body}</robot>\n', encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


def main():
    write("faro_focus.urdf", link("world") + faro("", "world", (0, 0, 0)))

    plat = HW["platforms"]["husky_a200"] if "husky_a200" in HW["platforms"] else next(iter(HW["platforms"].values()))
    rail = o3d.io.read_triangle_mesh(str(MODELS / "husky" / "user_rail.stl"))
    plate_z = float(rail.get_max_bound()[2])             # top of the user rail, in base_link
    base_z = 0.13228                                      # base_link above the floor (husky_description)
    wheel_z = 0.03282                                     # wheel axle in base_link
    mast_top = plat.get("scanner_mast_height_m", 0.90)    # FARO centre above the floor
    ouster_xyz = np.array([0.30, 0.0, 0.50])              # OS0 optical centre (config mount point)
    sick_xyz = np.array([0.535, 0.0, 0.195])              # nanoScan3 optics centre (scan plane), front bumper

    s = link("base_footprint")
    s += link("base_link", visual(mesh("husky/base_link.stl"), "husky_black") +
              visual(mesh("husky/top_chassis.stl"), "husky_yellow") +
              visual(mesh("husky/user_rail.stl"), "metal") +
              visual(mesh("husky/top_plate.stl"), "metal", (0, 0, plate_z - 0.0063)))
    s += joint("base_joint", "fixed", "base_footprint", "base_link", (0, 0, base_z))
    for name, x, y in [("front_left", 0.256, 0.2775), ("front_right", 0.256, -0.2775),
                       ("rear_left", -0.256, 0.2775), ("rear_right", -0.256, -0.2775)]:
        s += link(f"{name}_wheel", visual(mesh("husky/wheel.stl"), "husky_black"))
        s += joint(f"{name}_wheel_joint", "continuous", "base_link", f"{name}_wheel", (x, y, wheel_z), axis=(0, 1, 0))

    # 80/20 1530 aluminium extrusion mast up to the FARO's tribrach
    mast_h = mast_top - 0.105 - (base_z + plate_z)
    s += link("scanner_mast", visual(box(0.045, 0.045, mast_h), "metal"))
    s += joint("scanner_mast_joint", "fixed", "base_link", "scanner_mast", (0, 0, plate_z + mast_h / 2))
    s += faro("faro_", "base_link", (0, 0, mast_top - base_z))

    # Ouster OS0-32 on a short post; the mesh origin is the bottom of the housing (74 mm tall)
    ouster_bottom = ouster_xyz[2] - 0.037
    post_h = ouster_bottom - (base_z + plate_z)
    s += link("lidar_post", visual(box(0.04, 0.04, post_h), "metal"))
    s += joint("lidar_post_joint", "fixed", "base_link", "lidar_post",
               (ouster_xyz[0], 0, plate_z + post_h / 2))
    s += link("ouster", visual(mesh("ouster/lidar.stl"), "ouster_grey") + visual(mesh("ouster/halo.stl"), "husky_black"))
    s += joint("ouster_joint", "fixed", "base_link", "ouster", (ouster_xyz[0], ouster_xyz[1], ouster_bottom - base_z))

    # SICK nanoScan3 (SICK STEP file, 102.5 x 106.6 x 80 mm); the mesh origin is the scan plane centre
    body, base = cad("sick", "nanoscan3_body"), cad("sick", "nanoscan3_base")
    s += link("sick_nanoscan3", visual(mesh(body), "sick_black") + visual(mesh(base), "sick_yellow") if body else
              visual(box(0.095, 0.1066, 0.080), "sick_yellow") +
              visual(cyl(0.048, 0.050), "sick_black", (0.05, 0, -0.005)))
    s += joint("sick_joint", "fixed", "base_link", "sick_nanoscan3", tuple(sick_xyz - [0, 0, base_z]))
    # machined 6061 bracket (BOM: rover sensor brackets): a 6 mm plate under the scanner, bolted to the front
    # of the chassis, and a riser down to it
    bottom = sick_xyz[2] - 0.0504
    s += link("sick_bracket", visual(box(0.15, 0.11, 0.006), "metal", (0, 0, -0.003)) +
              visual(box(0.006, 0.11, 0.08), "metal", (-0.072, 0, 0.034)))
    s += joint("sick_bracket_joint", "fixed", "base_link", "sick_bracket", (sick_xyz[0] - 0.02, 0, bottom - base_z))
    write("rover.urdf", s)


if __name__ == "__main__":
    main()

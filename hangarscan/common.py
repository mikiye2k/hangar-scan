"""Shared helpers. No STL access here: both the truth side and the pipeline import this module."""
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config"


def load_json(name):
    with open(CONFIG / name, encoding="utf-8-sig") as f:
        return json.load(f)


def rot_z(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def rot_x(deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])


def small_rotation(rx, ry, rz):
    """Rotation from small angles in radians (rotation vector)."""
    v = np.array([rx, ry, rz], float)
    th = np.linalg.norm(v)
    if th < 1e-12:
        return np.eye(3)
    k = v / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


@dataclass
class Pose:
    """Sensor-to-world transform: p_world = R @ p_sensor + t."""
    R: np.ndarray
    t: np.ndarray

    def to_world(self, p):
        return p @ self.R.T + self.t

    def to_sensor(self, p):
        return (p - self.t) @ self.R

    def as_dict(self):
        return {"R": self.R.round(9).tolist(), "t": self.t.round(6).tolist()}


def nominal_pose(position, yaw_deg, inverted):
    R = rot_z(yaw_deg)
    if inverted:
        R = R @ rot_x(180.0)
    return Pose(R, np.asarray(position, float))


def surveyed_targets(site):
    """Survey-target centres and their wall normals (the surveyed map the pipeline knows)."""
    h = site["hangar"]
    tg = site["targets"]
    (x0, x1), (y0, y1) = h["interior_x"], h["interior_y"]
    so, sp = tg["standoff_m"], tg["spacing_m"]
    pts, normals = [], []
    for z in tg["wall_heights_m"]:
        for x in np.arange(x0 + sp / 2, x1, sp):
            pts += [[x, y0 + so, z], [x, y1 - so, z]]
            normals += [[0, 1, 0], [0, -1, 0]]
        for y in np.arange(y0 + sp / 2, y1, sp):
            pts += [[x0 + so, y, z], [x1 - so, y, z]]
            normals += [[1, 0, 0], [-1, 0, 0]]
    return np.array(pts, float), np.array(normals, float)

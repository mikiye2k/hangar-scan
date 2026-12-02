"""Truth-side audit: collision checks during the run and the coverage score after it.

The scoring here mirrors the published judging rules: a ground-truth surface
point is covered when an output point lies within 3 mm of it; output points more
than 100 mm from the surface are ignored for coverage but reported.
"""
import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree

from ..common import rot_z


class CollisionChecker:
    def __init__(self, scene, body_boxes, grid=0.08):
        """body_boxes: list of (min_xyz, max_xyz) in the robot frame (x forward, z up, floor at 0)."""
        self.scene = scene
        pts = []
        for lo, hi in body_boxes:
            axes = [np.arange(lo[i], hi[i] + 1e-9, grid) for i in range(3)]
            g = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
            pts.append(g)
        self.body = np.concatenate(pts)

    def check(self, x, y, yaw_deg, tol=0.02):
        """Returns (collided, clearance_m, what) for the robot at a floor pose."""
        p = self.body @ rot_z(yaw_deg).T + np.array([x, y, 0.0])
        ans = self.scene.rc.compute_closest_points(o3d.core.Tensor(p.astype(np.float32)))
        cp = ans["points"].numpy()
        gid = ans["geometry_ids"].numpy()
        d = np.linalg.norm(cp - p, axis=1)
        i = int(np.argmin(d))
        what = "object" if gid[i] == self.scene.object_id else "hangar"
        return bool(d[i] < tol), float(d[i]), what


def score_cloud(scene, cloud_xyz, n_samples=2_000_000, seed=0):
    obj = scene.object
    gt = np.asarray(obj.sample_points_uniformly(n_samples, use_triangle_normal=False).points)
    area = obj.get_surface_area()
    res = {"object_surface_area_m2": round(area, 2), "output_points": int(len(cloud_xyz))}
    if len(cloud_xyz) == 0:
        res.update(coverage_3mm=0.0, coverage_100mm=0.0)
        return res
    tree = cKDTree(cloud_xyz)
    d, _ = tree.query(gt, k=1, distance_upper_bound=0.1, workers=-1)
    res["coverage_3mm_pct"] = round(100 * float(np.mean(d <= 0.003)), 3)
    res["coverage_10mm_pct"] = round(100 * float(np.mean(d <= 0.010)), 3)
    res["coverage_100mm_pct"] = round(100 * float(np.mean(d <= 0.100)), 3)
    # Point error against the true object surface (subsample for speed).
    rng = np.random.default_rng(seed)
    sub = cloud_xyz[rng.choice(len(cloud_xyz), min(len(cloud_xyz), 1_000_000), replace=False)]
    rc = o3d.t.geometry.RaycastingScene()
    rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(obj))
    e = rc.compute_distance(o3d.core.Tensor(sub.astype(np.float32))).numpy()
    keep = e <= 0.1
    res["points_within_100mm_pct"] = round(100 * float(keep.mean()), 3)
    res["rms_error_mm"] = round(1000 * float(np.sqrt(np.mean(e[keep] ** 2))), 3) if keep.any() else None
    res["median_error_mm"] = round(1000 * float(np.median(e[keep])), 3) if keep.any() else None
    return res

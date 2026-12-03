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
    def __init__(self, scene, body_parts, grid=0.08, wheels=None):
        """body_parts: list of (part_name, min_xyz, max_xyz) boxes in the robot frame
        (x forward, z up, floor at 0). wheels: (wheelbase_m, track_m, tyre_width_m) for the
        tyre contact check, which catches anything lying on the floor (hoses, cables)."""
        self.scene = scene
        self.obj_rc = o3d.t.geometry.RaycastingScene()  # object only: the floor itself is never a contact
        self.obj_rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(scene.object))
        self.tyres = None
        if wheels:
            wb, tr, w = wheels
            self.tyres = np.array([(sx * wb / 2, sy * tr / 2 + dy) for sx in (-1, 1) for sy in (-1, 1)
                                   for dy in (-w / 2, 0.0, w / 2)])
        pts, names = [], []
        for name, lo, hi in body_parts:
            axes = [np.arange(lo[i], hi[i] + 1e-9, grid) for i in range(3)]
            g = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
            pts.append(g)
            names += [name] * len(g)
        self.body = np.concatenate(pts)
        self.part = np.array(names)

    def _closest(self, p):
        ans = self.scene.rc.compute_closest_points(o3d.core.Tensor(np.asarray(p, np.float32)))
        cp = ans["points"].numpy()
        gid = ans["geometry_ids"].numpy()
        d = np.linalg.norm(cp - p, axis=1)
        # the floor the wheels stand on is not an obstacle: ignore it for clearance and contact
        on_floor = (gid == self.scene.hangar_id) & (cp[:, 2] <= self.scene.site["hangar"]["floor_z"] + 0.01)
        d[on_floor] = np.inf
        return d, gid

    def check(self, x, y, yaw_deg, tol=0.02):
        """Returns (collided, clearance_m, what_was_hit, robot_part) for the robot at a floor pose."""
        p = self.body @ rot_z(yaw_deg).T + np.array([x, y, 0.0])
        d, gid = self._closest(p)
        i = int(np.argmin(d))
        what = "object" if gid[i] == self.scene.object_id else "hangar"
        return bool(d[i] < tol), float(d[i]), what, str(self.part[i])

    def check_tyres(self, p0, p1, yaw_deg, tol=0.02, step=0.02, z=0.01):
        """Tyre tracks from floor position p0 to p1: returns (collided, clearance_m, where) for
        anything of the object lying on the floor under the tyres."""
        if self.tyres is None:
            return False, np.inf, None
        p0, p1 = np.asarray(p0, float)[:2], np.asarray(p1, float)[:2]
        n = max(2, int(np.linalg.norm(p1 - p0) / step) + 1)
        centres = np.linspace(p0, p1, n)
        tyre = self.tyres @ rot_z(yaw_deg)[:2, :2].T
        q = (centres[:, None, :] + tyre[None]).reshape(-1, 2)
        q = np.c_[q, np.full(len(q), z)].astype(np.float32)
        # distance only: an inside/outside test is unreliable on meshes made of overlapping parts
        d = self.obj_rc.compute_distance(o3d.core.Tensor(q)).numpy()
        i = int(np.argmin(d))
        return bool(d[i] < tol), float(d[i]), q[i]


def static_object_clearance(scene, points):
    """Distance from installed equipment (sample points) to the object only. The mounts are
    attached to the hangar, so only contact with the object counts as a collision."""
    rc = o3d.t.geometry.RaycastingScene()
    rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(scene.object))
    q = o3d.core.Tensor(np.asarray(points, np.float32))
    d = rc.compute_distance(q).numpy()
    inside = rc.compute_occupancy(q, nsamples=3).numpy() > 0.5  # equipment buried inside the object
    d[inside] = 0.0
    return d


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

"""Truth-side audit: collision checks during the run and the coverage score after it.

The scoring here mirrors the published judging rules: a ground-truth surface
point is covered when an output point lies within 3 mm of it; output points more
than 100 mm from the surface are ignored for coverage but reported.
"""
import numpy as np
import open3d as o3d
from scipy.spatial import cKDTree

from ..common import rot_z


def _axis(lo, hi, step):
    """Samples from lo to hi inclusive, no more than step apart."""
    return np.linspace(lo, hi, max(2, int(np.ceil((hi - lo) / step - 1e-9)) + 1))


def _grid(lo, hi, step):
    return np.stack(np.meshgrid(*[_axis(lo[i], hi[i], step) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)


def _box_surface(lo, hi, step):
    """Points on the 6 faces of a box, no more than step apart."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    out = []
    for ax in range(3):
        u, v = [a for a in range(3) if a != ax]
        U, V = np.meshgrid(_axis(lo[u], hi[u], step), _axis(lo[v], hi[v], step), indexing="ij")
        for c in (lo[ax], hi[ax]):
            f = np.empty((U.size, 3))
            f[:, ax], f[:, u], f[:, v] = c, U.ravel(), V.ravel()
            out.append(f)
    return np.concatenate(out)


class CollisionChecker:
    """Contact between the rover and the object or the hangar structure.

    Each body part is a box. Coarse points (8 cm) give the clearance and rule out contact
    quickly. When something is close, the box is checked densely: its faces every 1.5 cm
    (contact within tol) and its inside every 3 cm (anything inside the body), so a thin
    pole or rail cannot slip between the sample points."""

    COARSE, FACE, INNER, INSET = 0.08, 0.015, 0.03, 0.015

    def __init__(self, scene, body_parts, grid=None, wheels=None):
        """body_parts: list of (part_name, min_xyz, max_xyz) boxes in the robot frame
        (x forward, z up, floor at 0). wheels: (wheelbase_m, track_m, tyre_width_m) for the
        tyre contact check, which catches anything lying on the floor (hoses, cables)."""
        self.scene = scene
        self.obj_rc = o3d.t.geometry.RaycastingScene()  # object only: the floor itself is never a contact
        self.obj_rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(scene.object))
        # object + hangar without its floor (the wheels stand on the floor; it is not an obstacle)
        h = scene.hangar
        v, t = np.asarray(h.vertices), np.asarray(h.triangles)
        keep = ~np.all(v[t][:, :, 2] <= scene.site["hangar"]["floor_z"] + 0.01, axis=1)
        walls = o3d.geometry.TriangleMesh(h.vertices, o3d.utility.Vector3iVector(t[keep]))
        self.rc = o3d.t.geometry.RaycastingScene()
        self.hangar_id = self.rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(walls))
        self.object_id = self.rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(scene.object))
        self.tyres = None
        if wheels:
            wb, tr, w = wheels
            self.tyres = np.array([(sx * wb / 2, sy * tr / 2 + dy) for sx in (-1, 1) for sy in (-1, 1)
                                   for dy in (-w / 2, 0.0, w / 2)])
        self.parts = []
        for name, lo, hi in body_parts:
            lo, hi = np.asarray(lo, float), np.asarray(hi, float)
            inner = _grid(lo + self.INSET, hi - self.INSET, self.INNER) if np.all(hi - lo > 2 * self.INSET) \
                else np.zeros((0, 3))
            self.parts.append((name, _grid(lo, hi, self.COARSE), _box_surface(lo, hi, self.FACE), inner))
        # any point in a coarse cell is within half its diagonal of a sample
        self.coarse_reach = self.COARSE * np.sqrt(3) / 2
        self.inner_reach = self.INNER * np.sqrt(3) / 2

    def _closest(self, p):
        ans = self.rc.compute_closest_points(o3d.core.Tensor(np.asarray(p, np.float32)))
        d = np.linalg.norm(ans["points"].numpy() - p, axis=1)
        return d, ans["geometry_ids"].numpy()

    def check(self, x, y, yaw_deg, tol=0.02):
        """Returns (collided, clearance_m, what_was_hit, robot_part) for the robot at a floor pose."""
        R, o = rot_z(yaw_deg).T, np.array([x, y, 0.0])
        best = (False, np.inf, "hangar", "")
        for name, coarse, face, inner in self.parts:
            d, gid = self._closest(coarse @ R + o)
            i = int(np.argmin(d))
            if d[i] > self.coarse_reach + tol:  # nothing can be inside this part or within tol of it
                if d[i] < best[1] and not best[0]:
                    best = (False, float(d[i]), "object" if gid[i] == self.object_id else "hangar", name)
                continue
            df, gf = self._closest(face @ R + o)
            j = int(np.argmin(df))
            hit, clr, g = bool(df[j] < tol), float(df[j]), gf[j]
            if len(inner):
                di, gi = self._closest(inner @ R + o)
                k = int(np.argmin(di))
                if di[k] < self.inner_reach:  # something is inside the body
                    hit, clr, g = True, 0.0, gi[k]
            what = "object" if g == self.object_id else "hangar"
            if (hit and not best[0]) or (hit == best[0] and clr < best[1]):
                best = (hit, clr, what, name)
        return best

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

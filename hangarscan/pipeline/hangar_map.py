"""The published hangar map (hangar STL only) and queries against it."""
import numpy as np
import open3d as o3d


class HangarMap:
    def __init__(self, hangar_stl, site):
        self.site = site
        mesh = o3d.t.io.read_triangle_mesh(str(hangar_stl))
        self.rc = o3d.t.geometry.RaycastingScene()
        self.rc.add_triangles(mesh)

    def distance(self, pts, chunk=4_000_000):
        out = np.empty(len(pts), np.float32)
        for i in range(0, len(pts), chunk):
            q = o3d.core.Tensor(np.ascontiguousarray(pts[i:i + chunk], np.float32))
            out[i:i + chunk] = self.rc.compute_distance(q).numpy()
        return out

    def distance_above_floor(self, pts, floor_tol=0.02):
        """Distance to hangar structure other than the floor (inf where the nearest surface is the floor)."""
        ans = self.rc.compute_closest_points(o3d.core.Tensor(np.ascontiguousarray(pts, np.float32)))
        cp = ans["points"].numpy()
        d = np.linalg.norm(cp - pts, axis=1)
        d[cp[:, 2] <= self.site["hangar"]["floor_z"] + floor_tol] = np.inf
        return d

    def not_hangar(self, pts, tol):
        """Mask of points that are inside the hangar, above the floor and not on hangar structure."""
        h = self.site["hangar"]
        m = (pts[:, 0] > h["interior_x"][0] + tol) & (pts[:, 0] < h["interior_x"][1] - tol)
        m &= (pts[:, 1] > h["interior_y"][0] + tol) & (pts[:, 1] < h["interior_y"][1] - tol)
        m &= pts[:, 2] > h["floor_z"] + tol
        idx = np.nonzero(m)[0]
        m[idx] = self.distance(pts[idx]) > tol
        return m

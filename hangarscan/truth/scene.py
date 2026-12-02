"""Truth-side world: hangar + unknown object, placed as in its STL file (or at a random pose for testing)."""
import numpy as np
import open3d as o3d

from ..common import Pose, nominal_pose, rot_z, small_rotation, surveyed_targets


class TruthScene:
    def __init__(self, hangar_stl, object_stl, site, rng, tilt_deg=0.0, pose=None, random_pose=False):
        self.site = site
        self.rng = rng
        self.hangar = o3d.io.read_triangle_mesh(str(hangar_stl))
        obj = o3d.io.read_triangle_mesh(str(object_stl))
        if pose is None:  # default: the object stays exactly where the STL file puts it (as the judges place it)
            pose = self._random_pose(obj, tilt_deg) if random_pose else (np.eye(3), np.zeros(3))
        self.object_pose = pose
        obj.rotate(self.object_pose[0], center=(0, 0, 0))
        obj.translate(self.object_pose[1])
        obj.compute_triangle_normals()
        self.object = obj

        self.rc = o3d.t.geometry.RaycastingScene()
        self.hangar_id = self.rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(self.hangar))
        self.object_id = self.rc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(obj))

        # True target centres = surveyed centres + survey error.
        pts, normals = surveyed_targets(site)
        s = site["install_error"]["target_survey_sigma_mm"] / 1000.0
        self.target_pts = pts + rng.normal(0, s, pts.shape)
        self.target_normals = normals

    def _random_pose(self, mesh, tilt_deg):
        h = self.site["hangar"]
        R = rot_z(self.rng.uniform(0, 360))
        if tilt_deg > 0:
            t = np.radians(tilt_deg)
            R = small_rotation(*self.rng.uniform(-t, t, 3)) @ R
        v = np.asarray(mesh.vertices) @ R.T
        lo, hi = v.min(0), v.max(0)
        margin = 2.5
        xr = (h["interior_x"][0] + margin - lo[0], h["interior_x"][1] - margin - hi[0])
        yr = (h["interior_y"][0] + margin - lo[1], h["interior_y"][1] - margin - hi[1])
        tx = self.rng.uniform(*xr) if xr[0] < xr[1] else -(lo[0] + hi[0]) / 2
        ty = self.rng.uniform(*yr) if yr[0] < yr[1] else -(lo[1] + hi[1]) / 2
        tz = h["floor_z"] - lo[2]
        return R, np.array([tx, ty, tz])

    def true_fixed_pose(self, spec):
        """Installed pose = drawing pose + installation error (unknown to the pipeline)."""
        e = self.site["install_error"]
        p = nominal_pose(spec["position"], spec["yaw_deg"], spec["inverted"])
        a = np.radians(e["angle_sigma_deg"])
        dR = small_rotation(*self.rng.normal(0, a, 3))
        return Pose(dR @ p.R, p.t + self.rng.normal(0, e["position_sigma_m"], 3))

    def cast(self, origins, dirs):
        rays = np.hstack([origins, dirs]).astype(np.float32)
        ans = self.rc.cast_rays(o3d.core.Tensor(rays))
        return ans["t_hit"].numpy(), ans["primitive_normals"].numpy(), ans["geometry_ids"].numpy()

    def distance(self, pts):
        return self.rc.compute_distance(o3d.core.Tensor(np.asarray(pts, np.float32))).numpy()

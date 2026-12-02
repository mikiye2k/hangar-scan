"""Truth-side model of a terrestrial laser scanner (FARO Focus Premium class).

Casts one ray per measurement at the instrument's angular grid, from the TRUE
pose, and returns what the instrument reports: points in its own frame with
range noise, range bias and angular noise. Returns at grazing incidence beyond
the spec limit, or outside the range limits, are dropped.
"""
import numpy as np

ARCSEC = np.pi / (180 * 3600)


def lidar2d_scan(scene, x, y, yaw_deg, spec, rng):
    """Truth-side 2-D lidar (SICK TiM571 class) on the rover: one horizontal sweep at the mount
    height from the TRUE rover pose. Returns hit points in the sensor frame (x forward)."""
    h = spec["mount_height_m"]
    half = np.radians(spec["fov_horizontal_deg"] / 2)
    a = np.arange(-half, half, np.radians(spec["angular_resolution_deg"]))
    yaw = np.radians(yaw_deg)
    d_w = np.stack([np.cos(a + yaw), np.sin(a + yaw), np.zeros_like(a)], 1)
    t, _, _ = scene.cast(np.broadcast_to([x, y, h], d_w.shape), d_w)
    ok = np.isfinite(t) & (t >= spec["range_min_m"]) & (t <= spec["range_max_m"])
    r = t[ok] + rng.normal(0, spec["ranging_noise_mm"] / 1000.0, ok.sum())
    return np.stack([r * np.cos(a[ok]), r * np.sin(a[ok]), np.full(ok.sum(), h)], 1)


class TruthScanner:
    def __init__(self, scene, pose, spec, rng):
        self.scene, self.pose, self.spec, self.rng = scene, pose, spec, rng
        self.bias = rng.normal(0, spec["ranging_error_systematic_mm"] / 2000.0)  # per-instrument
        self.el_min = np.radians(spec["elevation_min_deg"])
        self.el_max = np.radians(spec["elevation_max_deg"])

    def rays_in_window(self, az0, az1, el0, el1, step):
        el0, el1 = max(el0, self.el_min), min(el1, self.el_max)
        n_az = max(1, int(np.ceil((az1 - az0) / step)))
        n_el = max(1, int(np.ceil((el1 - el0) / step)))
        return n_az, n_el, el0, el1

    def scan(self, az0, az1, el0, el1, step, chunk=3_000_000):
        """Window scan in the sensor frame (radians). Returns (points_sensor_frame float32, n_rays)."""
        s = self.spec
        n_az, n_el, el0, el1 = self.rays_in_window(az0, az1, el0, el1, step)
        az = az0 + (np.arange(n_az) + 0.5) * step
        el = el0 + (np.arange(n_el) + 0.5) * step
        rows = max(1, chunk // n_az)
        out = []
        sig_a = s["angular_accuracy_arcsec"] * ARCSEC
        max_inc = np.cos(np.radians(s["max_incidence_deg"]))
        for i in range(0, n_el, rows):
            E, A = np.meshgrid(el[i:i + rows], az, indexing="ij")
            E, A = E.ravel(), A.ravel()
            d_s = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], 1)
            d_w = d_s @ self.pose.R.T
            o_w = np.broadcast_to(self.pose.t, d_w.shape)
            t, nrm, _ = self.scene.cast(o_w, d_w)
            ok = np.isfinite(t) & (t >= s["range_min_m"]) & (t <= s["range_max_m"])
            cosi = np.abs(np.einsum("ij,ij->i", nrm, d_w))
            ok &= cosi >= max_inc
            if not ok.any():
                continue
            r = t[ok]
            sig_r = (s["ranging_noise_mm_at_10m"] + s["ranging_noise_mm_per_m"] * np.maximum(r - 10, 0)) / 1000.0
            r = r + self.bias + self.rng.normal(0, 1, r.size) * sig_r
            a = A[ok] + self.rng.normal(0, sig_a, r.size)
            e = E[ok] + self.rng.normal(0, sig_a, r.size)
            p = np.stack([r * np.cos(e) * np.cos(a), r * np.cos(e) * np.sin(a), r * np.sin(e)], 1)
            out.append(p.astype(np.float32))
        pts = np.concatenate(out) if out else np.zeros((0, 3), np.float32)
        return pts, n_az * n_el

    def observe_targets(self):
        """Detected survey-target centres in the sensor frame: (indices, centres)."""
        s, sc = self.spec, self.scene
        d = sc.target_pts - self.pose.t
        dist = np.linalg.norm(d, axis=1)
        u = d / dist[:, None]
        facing = -np.einsum("ij,ij->i", u, sc.target_normals) > np.cos(np.radians(70))
        t, _, _ = sc.cast(np.broadcast_to(self.pose.t, u.shape), u)
        visible = facing & (dist <= s["target_max_range_m"]) & (t >= dist - 0.03)
        # elevation limit of the instrument
        u_s = u @ self.pose.R
        visible &= np.arcsin(np.clip(u_s[:, 2], -1, 1)) >= self.el_min
        idx = np.nonzero(visible)[0]
        sig = (s["target_center_noise_mm"] + s["target_center_noise_mm_per_m"] * dist[idx]) / 1000.0
        meas_w = sc.target_pts[idx] + self.rng.normal(0, 1, (idx.size, 3)) * sig[:, None]
        return idx, self.pose.to_sensor(meas_w)

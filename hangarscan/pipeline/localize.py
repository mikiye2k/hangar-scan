"""Scanner pose estimation from coded survey targets (rule 8: no ground-truth poses)."""
import numpy as np

from ..common import Pose


def fit_pose(meas_sensor, surveyed_world, weights=None):
    """Weighted least-squares rigid fit: surveyed ~= R @ meas + t (Kabsch)."""
    w = np.ones(len(meas_sensor)) if weights is None else np.asarray(weights, float)
    w = w / w.sum()
    ms = (w[:, None] * meas_sensor).sum(0)
    mw = (w[:, None] * surveyed_world).sum(0)
    H = ((meas_sensor - ms) * w[:, None]).T @ (surveyed_world - mw)
    U, _, Vt = np.linalg.svd(H)
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    R = Vt.T @ D @ U.T
    return Pose(R, mw - R @ ms)


def localize(ids, meas_sensor, surveyed, min_targets=4):
    """Returns (pose, rms_residual_mm, n_targets) or (None, None, n) if too few targets."""
    if len(ids) < min_targets:
        return None, None, len(ids)
    world = surveyed[ids]
    dist = np.linalg.norm(meas_sensor, axis=1)
    w = 1.0 / (0.5 + 0.03 * dist) ** 2  # matches the target-centre noise model of the instrument
    pose = fit_pose(meas_sensor, world, w)
    # one robust pass: drop targets with large residuals, refit
    res = np.linalg.norm(pose.to_world(meas_sensor) - world, axis=1)
    keep = res < max(0.005, 3 * np.median(res))
    if keep.sum() >= min_targets and not keep.all():
        pose = fit_pose(meas_sensor[keep], world[keep], w[keep])
        res = np.linalg.norm(pose.to_world(meas_sensor[keep]) - world[keep], axis=1)
    return pose, float(1000 * np.sqrt(np.mean(res ** 2))), int(len(res))

"""Stitch the registered scans into one cleaned point cloud and write the PLY output."""
import numpy as np
import open3d as o3d


def refine_icp(src_world, ref_world, max_corr=0.05, max_iter=30):
    """Point-to-plane ICP of one scan onto the reference cloud. Returns (4x4 correction, fitness, rmse)."""
    s = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(src_world))
    r = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(ref_world))
    r.estimate_normals(o3d.geometry.KDTreeSearchParamHybrid(radius=0.1, max_nn=20))
    reg = o3d.pipelines.registration.registration_icp(
        s, r, max_corr, np.eye(4),
        o3d.pipelines.registration.TransformationEstimationPointToPlane(),
        o3d.pipelines.registration.ICPConvergenceCriteria(max_iteration=max_iter))
    return reg.transformation, reg.fitness, reg.inlier_rmse


def voxel_merge(pts, tags, voxel):
    """Average points inside each voxel (reduces noise and duplicate overlap); keeps one sensor tag."""
    if len(pts) == 0:
        return np.zeros((0, 3), np.float32), np.zeros(0, np.uint8)
    # one axis at a time, so a 100-million-point cloud fits in the memory of a 16 GB laptop
    lo = np.floor(pts.min(0) / voxel)
    hi = np.floor(pts.max(0) / voxel)
    dims = (hi - lo + 1).astype(np.int64)
    lin = np.zeros(len(pts), np.int64)
    for c in range(3):
        k = np.floor(pts[:, c] / voxel)
        k -= lo[c]
        lin *= dims[c]
        lin += k.astype(np.int64)
        del k
    order = np.argsort(lin, kind="stable")
    lin = lin[order]
    starts = np.r_[0, np.nonzero(np.diff(lin))[0] + 1]
    counts = np.diff(np.r_[starts, len(lin)])
    del lin
    out = np.empty((len(starts), 3), np.float32)
    for c in range(3):
        out[:, c] = np.add.reduceat(pts[order, c].astype(np.float64), starts) / counts
    return out, tags[order[starts]]


def clean(pts, tags, hangar_map, obj_tree, voxel=0.002, near_obj=0.4):
    """Crop to the interior, drop hangar structure and floor, keep points near the detected
    object (obj_tree: KD-tree of the coarse object points), then voxel-merge."""
    keep = hangar_map.not_hangar(pts, 0.025)
    pts, tags = pts[keep], tags[keep]
    d, _ = obj_tree.query(pts, k=1, distance_upper_bound=near_obj, workers=-1)
    keep = np.isfinite(d)
    pts, tags = pts[keep], tags[keep]
    return voxel_merge(pts, tags, voxel)


def write_ply(path, pts, tags, comment="GMR Hangar Scan Challenge submission"):
    n = len(pts)
    header = (f"ply\nformat binary_little_endian 1.0\ncomment {comment}\n"
              f"element vertex {n}\nproperty float x\nproperty float y\nproperty float z\n"
              "property uchar sensor\nend_header\n").encode("ascii")
    rec = np.empty(n, dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("s", "u1")])
    rec["x"], rec["y"], rec["z"] = pts[:, 0], pts[:, 1], pts[:, 2]
    rec["s"] = tags
    with open(path, "wb") as f:
        f.write(header)
        f.write(rec.tobytes())

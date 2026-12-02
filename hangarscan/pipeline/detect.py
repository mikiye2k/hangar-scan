"""Find the unknown object: everything the scanners see that the hangar map does not explain."""
import numpy as np
import open3d as o3d


def voxel_down(pts, voxel):
    pc = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(np.asarray(pts, np.float64)))
    return np.asarray(pc.voxel_down_sample(voxel).points)


def detect_object(world_pts, hangar_map, exclude_boxes=(), voxel=0.10, tol=0.15):
    """world_pts: coarse points in the world frame. Returns object points (voxelized) or empty."""
    p = voxel_down(world_pts, voxel)
    p = p[hangar_map.not_hangar(p, tol)]
    for lo, hi in exclude_boxes:  # our own robots parked at known spots
        p = p[~np.all((p >= lo) & (p <= hi), axis=1)]
    if len(p) == 0:
        return p
    pc = o3d.geometry.PointCloud(o3d.utility.Vector3dVector(p))
    labels = np.asarray(pc.cluster_dbscan(eps=4 * voxel, min_points=4))
    keep = np.zeros(len(p), bool)
    for lab in np.unique(labels[labels >= 0]):
        m = labels == lab
        if m.sum() >= 8:  # ignore specks (dust, multipath); 8 voxels ~ a 0.3 m part
            keep |= m
    return p[keep]

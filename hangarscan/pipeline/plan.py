"""Scan planning from sensed data only: scan windows for the fixed scanners,
stations and paths for the rover."""
import heapq

import numpy as np
from scipy.spatial import cKDTree

TWO_PI = 2 * np.pi


def covering_arc(angles):
    """Smallest arc [a0, a1] (a1 > a0) that covers all angles (radians)."""
    a = np.sort(np.mod(angles, TWO_PI))
    gaps = np.diff(np.concatenate([a, [a[0] + TWO_PI]]))
    k = int(np.argmax(gaps))
    a0 = a[(k + 1) % len(a)]
    a1 = a0 + (TWO_PI - gaps[k])
    return a0, a1


def scan_window(pose, obj_pts, spec, spacing_m, max_rays, margin_deg=1.5, max_range=None):
    """Angular window and step for one scanner so the object gets ~spacing_m point spacing."""
    p = pose.to_sensor(obj_pts)
    r = np.linalg.norm(p, axis=1)
    m = r > spec["range_min_m"]
    if max_range:
        m &= r < max_range
    if m.sum() < 10:
        return None
    p, r = p[m], r[m]
    az = np.arctan2(p[:, 1], p[:, 0])
    el = np.arcsin(np.clip(p[:, 2] / r, -1, 1))
    mg = np.radians(margin_deg)
    a0, a1 = covering_arc(az)
    a0, a1 = a0 - mg, a1 + mg
    e0 = max(el.min() - mg, np.radians(spec["elevation_min_deg"]))
    e1 = min(el.max() + mg, np.radians(spec["elevation_max_deg"]))
    step = max(spacing_m / np.median(r), np.radians(spec["finest_step_deg"]))
    rays = (a1 - a0) * (e1 - e0) / step ** 2
    if rays > max_rays:
        step *= np.sqrt(rays / max_rays)
    return {"az0": a0, "az1": a1, "el0": e0, "el1": e1, "step": step,
            "est_rays": int((a1 - a0) * (e1 - e0) / step ** 2)}


class FloorGrid:
    """2-D occupancy grid of the hangar floor for the rover, built from sensed points
    plus the published hangar map."""

    def __init__(self, site, hangar_map, cell=0.25, robot_top=1.3, inflate=0.9):
        h = site["hangar"]
        self.x0, self.y0 = h["interior_x"][0], h["interior_y"][0]
        self.cell = cell
        self.nx = int((h["interior_x"][1] - self.x0) / cell)
        self.ny = int((h["interior_y"][1] - self.y0) / cell)
        self.robot_top = robot_top
        self.inflate = inflate
        cx, cy = np.meshgrid(self.x0 + (np.arange(self.nx) + 0.5) * cell,
                             self.y0 + (np.arange(self.ny) + 0.5) * cell, indexing="ij")
        self.centers = np.stack([cx.ravel(), cy.ravel()], 1)
        # static obstacles from the hangar map (walls, stairs, columns) at rover body heights
        blocked = np.zeros(self.nx * self.ny, bool)
        for z in (0.2, 0.7, 1.2):
            q = np.c_[self.centers, np.full(len(self.centers), z)]
            blocked |= hangar_map.distance_above_floor(q) < inflate
        self.static = blocked.reshape(self.nx, self.ny)
        self.dynamic = np.zeros_like(self.static)

    def idx(self, xy):
        i = np.clip(((xy[..., 0] - self.x0) / self.cell).astype(int), 0, self.nx - 1)
        j = np.clip(((xy[..., 1] - self.y0) / self.cell).astype(int), 0, self.ny - 1)
        return i, j

    def add_obstacles(self, world_pts):
        """Sensed points at rover body height block the floor around them (inflated)."""
        p = world_pts[(world_pts[:, 2] > 0.04) & (world_pts[:, 2] < self.robot_top + 0.3)]
        if len(p) == 0:
            return
        tree = cKDTree(p[:, :2])
        near = tree.query_ball_point(self.centers, self.inflate, return_length=True) > 0
        self.dynamic |= near.reshape(self.nx, self.ny)

    @property
    def blocked(self):
        return self.static | self.dynamic

    def free(self, xy):
        i, j = self.idx(np.asarray(xy))
        return ~self.blocked[i, j]

    def astar(self, start, goal):
        """8-connected A*. Returns list of world xy waypoints or None."""
        B = self.blocked.copy()
        s, g = tuple(map(int, self.idx(np.asarray(start)))), tuple(map(int, self.idx(np.asarray(goal))))
        B[s] = False  # the robot's own cell
        if B[g]:
            return None
        D = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        openq = [(0.0, s)]
        cost = {s: 0.0}
        prev = {}
        while openq:
            _, c = heapq.heappop(openq)
            if c == g:
                path = [c]
                while c in prev:
                    c = prev[c]
                    path.append(c)
                path = path[::-1]
                return [(self.x0 + (i + 0.5) * self.cell, self.y0 + (j + 0.5) * self.cell) for i, j in path]
            for di, dj, w in D:
                n = (c[0] + di, c[1] + dj)
                if not (0 <= n[0] < self.nx and 0 <= n[1] < self.ny) or B[n]:
                    continue
                nc = cost[c] + w
                if nc < cost.get(n, 1e18):
                    cost[n] = nc
                    prev[n] = c
                    heapq.heappush(openq, (nc + np.hypot(n[0] - g[0], n[1] - g[1]), n))
        return None


def path_length(path):
    p = np.asarray(path)
    return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) if len(p) > 1 else 0.0


def simplify(path, grid):
    """Drop waypoints while the straight segment stays in free cells."""
    if len(path) < 3:
        return path
    out = [path[0]]
    i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1:
            seg = np.linspace(path[i], path[j], max(2, int(np.hypot(*np.subtract(path[j], path[i])) / (grid.cell / 2))))
            if grid.free(seg).all():
                break
            j -= 1
        out.append(path[j])
        i = j
    return out


class UndersideTargets:
    """What the rover must see from the floor, as 0.5 m floor cells:

    * underside cells: under any sensed object surface. A cell at height h above
      the scanner is seen well only from within ~2.7 h horizontally (incidence
      under ~70 deg), so each cell gets its own view radius.
    * low-side cells: around object parts below 1.5 m, which the high fixed
      scanners see only at grazing angles.
    """

    def __init__(self, obj_pts, scanner_h, cell=0.5, min_height=0.3):
        p = obj_pts[obj_pts[:, 2] > min_height]
        keys = np.unique(np.floor(p[:, :2] / cell).astype(int), axis=0)
        under = (keys + 0.5) * cell
        _, nn = cKDTree(p[:, :2]).query(under)
        h = p[nn, 2] - scanner_h  # lowest sensed surface above each cell, relative to the scanner
        r_under = np.clip(2.7 * h, 2.5, 9.0)
        low = obj_pts[obj_pts[:, 2] < 1.5]
        if len(low):
            lk = np.unique(np.floor(low[:, :2] / cell).astype(int), axis=0)
            low_cells = (lk + 0.5) * cell
        else:
            low_cells = np.zeros((0, 2))
        self.cells = np.vstack([under, low_cells])
        self.radius = np.r_[r_under, np.full(len(low_cells), 6.0)]
        self.seen = np.zeros(len(self.cells), bool)

    def _hit(self, xy):
        return np.linalg.norm(self.cells - xy, axis=1) < self.radius

    def gain(self, xy, _view_r=None):
        return int((self._hit(xy) & ~self.seen).sum())

    def mark(self, xy, _view_r=None):
        self.seen |= self._hit(xy)


def candidate_stations(obj_pts, grid, spacing, pad=6.0):
    lo, hi = obj_pts[:, :2].min(0) - pad, obj_pts[:, :2].max(0) + pad
    xs = np.arange(lo[0], hi[0] + 1e-6, spacing)
    ys = np.arange(lo[1], hi[1] + 1e-6, spacing)
    c = np.stack(np.meshgrid(xs, ys, indexing="ij"), -1).reshape(-1, 2)
    return c[grid.free(c)]

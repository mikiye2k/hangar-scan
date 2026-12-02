"""The executor: the ONLY module that imports both the truth side and the pipeline.

It plays the role of the real world. The pipeline decides what to do (which
scans, which stations, which paths); the truth side carries it out and returns
only what real instruments would report. Collisions and scores are audited on
the truth side and are never fed back into the pipeline's decisions.
"""
import json
import time
from pathlib import Path

import numpy as np

from scipy.spatial import cKDTree

from .common import Pose, load_json, rot_z, small_rotation, surveyed_targets
from .pipeline import detect, localize, merge, plan
from .pipeline.battery import Battery
from .pipeline.hangar_map import HangarMap
from .truth.audit import CollisionChecker, score_cloud
from .truth.scanner import TruthScanner
from .truth.scene import TruthScene


LOG_HOOK = None  # optional callable(str), used by the web app to stream progress


def log(msg):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    if LOG_HOOK:
        LOG_HOOK(line)


QUALITY = {
    "quick": dict(target_spacing_mm=15.0, max_rays_per_scan=3_000_000, rover_max_stations=20),
    "standard": dict(target_spacing_mm=8.0, max_rays_per_scan=10_000_000, rover_max_stations=20),
    "high": {},  # config/site.json values
}


def run(object_stl, hangar_stl, out_dir, seed=0, tilt_deg=0.0, quality="standard", rover_battery_h=None,
        random_pose=False):
    t_wall = time.time()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    hw, site = load_json("hardware.json"), load_json("site.json")
    spec = hw["sensors"]["faro_focus_premium_150"]
    rover_hw = dict(hw["platforms"][site["rover"]["platform"]])
    if rover_battery_h:  # test hook: a smaller battery (charge time scaled with it) forces a recharge
        k = rover_battery_h / rover_hw["battery_life_h"]
        rover_hw["battery_life_h"] = rover_battery_h
        rover_hw["battery_life_idle_h"] = rover_hw["battery_life_idle_h"] * k
        rover_hw["battery_charge_h"] = rover_hw["battery_charge_h"] * k
    sc = dict(site["scan"])
    sc.update(QUALITY[quality])
    spacing = sc["target_spacing_mm"] / 1000.0
    voxel = sc.get("merge_voxel_mm", 2.0) / 1000.0

    # ---------------- truth world ----------------
    scene = TruthScene(hangar_stl, object_stl, site, rng, tilt_deg=tilt_deg, random_pose=random_pose)
    # ---------------- pipeline knowledge ----------------
    hmap = HangarMap(hangar_stl, site)
    surveyed, _ = surveyed_targets(site)

    events, scans = [], []  # scans: (tag, scan_id, est_pose, cleaned world points)
    rate = spec["measurement_rate_pts_per_s"]
    sensor_tags = {}

    def tag_of(sid):
        return sensor_tags.setdefault(sid, len(sensor_tags))

    previews = []  # (scan_id, sensor_id, t0, t1, sample points) for the 3-D playback viewer

    def keep_scan(sensor_id, scan_id, est, pts, obj_pts, t0, t1):
        """Register one scan at its estimated pose and clean it right away (keeps memory low)."""
        w = est.to_world(pts).astype(np.float32)
        tag = tag_of(sensor_id)
        w, _ = merge.clean(w, np.full(len(w), tag, np.uint8), hmap, cKDTree(obj_pts), voxel=voxel)
        scans.append((tag, scan_id, est, w))
        k = min(len(w), 60_000)
        previews.append((scan_id, sensor_id, t0, t1, w[rng.choice(len(w), k, replace=False)] if k else w))
        return w

    # ===== Phase 1: fixed scanners localize from targets and run a coarse detection scan (in parallel)
    fixed = []
    step_det = np.radians(sc["detect_step_deg"])
    coarse_world = []
    t_detect = 0.0
    for fs in site["fixed_scanners"]:
        true_pose = scene.true_fixed_pose(fs)
        dev = TruthScanner(scene, true_pose, spec, rng)
        ids, meas = dev.observe_targets()
        est, rms, n = localize.localize(ids, meas, surveyed)
        if est is None:
            raise RuntimeError(f"{fs['id']}: only {n} targets visible, cannot localize")
        pts, nr = dev.scan(0.0, 2 * np.pi, np.radians(spec["elevation_min_deg"]), np.radians(spec["elevation_max_deg"]), step_det)
        coarse_world.append(est.to_world(pts))
        dt = nr / rate + spec["scan_overhead_s"]
        t_detect = max(t_detect, dt)
        pos_err = 1000 * np.linalg.norm(est.t - true_pose.t)
        fixed.append({"spec": fs, "dev": dev, "est": est})
        events.append({"t": 0.0, "actor": fs["id"], "event": "localize+detect_scan", "targets": n,
                       "target_rms_mm": round(rms, 3), "duration_s": round(dt, 1), "est_pose": est.as_dict()})
        log(f"{fs['id']}: {n} targets, fit rms {rms:.2f} mm (true pose error {pos_err:.2f} mm, audit only), coarse pts {len(pts):,}")

    dock = np.array(site["rover"]["dock"])
    dock_box = (dock - [1.0, 1.0, 0.0], dock + [1.0, 1.0, 1.4])
    obj = detect.detect_object(np.concatenate(coarse_world), hmap, exclude_boxes=[dock_box])
    if len(obj) == 0:
        raise RuntimeError("no object detected")
    lo, hi = obj.min(0), obj.max(0)
    log(f"object detected: {len(obj):,} voxels, bbox {np.round(lo, 2)} .. {np.round(hi, 2)}")
    events.append({"t": round(t_detect, 1), "actor": "pipeline", "event": "object_detected",
                   "bbox": [lo.round(3).tolist(), hi.round(3).tolist()]})

    # ===== Phase 2: fixed scanners run fine window scans of the object (in parallel)
    t_fixed_end = t_detect
    for f in fixed:
        win = plan.scan_window(f["est"], obj, spec, spacing, sc["max_rays_per_scan"])
        if win is None:
            continue
        pts, nr = f["dev"].scan(win["az0"], win["az1"], win["el0"], win["el1"], win["step"])
        dt = nr / rate + spec["scan_overhead_s"]
        t_fixed_end = max(t_fixed_end, t_detect + dt)
        sid = f["spec"]["id"]
        keep_scan(sid, sid, f["est"], pts, obj, t_detect, t_detect + dt)
        events.append({"t": round(t_detect, 1), "actor": sid, "event": "fine_scan", "rays": int(nr),
                       "points": int(len(pts)), "step_deg": round(np.degrees(win["step"]), 4),
                       "window_deg": [round(np.degrees(v), 2) for v in (win["az0"], win["az1"], win["el0"], win["el1"])],
                       "duration_s": round(dt, 1)})
        log(f"{sid}: fine scan {nr:,} rays -> {len(pts):,} pts, step {np.degrees(win['step']):.4f} deg, {dt:.0f} s")

    # ===== Phase 3: rover visits stations under/around the object (starts after detection)
    grid = plan.FloorGrid(site, hmap, robot_top=rover_hw["scanner_mast_height_m"] + 0.15,
                          inflate=sc["rover_clearance_m"])
    sensed = detect.voxel_down(np.concatenate(coarse_world + [s[3] for s in scans]), 0.05)
    sensed = sensed[hmap.not_hangar(sensed, 0.1)]
    grid.add_obstacles(sensed)
    under = plan.UndersideTargets(obj, rover_hw["scanner_mast_height_m"], fixed_xy=[f["est"].t for f in fixed])
    view_r = 9.0
    body = [((-0.5, -0.35, 0.05), (0.5, 0.35, rover_hw["height_m"])),
            ((-0.12, -0.12, rover_hw["height_m"]), (0.12, 0.12, rover_hw["scanner_mast_height_m"] + 0.15))]
    checker = CollisionChecker(scene, body)
    ref_cloud = detect.voxel_down(np.concatenate([s[3] for s in scans]), 0.01) if scans else None

    st = {"xy": dock[:2].copy(), "yaw": float(site["rover"]["dock_yaw_deg"]), "t": t_detect, "min_clear": 1e9}
    traj = [{"t": round(st["t"], 2), "x": float(st["xy"][0]), "y": float(st["xy"][1]), "yaw": st["yaw"]}]
    collisions = []
    speed = rover_hw["cruise_speed_m_s"]
    # rule 3: the Husky and the rover's FARO run on batteries; fixed FARO units run on mains power
    bat_plat = Battery("M1 Husky A300", rover_hw["battery_life_h"], rover_hw["battery_charge_h"],
                       rover_hw.get("battery_life_idle_h"))
    bat_scan = Battery("M1 FARO Focus", spec["battery_life_h"], spec["battery_charge_h"])
    reserve = rover_hw.get("battery_reserve_frac", 0.2)
    charges = []

    def drive(path):
        """Drive a planned path. Truth audits the robot body every 0.25 m for collisions."""
        t0 = st["t"]
        for a, b in zip(path[:-1], path[1:]):
            a, b = np.array(a), np.array(b)
            L = np.linalg.norm(b - a)
            yaw = float(np.degrees(np.arctan2(*(b - a)[::-1]))) if L > 1e-6 else st["yaw"]
            turn = abs((yaw - st["yaw"] + 180) % 360 - 180)
            for s in np.linspace(0, 1, max(2, int(L / 0.25) + 1)):
                p = a + s * (b - a)
                hit, clr, what = checker.check(p[0], p[1], yaw)
                st["min_clear"] = min(st["min_clear"], clr)
                if hit:
                    collisions.append({"t": round(st["t"] + s * L / speed, 2), "robot": "M1",
                                       "with": what, "at": [round(float(p[0]), 3), round(float(p[1]), 3)]})
            st["t"] += L / speed + turn / rover_hw["turn_rate_deg_s"]
            st["yaw"] = yaw
            traj.append({"t": round(st["t"], 2), "x": float(b[0]), "y": float(b[1]), "yaw": yaw})
        st["xy"] = np.array(path[-1], float)
        dt = st["t"] - t0
        bat_plat.drain(st["t"], dt, "active", "drive")
        bat_scan.drain(st["t"], dt, "idle", "standby")
        return plan.path_length(path)

    def go_charge():
        path = grid.astar(st["xy"], dock[:2])
        if path is None:
            raise RuntimeError("rover cannot reach its dock to charge")
        drive(plan.simplify(path, grid))
        dt = max(bat_plat.time_to_full(), bat_scan.time_to_full())
        charges.append({"t_start": round(st["t"], 1), "duration_s": round(dt, 1),
                        "soc_before": {"husky": round(bat_plat.soc, 3), "faro": round(bat_scan.soc, 3)}})
        log(f"M1: back at dock to charge ({dt / 60:.0f} min; Husky {bat_plat.soc:.0%}, FARO {bat_scan.soc:.0%})")
        st["t"] += dt
        bat_plat.charge_full(st["t"])
        bat_scan.charge_full(st["t"])

    stations_done = 0
    rover_dev = None
    scan_est_s = 60.0  # running estimate of one station scan, for the battery check
    def work_time():  # the budget counts driving and scanning, not time spent charging
        return st["t"] - t_detect - sum(c["duration_s"] for c in charges)

    while stations_done < sc["rover_max_stations"] and work_time() < sc["rover_time_budget_s"]:
        rover_xy = st["xy"]
        cands = plan.candidate_stations(obj, grid, sc["rover_station_grid_m"])
        if len(cands) == 0:
            log("rover: no free candidate stations")
            break
        gains = np.array([under.gain(c, view_r) for c in cands])
        if gains.max() < (3 if len(under.cells) > 100 else 1):  # small objects: every cell counts
            log("rover: no station adds underside coverage")
            break
        dist = np.linalg.norm(cands - rover_xy, axis=1)
        score = gains / (30.0 + dist / rover_hw["cruise_speed_m_s"])  # new underside cells per second
        best = None
        for k in np.argsort(-score)[:8]:
            path = grid.astar(rover_xy, cands[k])
            if path:
                best = (k, plan.simplify(path, grid))
                break
        if best is None:
            log(f"rover: no path from {rover_xy.round(1)} to the best stations ({len(cands)} candidates, start cell blocked={not grid.free(rover_xy[None])[0]})")
            break
        k, path = best
        goal = cands[k]
        # battery check: reach the station, scan, and still get back to the dock with the reserve left
        t_go = plan.path_length(path) / speed + 3.0 * len(path)
        t_back = 1.4 * np.linalg.norm(goal - dock[:2]) / speed
        low_plat = bat_plat.soc - bat_plat.need(t_go + t_back) - bat_plat.need(scan_est_s, "idle") < reserve
        low_scan = bat_scan.soc - bat_scan.need(t_go + t_back + scan_est_s) < reserve
        if low_plat or low_scan:
            go_charge()
            continue
        drive_m = drive(path)
        rover_xy, rover_yaw = st["xy"], st["yaw"]
        # true sensor pose: odometry error on position, small floor tilt
        odo = rng.normal(0, rover_hw["odometry_drift_pct"] / 100 * max(drive_m, 1.0) / np.sqrt(2), 2)
        true_xy = rover_xy + odo
        tilt = small_rotation(*rng.normal(0, np.radians(0.3), 2), 0.0)
        true_pose = Pose(tilt @ rot_z(rover_yaw), np.array([*true_xy, rover_hw["scanner_mast_height_m"]]))
        rover_dev = TruthScanner(scene, true_pose, spec, rng) if rover_dev is None else rover_dev
        rover_dev.pose = true_pose
        ids, meas = rover_dev.observe_targets()
        est, rms, n = localize.localize(ids, meas, surveyed)
        how = "targets"
        if est is None:  # fall back to odometry; ICP below fixes it against the fixed-scanner cloud
            est = Pose(rot_z(rover_yaw), np.array([*rover_xy, rover_hw["scanner_mast_height_m"]]))
            how = "odometry"
        win = plan.scan_window(est, obj, spec, spacing, sc["max_rays_per_scan"], max_range=30.0)
        if win is None:
            under.mark(rover_xy, view_r)
            continue
        win["el0"] = max(win["el0"], np.radians(-35))  # low parts sit below the scanner head
        pts, nr = rover_dev.scan(win["az0"], win["az1"], win["el0"], win["el1"], win["step"])
        if how == "odometry" and ref_cloud is not None and len(pts):
            T, fit, _ = merge.refine_icp(detect.voxel_down(est.to_world(pts), 0.02), ref_cloud, max_corr=0.3)
            if fit > 0.2:
                est = Pose(T[:3, :3] @ est.R, T[:3, :3] @ est.t + T[:3, 3])
                how = "odometry+icp"
        dt = nr / rate + spec["scan_overhead_s"]
        sid = f"M1.{stations_done + 1:02d}"
        world_new = detect.voxel_down(est.to_world(pts), 0.05) if len(pts) else np.zeros((0, 3))
        if len(world_new):
            world_new = world_new[hmap.not_hangar(world_new, 0.1)]
            grid.add_obstacles(world_new)  # what the rover just saw (landing gear, engines) blocks the floor
            more = world_new[(world_new[:, 2] > 0.3)]
            obj = np.concatenate([obj, detect.voxel_down(more, 0.1)]) if len(more) else obj
        keep_scan("M1", sid, est, pts, obj, st["t"], st["t"] + dt)
        under.mark(rover_xy, view_r)
        pos_err = 1000 * np.linalg.norm(est.t - true_pose.t)
        events.append({"t": round(st["t"], 1), "actor": "M1", "event": "station_scan", "station": sid,
                       "xy": rover_xy.round(3).tolist(), "yaw": round(rover_yaw, 1), "drive_m": round(drive_m, 2),
                       "localization": how, "targets": n, "rays": int(nr), "points": int(len(pts)),
                       "duration_s": round(dt, 1), "est_pose": est.as_dict(),
                       "window_deg": [round(np.degrees(v), 2) for v in (win["az0"], win["az1"], win["el0"], win["el1"])],
                       "soc": {"husky": round(bat_plat.soc, 3), "faro": round(bat_scan.soc, 3)}})
        st["t"] += dt
        bat_plat.drain(st["t"], dt, "idle", sid)
        bat_scan.drain(st["t"], dt, "active", sid)
        scan_est_s = max(scan_est_s, dt)
        log(f"{sid}: drove {drive_m:.1f} m, pose by {how} ({n} targets, err {pos_err:.1f} mm audit), "
            f"{nr:,} rays -> {len(pts):,} pts; battery Husky {bat_plat.soc:.0%} FARO {bat_scan.soc:.0%}")
        stations_done += 1
    # return to dock
    path = grid.astar(st["xy"], dock[:2])
    if path:
        drive(plan.simplify(path, grid))
    t_rover = st["t"]
    min_clear = st["min_clear"]

    # ===== Phase 4: stitch and write the output
    log("merging scans ...")
    all_pts = np.concatenate([s[3] for s in scans])
    all_tags = np.concatenate([np.full(len(s[3]), s[0], np.uint8) for s in scans])
    pts, tags = merge.voxel_merge(all_pts, all_tags, voxel)
    ply = out / "scan.ply"
    merge.write_ply(ply, pts, tags)
    total_time = max(t_fixed_end, t_rover)
    log(f"wrote {ply} with {len(pts):,} points; simulated scan time {total_time / 60:.1f} min")

    run_log = {"object": str(object_stl), "seed": seed, "sensor_tags": sensor_tags,
               "time_to_full_scan_s": round(total_time, 1), "fixed_done_s": round(t_fixed_end, 1),
               "rover_done_s": round(t_rover, 1), "rover_stations": stations_done,
               "rover_trajectory": traj, "collisions": collisions,
               "rover_min_clearance_m": round(min_clear, 3) if min_clear < 1e9 else None,
               "power": {"fixed_scanners": "mains (FARO AC power supply on catwalk/roof outlets)",
                         "M1_husky_soc": bat_plat.as_list(), "M1_faro_soc": bat_scan.as_list(),
                         "charges": charges},
               "events": events, "output_points": int(len(pts))}
    # playback data for the 3-D viewer: scanner poses, targets and a sample of every scan
    run_log["fixed_scanners"] = [{"id": f["spec"]["id"], "level": f["spec"]["level"], "inverted": f["spec"]["inverted"],
                                  "pose": f["est"].as_dict()} for f in fixed]
    run_log["targets"] = surveyed.round(4).tolist()
    run_log["dock"] = dock.tolist()
    idx, start = [], 0
    with open(out / "preview.bin", "wb") as fp:
        for scan_id, sensor_id, t0, t1, p in previews:
            fp.write(np.ascontiguousarray(p, np.float32).tobytes())
            idx.append({"scan": scan_id, "sensor": sensor_id, "t0": round(t0, 1), "t1": round(t1, 1),
                        "start": start, "count": int(len(p))})
            start += len(p)
    run_log["previews"] = idx
    (out / "run_log.json").write_text(json.dumps(run_log, indent=1))

    # ===== Truth-side evaluation (never used by the pipeline)
    log("scoring against ground truth (audit only) ...")
    score = score_cloud(scene, pts)
    score.update(time_to_full_scan_s=round(total_time, 1), collisions=len(collisions),
                 object_pose_R=scene.object_pose[0].round(6).tolist(), object_pose_t=scene.object_pose[1].round(4).tolist(),
                 wall_clock_s=round(time.time() - t_wall, 1))
    (out / "score.json").write_text(json.dumps(score, indent=1))
    log(f"SCORE: {json.dumps(score)}")
    return score

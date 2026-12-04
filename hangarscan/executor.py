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
from .truth.audit import CollisionChecker, score_cloud, static_object_clearance
from .truth.scanner import TruthScanner, lidar3d_scan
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
    "high": {},  # config/site.json values (local use: needs a large machine)
}


def _r(v, n=3):
    return [round(float(x), n) for x in v]


def run(object_stl, hangar_stl, out_dir, seed=0, tilt_deg=0.0, quality="standard", rover_battery_h=None,
        random_pose=False, without=()):
    t_wall = time.time()
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "previews").mkdir(exist_ok=True)
    rng = np.random.default_rng(seed)
    hw, site = load_json("hardware.json"), load_json("site.json")
    if without:  # test hook: leave out these fixed scanners (e.g. to measure what the roof units add)
        site["fixed_scanners"] = [f for f in site["fixed_scanners"] if f["id"] not in without]
    spec = hw["sensors"]["faro_focus_premium_150"]
    rover_hw = dict(hw["platforms"][site["rover"]["platform"]])
    if rover_battery_h:  # test hook: a smaller battery (charge time scaled with it) forces a recharge
        k = rover_battery_h / rover_hw["battery_life_h"]
        rover_hw["battery_life_h"] = rover_battery_h
        rover_hw["battery_life_idle_h"] = rover_hw["battery_life_idle_h"] * k
        rover_hw["battery_wh"] = rover_hw["battery_wh"] * k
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
    dock = np.array(site["rover"]["dock"], float)

    events, scans, previews, collisions = [], [], [], []
    rate = spec["measurement_rate_pts_per_s"]
    sensor_tags = {}
    fixed = []
    traj = []
    plans = []  # every path the planner made, logged before the rover drives it (FAQ: show planned paths)
    charges = []
    batteries = {}

    def tag_of(sid):
        return sensor_tags.setdefault(sid, len(sensor_tags))

    def publish(complete=False, extra=None):
        """Write the playback log so far. The live viewer polls it while the run is going."""
        t_known = max([e["t"] + e.get("duration_s", 0) for e in events] + [p["t"] for p in traj] + [0.0])
        lg = {"complete": complete, "object": Path(str(object_stl)).name, "seed": seed, "quality": quality,
              "sim_time_known_s": round(t_known, 1), "sensor_tags": sensor_tags,
              "fixed_scanners": [{"id": f["spec"]["id"], "level": f["spec"]["level"],
                                  "inverted": f["spec"]["inverted"], "pose": f["est"].as_dict()} for f in fixed],
              "targets": surveyed.round(4).tolist(), "dock": dock.tolist(),
              "events": events, "rover_trajectory": traj, "planned_paths": plans, "collisions": collisions,
              "power": {"fixed_scanners": "mains (FARO AC power supply on catwalk/roof outlets)",
                        **{k: b.as_list() for k, b in batteries.items()}, "charges": charges},
              "previews": [{"scan": p[0], "sensor": p[1], "t0": round(p[2], 1), "t1": round(p[3], 1),
                            "file": f"previews/{i:03d}.bin", "count": int(len(p[4]))} for i, p in enumerate(previews)]}
        lg.update(extra or {})
        tmp = out / "run_log.json.tmp"
        tmp.write_text(json.dumps(lg, indent=1))
        # On Windows the swap fails while a reader (the live viewer, OneDrive sync) has the file open.
        # Retry briefly; a partial log can be skipped (the next one replaces it), the final one cannot.
        for _ in range(600 if complete else 20):
            try:
                tmp.replace(out / "run_log.json")
                break
            except PermissionError:
                time.sleep(0.1)
        else:
            if complete:
                (out / "run_log.json").write_text(tmp.read_text())
        return lg

    def keep_scan(sensor_id, scan_id, est, pts, obj_pts, t0, t1):
        """Register one scan at its estimated pose and clean it right away (keeps memory low)."""
        w = est.to_world(pts).astype(np.float32)
        tag = tag_of(sensor_id)
        w, _ = merge.clean(w, np.full(len(w), tag, np.uint8), hmap, cKDTree(obj_pts), voxel=voxel)
        scans.append((tag, scan_id, est, w))
        k = min(len(w), 60_000)
        sample = w[rng.choice(len(w), k, replace=False)] if k else w
        (out / "previews" / f"{len(previews):03d}.bin").write_bytes(np.ascontiguousarray(sample, np.float32).tobytes())
        previews.append((scan_id, sensor_id, t0, t1, sample))
        return w

    floor_pts = []  # low items on the open floor (hoses, cables) seen by the FARO scanners

    def floor_from(world, origin):
        """FARO points on low items lying on the open floor (up to 15 cm). The height noise of a
        floor return grows with range (angular noise) and with the beam's steepness (ranging
        noise), so each return must sit 8 mm plus 4 sigma above the floor; walls, stairs and the
        dock are excluded, and lone returns are dropped."""
        w = world[(world[:, 2] > 0.008) & (world[:, 2] < 0.15)]
        if len(w):
            v = w - np.asarray(origin)
            r = np.linalg.norm(v, axis=1)
            sin_e = np.abs(v[:, 2]) / np.maximum(r, 1e-6)
            sig = (r * spec["angular_accuracy_arcsec"] * np.pi / 648000.0 * np.sqrt(1 - sin_e ** 2)
                   + spec["ranging_noise_mm_at_10m"] / 1000.0 * sin_e + 0.0005)
            w = w[w[:, 2] > 0.008 + 4.0 * sig]
        if len(w):
            w = detect.voxel_down(w, 0.02)
            w = w[hmap.floor_items(w)]
            w = w[~np.all((w >= dock_box[0]) & (w <= dock_box[1]), axis=1)]
            w = w[hmap.supported(w)]
        return w

    # ===== Phase 1: fixed scanners localize from targets and run a coarse detection scan (in parallel)
    step_det = np.radians(sc["detect_step_deg"])
    coarse_world = []
    t_detect = 0.0
    installed = []  # true poses of every installed scanner, for the truth-side collision audit
    for fs in site["fixed_scanners"]:
        true_pose = scene.true_fixed_pose(fs)
        installed.append((fs, true_pose))
        dev = TruthScanner(scene, true_pose, spec, rng)
        ids, meas = dev.observe_targets()
        est, rms, n = localize.localize(ids, meas, surveyed)
        if est is None:  # its view of the wall targets is blocked: run without this scanner
            log(f"{fs['id']}: only {n} targets visible, cannot localize; scanner left out of this run")
            events.append({"t": 0.0, "actor": fs["id"], "event": "localize_failed", "targets": n})
            continue
        pts, nr = dev.scan(0.0, 2 * np.pi, np.radians(spec["elevation_min_deg"]), np.radians(spec["elevation_max_deg"]), step_det)
        coarse_world.append(est.to_world(pts))
        dt = nr / rate + spec["scan_overhead_s"]
        t_detect = max(t_detect, dt)
        pos_err = 1000 * np.linalg.norm(est.t - true_pose.t)
        fixed.append({"spec": fs, "dev": dev, "est": est, "true": true_pose})
        events.append({"t": 0.0, "actor": fs["id"], "event": "localize+detect_scan", "targets": n,
                       "target_rms_mm": round(rms, 3), "duration_s": round(dt, 1), "est_pose": est.as_dict()})
        log(f"{fs['id']}: {n} targets, fit rms {rms:.2f} mm (audit: true pose error {pos_err:.2f} mm), coarse pts {len(pts):,}")
    if len(fixed) < 3:
        raise RuntimeError(f"only {len(fixed)} fixed scanners could localize")

    # Truth audit (rules 11, 17): installed scanners and their mounts must not touch the object.
    for fs, tp in installed:
        c = tp.t
        if fs["inverted"]:  # roof hanger rod up to the roof
            mount = np.c_[np.full(20, c[0]), np.full(20, c[1]), np.linspace(c[2], site["hangar"]["ridge_z"], 20)]
        else:  # catwalk bracket below the scanner
            mount = np.c_[np.full(10, c[0]), np.full(10, c[1]), np.linspace(c[2] - 1.35, c[2], 10)]
        head = c + np.random.default_rng(0).uniform(-0.17, 0.17, (60, 3))
        d = static_object_clearance(scene, np.vstack([head, mount]))
        if d.min() < 0.02:
            part = "scanner head" if d[:60].min() < 0.02 else "mount"
            collisions.append({"t": 0.0, "robot": fs["id"], "part": part, "with": "object",
                               "at": _r(c), "note": "the object was placed into installed equipment"})
            log(f"COLLISION (audit): object touches {fs['id']} {part}")

    dock_box = (dock - [0.6, 0.45, 0.0], dock + [0.6, 0.45, 1.1])  # the parked rover's own footprint
    obj = detect.detect_object(np.concatenate(coarse_world), hmap, exclude_boxes=[dock_box])
    if len(obj) == 0:
        raise RuntimeError("no object detected")
    lo, hi = obj.min(0), obj.max(0)
    log(f"object detected: {len(obj):,} voxels, bbox {np.round(lo, 2)} .. {np.round(hi, 2)}")
    events.append({"t": round(t_detect, 1), "actor": "pipeline", "event": "object_detected",
                   "bbox": [_r(lo), _r(hi)]})
    publish()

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
        floor_pts.append(floor_from(f["est"].to_world(pts), f["est"].t))
        keep_scan(sid, sid, f["est"], pts, obj, t_detect, t_detect + dt)
        events.append({"t": round(t_detect, 1), "actor": sid, "event": "fine_scan", "rays": int(nr),
                       "points": int(len(pts)), "step_deg": round(np.degrees(win["step"]), 4),
                       "window_deg": [round(np.degrees(v), 2) for v in (win["az0"], win["az1"], win["el0"], win["el1"])],
                       "duration_s": round(dt, 1)})
        log(f"{sid}: fine scan {nr:,} rays -> {len(pts):,} pts, step {np.degrees(win['step']):.4f} deg, {dt:.0f} s")
        publish()

    # ===== Phase 3: rover visits stations under/around the object (starts after detection)
    grid = plan.FloorGrid(site, hmap, robot_top=rover_hw["scanner_mast_height_m"] + 0.15,
                          inflate=sc["rover_clearance_m"])
    sensed = detect.voxel_down(np.concatenate(coarse_world + [s[3] for s in scans]), 0.05)
    sensed = sensed[hmap.not_hangar(sensed, 0.1)]
    sensed = sensed[~np.all((sensed >= dock_box[0]) & (sensed <= dock_box[1]), axis=1)]
    grid.add_obstacles(sensed)
    floor_pts += [floor_from(cw, f["est"].t) for cw, f in zip(coarse_world, fixed)]
    floor0 = np.concatenate(floor_pts)
    grid.add_obstacles(floor0, min_z=0.0)
    if len(floor0):
        log(f"floor items: {len(floor0):,} points of low items on the floor (hoses, cables) marked as no-drive")
    under = plan.UndersideTargets(obj, rover_hw["scanner_mast_height_m"], fixed_xy=[f["est"].t for f in fixed])
    view_r = 9.0
    body = [("chassis", (-0.5, -0.35, 0.05), (0.5, 0.35, rover_hw["height_m"])),
            ("scanner mast", (-0.12, -0.12, rover_hw["height_m"]), (0.12, 0.12, rover_hw["scanner_mast_height_m"] + 0.15)),
            ("lidar", (0.25, -0.05, rover_hw["height_m"]), (0.35, 0.05, 0.56)),
            ("safety scanner", (0.48, -0.054, 0.14), (0.59, 0.054, 0.23))]
    body.append(("wheels", (-rover_hw["wheelbase_m"] / 2 - rover_hw["wheel_diameter_m"] / 2, -rover_hw["width_m"] / 2, 0.03),
                 (rover_hw["wheelbase_m"] / 2 + rover_hw["wheel_diameter_m"] / 2, rover_hw["width_m"] / 2, rover_hw["wheel_diameter_m"])))
    checker = CollisionChecker(scene, body, wheels=(rover_hw["wheelbase_m"], rover_hw["track_m"], 0.1))
    ref_cloud = detect.voxel_down(np.concatenate([s[3] for s in scans]), 0.01) if scans else None

    # st["xy"], st["yaw"]: where the PIPELINE believes the rover is. The truth adds odometry error.
    st = {"xy": dock[:2].copy(), "yaw": float(site["rover"]["dock_yaw_deg"]), "t": t_detect, "min_clear": 1e9}
    traj.append({"t": round(st["t"], 2), "x": float(st["xy"][0]), "y": float(st["xy"][1]), "yaw": st["yaw"]})
    speed = rover_hw["cruise_speed_m_s"]
    accel = rover_hw["max_accel_m_s2"]
    turn_w, turn_a = np.radians(rover_hw["turn_rate_deg_s"]), rover_hw["max_angular_accel_rad_s2"]

    def move_s(dist, v, a):
        """Time for a move that starts and ends at rest: speed up at a, cruise at v, slow down at a."""
        return dist / v + v / a if dist >= v * v / a else 2.0 * np.sqrt(dist / a)
    lidar = hw["sensors"]["ouster_os0_32"]
    loc_sigma = lidar["localization_sigma_m"]  # 3-D lidar scan matching against the hangar map
    # rule 3: the Husky and the rover's FARO run on batteries; fixed FARO units run on mains power
    # the datasheet run times are for the Husky alone; the Ouster, SICK, Wi-Fi client and warning
    # light also run from its battery
    wh, acc_w = rover_hw["battery_wh"], sum(rover_hw["accessory_power_w"].values())
    life = lambda h: wh / (wh / h + acc_w)
    bat_plat = Battery("M1 Husky A200", life(rover_hw["battery_life_h"]), rover_hw["battery_charge_h"],
                       life(rover_hw["battery_life_idle_h"]))
    log(f"M1 battery: {wh:.0f} Wh with {acc_w:.1f} W of sensors and radio: {life(rover_hw['battery_life_h']):.2f} h "
        f"driving, {life(rover_hw['battery_life_idle_h']):.2f} h standing")
    bat_scan = Battery("M1 FARO Focus", spec["battery_life_h"], spec["battery_charge_h"])
    batteries.update(M1_husky_soc=bat_plat, M1_faro_soc=bat_scan)
    reserve = rover_hw.get("battery_reserve_frac", 0.2)

    def lidar_check(a, yaw, rest, start=None):
        """3-D lidar frame from where the rover is (truth casts from the true pose, the pipeline
        places the returns at its estimated pose). Anything at rover-body height, including
        overhangs such as an engine nacelle or a wing edge, goes into the floor map; returns
        False if the rest of the planned path is now blocked."""
        true_xy = a + err
        pts_s = lidar3d_scan(scene, true_xy[0], true_xy[1], yaw, lidar, rng)
        if len(pts_s):
            w = pts_s @ rot_z(yaw).T + np.array([a[0], a[1], 0.0])
            # low returns: the height noise of a floor return is the ranging noise times the sine
            # of the beam's elevation, so a return counts as a floor item only well above it
            v = pts_s - np.asarray(lidar["mount_xyz_m"])
            sz = lidar["ranging_noise_mm"] / 1000.0 * np.abs(v[:, 2]) / np.maximum(np.linalg.norm(v, axis=1), 1e-6)
            low = w[(w[:, 2] > 0.012 + 4.0 * sz) & (w[:, 2] < 0.15)]
            if len(low):
                low = low[hmap.floor_items(low)]
                low = low[~np.all((low >= dock_box[0]) & (low <= dock_box[1]), axis=1)]
                grid.add_obstacles(low[hmap.supported(low, r=0.08)], min_z=0.0)
            w = w[hmap.not_hangar(w, 0.15)]
            w = w[~np.all((w >= dock_box[0]) & (w <= dock_box[1]), axis=1)]
            if len(w):
                grid.add_obstacles(w)
        seg = np.vstack([np.linspace(p, q, max(2, int(np.linalg.norm(np.subtract(q, p)) / 0.05) + 1))
                         for p, q in zip(rest[:-1], rest[1:])])
        return grid.path_ok(seg, a if start is None else start)  # same rules as the planner

    def drive(path):
        """Drive a planned path. The real rover is off its estimated position by the lidar
        localization error; the truth audits the TRUE body positions every 0.25 m. The lidar
        looks ahead before every leg; if the way is blocked the rover stops (and replans).
        Returns (length driven, position error at the end, reached the goal)."""
        nonlocal err
        t0 = st["t"]
        start0 = st["xy"].copy()  # where the plan started: its escape zone is measured from here
        plans.append({"t": round(st["t"], 2), "path": [[round(float(q[0]), 3), round(float(q[1]), 3)] for q in path]})
        done = 0.0
        reached = True
        for i, (a, b) in enumerate(zip(path[:-1], path[1:])):
            a, b = np.array(a), np.array(b)
            L = np.linalg.norm(b - a)
            yaw = float(np.degrees(np.arctan2(*(b - a)[::-1]))) if L > 1e-6 else st["yaw"]
            if not lidar_check(a, yaw, [tuple(a)] + [tuple(q) for q in path[i + 1:]], start0 if i == 0 else None):
                log(f"M1: lidar sees the way blocked at ({a[0]:.1f}, {a[1]:.1f}); stopping to replan")
                events.append({"t": round(st["t"], 1), "actor": "M1", "event": "path_blocked", "xy": _r(a)})
                st["xy"] = a
                reached = False
                break
            dyaw = (yaw - st["yaw"] + 180) % 360 - 180
            turn = abs(dyaw)
            turn_s = move_s(np.radians(turn), turn_w, turn_a) if turn > 1e-6 else 0.0
            drive_s = move_s(L, speed, accel) if L > 1e-6 else 0.0
            # the corners of the body sweep an arc while the rover turns on the spot
            for f in np.linspace(0, 1, max(2, int(turn / 10) + 1))[1:-1]:
                p = a + err
                hit, clr, what, part = checker.check(p[0], p[1], st["yaw"] + f * dyaw)
                st["min_clear"] = min(st["min_clear"], clr)
                if hit:
                    collisions.append({"t": round(st["t"] + f * turn_s, 2),
                                       "robot": "M1", "part": part, "with": what, "at": _r(p)})
            err_end = rng.normal(0, loc_sigma, 2)
            for s in np.linspace(0, 1, max(2, int(L / 0.25) + 1)):
                p = a + s * (b - a) + err + s * (err_end - err)
                hit, clr, what, part = checker.check(p[0], p[1], yaw)
                st["min_clear"] = min(st["min_clear"], clr)
                if hit:
                    collisions.append({"t": round(st["t"] + turn_s + s * drive_s, 2),
                                       "robot": "M1", "part": part, "with": what, "at": _r(p)})
            pa, pb = a + err, b + err_end  # true tyre tracks along this leg
            hit, clr, q = checker.check_tyres(pa, pb, yaw)
            st["min_clear"] = min(st["min_clear"], clr)
            if hit:
                collisions.append({"t": round(st["t"] + turn_s, 2),
                                   "robot": "M1", "part": "wheel", "with": "object", "at": _r(q)})
            err = err_end
            done += L
            st["t"] += drive_s + turn_s
            st["yaw"] = yaw
            traj.append({"t": round(st["t"], 2), "x": float(b[0]), "y": float(b[1]), "yaw": yaw})
            st["xy"] = b
        dt = st["t"] - t0
        if dt > 0:
            bat_plat.drain(st["t"], dt, "active", "drive")
            bat_scan.drain(st["t"], dt, "idle", "standby")
        return done, err.copy(), reached

    def go_dock():
        for _ in range(10):  # replan around anything the lidar finds on the way
            path = grid.astar(st["xy"], dock[:2])
            if path is None:
                return False
            if drive(plan.simplify(path, grid, st["xy"]))[2]:
                return True
        return False

    def go_charge():
        if not go_dock():
            log("M1: no path back to the dock; rover mission ends here")
            return False
        dt = max(bat_plat.time_to_full(), bat_scan.time_to_full())
        charges.append({"t_start": round(st["t"], 1), "duration_s": round(dt, 1),
                        "soc_before": {"husky": round(bat_plat.soc, 3), "faro": round(bat_scan.soc, 3)}})
        log(f"M1: back at dock to charge ({dt / 60:.0f} min; Husky {bat_plat.soc:.0%}, FARO {bat_scan.soc:.0%})")
        st["t"] += dt
        bat_plat.charge_full(st["t"])
        bat_scan.charge_full(st["t"])
        publish()
        return True

    err = np.zeros(2)  # true minus estimated rover position (truth only)
    stations_done = 0
    replans = 0
    dropped = []
    rover_dev = None
    scan_est_s = 60.0  # running estimate of one station scan, for the battery check

    def work_time():  # the budget counts driving and scanning, not time spent charging
        return st["t"] - t_detect - sum(c["duration_s"] for c in charges)

    while stations_done < sc["rover_max_stations"] and work_time() < sc["rover_time_budget_s"]:
        rover_xy = st["xy"]
        cands = plan.candidate_stations(obj, grid, sc["rover_station_grid_m"])
        if len(cands) and dropped:  # goals the rover could not start toward are not tried again
            cands = cands[cKDTree(np.array(dropped)).query(cands)[0] > 0.5]
        if len(cands) == 0:
            log("rover: no free candidate stations")
            break
        gains = np.array([under.gain(c, view_r) for c in cands])
        if gains.max() < (3 if len(under.cells) > 100 else 1):  # small objects: every cell counts
            log("rover: no station adds underside coverage")
            break
        dist = np.linalg.norm(cands - rover_xy, axis=1)
        score = gains / (30.0 + dist / speed)  # new underside cells per second
        best = None
        for k in np.argsort(-score)[:8]:
            path = grid.astar(rover_xy, cands[k])
            if path:
                best = (k, plan.simplify(path, grid, rover_xy))
                break
        if best is None:
            log(f"rover: no path from {rover_xy.round(1)} to the best stations ({len(cands)} candidates)")
            break
        k, path = best
        goal = cands[k]
        # battery check: reach the station, scan, and still get back to the dock with the reserve left
        t_go = plan.path_length(path) / speed + 3.0 * len(path)
        t_back = 1.4 * np.linalg.norm(goal - dock[:2]) / speed
        low_plat = bat_plat.soc - bat_plat.need(t_go + t_back) - bat_plat.need(scan_est_s, "idle") < reserve
        low_scan = bat_scan.soc - bat_scan.need(t_go + t_back + scan_est_s) < reserve
        if low_plat or low_scan:
            if not go_charge():
                break
            continue
        drive_m, odo, reached = drive(path)
        if not reached:
            if drive_m < 0.1:  # blocked before moving: drop this goal so the next plan picks another
                dropped.append(goal)
            replans += 1
            if replans > 30:
                log("rover: too many blocked paths; ending the rover mission")
                break
            continue
        rover_xy, rover_yaw = st["xy"], st["yaw"]
        # true sensor pose: the estimated position plus the localization error, with a small floor tilt
        tilt = small_rotation(*rng.normal(0, np.radians(0.3), 2), 0.0)
        true_pose = Pose(tilt @ rot_z(rover_yaw), np.array([*(rover_xy + odo), rover_hw["scanner_mast_height_m"]]))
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
        if how == "targets":  # survey-grade fix: the estimate is now within ~1 mm of the truth
            err = true_pose.t[:2] - est.t[:2]
            st["xy"] = est.t[:2].copy()
        dt = nr / rate + spec["scan_overhead_s"]
        sid = f"M1.{stations_done + 1:02d}"
        world_new = detect.voxel_down(est.to_world(pts), 0.05) if len(pts) else np.zeros((0, 3))
        if len(pts):
            grid.add_obstacles(floor_from(est.to_world(pts), est.t), min_z=0.0)
        if len(world_new):
            world_new = world_new[hmap.not_hangar(world_new, 0.1)]
            grid.add_obstacles(world_new)  # what the rover just saw (landing gear, engines) blocks the floor
            more = world_new[(world_new[:, 2] > 0.3)]
            obj = np.concatenate([obj, detect.voxel_down(more, 0.1)]) if len(more) else obj
        keep_scan("M1", sid, est, pts, obj, st["t"], st["t"] + dt)
        under.mark(st["xy"], view_r)
        pos_err = 1000 * np.linalg.norm(est.t - true_pose.t)
        events.append({"t": round(st["t"], 1), "actor": "M1", "event": "station_scan", "station": sid,
                       "xy": _r(st["xy"]), "yaw": round(rover_yaw, 1), "drive_m": round(drive_m, 2),
                       "localization": how, "targets": n, "rays": int(nr), "points": int(len(pts)),
                       "duration_s": round(dt, 1), "est_pose": est.as_dict(),
                       "window_deg": [round(np.degrees(v), 2) for v in (win["az0"], win["az1"], win["el0"], win["el1"])],
                       "soc": {"husky": round(bat_plat.soc, 3), "faro": round(bat_scan.soc, 3)}})
        st["t"] += dt
        bat_plat.drain(st["t"], dt, "idle", sid)
        bat_scan.drain(st["t"], dt, "active", sid)
        scan_est_s = max(scan_est_s, dt)
        log(f"{sid}: drove {drive_m:.1f} m, pose by {how} ({n} targets; audit: error {pos_err:.1f} mm, "
            f"lidar localization error was {1000 * np.linalg.norm(odo):.0f} mm), {nr:,} rays -> {len(pts):,} pts; "
            f"battery Husky {bat_plat.soc:.0%} FARO {bat_scan.soc:.0%}")
        stations_done += 1
        publish()
    # return to dock
    go_dock()
    t_rover = st["t"]
    min_clear = st["min_clear"]

    # ===== Phase 4: stitch and write the output
    log("merging scans ...")
    all_pts = np.concatenate([s[3] for s in scans])
    all_tags = np.concatenate([np.full(len(s[3]), s[0], np.uint8) for s in scans])
    scans.clear()  # the per-scan copies are no longer needed: free them before the merge
    pts, tags = merge.voxel_merge(all_pts, all_tags, voxel)
    del all_pts, all_tags
    ply = out / "scan.ply"
    merge.write_ply(ply, pts, tags)
    total_time = max(t_fixed_end, t_rover)
    log(f"wrote {ply.name} with {len(pts):,} points; simulated time to full scan {total_time / 60:.1f} min; "
        f"collisions {len(collisions)}")
    publish(complete=True, extra={
        "time_to_full_scan_s": round(total_time, 1), "fixed_done_s": round(t_fixed_end, 1),
        "rover_done_s": round(t_rover, 1), "rover_stations": stations_done, "output_points": int(len(pts)),
        "rover_min_clearance_m": round(min_clear, 3) if min_clear < 1e9 else None})

    # ===== Truth-side evaluation (never used by the pipeline)
    log("scoring against ground truth (audit only) ...")
    score = score_cloud(scene, pts)
    score.update(time_to_full_scan_s=round(total_time, 1), collisions=len(collisions),
                 object_pose_R=scene.object_pose[0].round(6).tolist(), object_pose_t=scene.object_pose[1].round(4).tolist(),
                 wall_clock_s=round(time.time() - t_wall, 1))
    (out / "score.json").write_text(json.dumps(score, indent=1))
    log(f"SCORE: {json.dumps(score)}")
    return score

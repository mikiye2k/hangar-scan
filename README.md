---
title: Hangar Scan Simulation
emoji: 🛰
colorFrom: yellow
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
---

# Hangar Scan Challenge: survey-grade autonomous scanning

An autonomous system that finds an unknown object anywhere in the GMR hangar and
captures its full surface as one stitched point cloud, using real survey
instruments.

## System

| Part | Product | Qty | Role |
|---|---|---|---|
| Fixed scanners, roof hangers (27.5 m) | FARO Focus Premium 150 | 3 | top surfaces |
| Fixed scanners, 12 m catwalks | FARO Focus Premium 150 | 6 | upper sides, detection |
| Fixed scanners, 6 m catwalks | FARO Focus Premium 150 | 4 | lower sides, nose and tail |
| Mobile scanner | FARO Focus Premium 150 on a Clearpath Husky A200 | 1 + 1 | undersides, belly, wing lower surfaces |
| Rover navigation lidar | Ouster OS0-32 3-D lidar on the Husky (360 x 90 deg) | 1 | localization (~3 cm) and obstacle detection over the full rover height while driving |
| Survey targets | printed coded checkerboards on the walls | 160 | mm-level pose of every scan |

That's 15 sensors: 14 FARO scanners plus the Ouster on the rover, so we're under the limit of 20. The wall targets are just printed boards, and the FAQ confirms they don't count as sensors.

## How it works

1. **Localize.** Each scanner measures the coded wall targets and fits its pose to
   the surveyed target map (weighted Kabsch). Typical pose error: 0.1 to 1 mm.
2. **Detect.** Each fixed scanner makes a fast, coarse full-dome scan. Everything
   the hangar map does not explain is the object.
3. **Fine scan.** Each fixed scanner scans only the angular window around the
   object, with the step chosen for a target point spacing on the object.
4. **Rover.** The rover picks stations that see the most unseen underside area
   per second, drives there on A* paths through sensed-free floor (its 3-D lidar
   localizes it against the hangar map and stops it to replan if the way is
   blocked), localizes from targets at each station (ICP fallback), and scans.
   What it sees updates its map.
5. **Power (rule 3).** The Husky and the rover's FARO run on batteries, modeled
   from datasheet life and charge times. Before each station the rover checks it
   can drive there, scan and get back to its dock with a 20 % reserve; if not, it
   docks, charges, and resumes. Fixed scanners run on mains power. The state of
   charge over time is in `run_log.json` under `power`.
6. **Stitch.** Every scan goes to the world frame at its estimated pose, the
   hangar structure and floor are removed, and overlapping points are merged on
   a 2 mm voxel grid. Output: binary PLY, x y z float + uchar sensor tag.

## Truth / pipeline boundary (rules 7, 8, 12)

* `hangarscan/truth/`: the ONLY code that opens STL files for the object.
  Simulated instruments, collision audit, scoring.
* `hangarscan/pipeline/`: never reads the object STL or simulator truth. Uses
  the hangar STL (the published map), config files and sensor-frame measurements.
* `hangarscan/executor.py`: the only module that imports both. It passes only
  what real instruments report across the boundary.

## Run locally

```
pip install -r requirements.txt
python run.py --object data/b787_10.stl --out out/run1 --seed 1 --quality standard
```

Outputs in `out/run1/`: `scan.ply` (the submission point cloud), `run_log.json`
(timeline, poses, trajectories, collisions) and `score.json` (truth-side audit,
for development only).

Quality levels: `quick` (15 mm spacing), `standard` (8 mm), `high` (5 mm).

## Results (Boeing 787-10 as placed in GMR's STL, seed 1, standard)

| Metric | This system | GMR sample |
|---|---|---|
| Coverage within 3 mm | 56.7 % | 0.13 % |
| Coverage within 10 mm | 98.2 % | n/a |
| Coverage within 100 mm | 99.4 % | 10.9 % |
| RMS point error | 1.4 mm | ~20 mm |
| Simulated time to full scan | 24.0 min | 312 min |
| Collisions | 0 | 0 |

## Config

* `config/hardware.json`: sensor and platform specs with datasheet links (sensor configuration file).
* `config/site.json`: published hangar facts, mount layout, targets, scan settings.

## Web link (judges)

`app.py` serves the simulation link: upload an object STL, choose live or
background mode, then download the stitched PLY and the run report, and watch
the run in the 3-D playback (fast-forward up to 300x). Runs are kept 6 days.

Run it locally:

```
pip install -r requirements.txt -r requirements-web.txt
uvicorn app:app --port 7860
```

Then open http://localhost:7860. The `Dockerfile` deploys the same app as a
Hugging Face Space (Docker SDK, port 7860).

## 3-D playback (rule 16)

`viewer/index.html` replays any run: Clearpath's official Husky A200 meshes
(BSD-3, from github.com/husky/husky), the FARO Focus Premium modeled to its
published dimensions with its two moving joints (head azimuth, mirror spin),
mounts, survey targets, scanner fields of view while scanning, rover path,
battery state, collisions and the run log.
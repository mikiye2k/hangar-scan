# Hangar Scan Challenge

**An object is placed somewhere in an aircraft hangar. 13 fixed FARO laser scanners and a
Husky rover find it without help, scan all of it and merge the scans into one point cloud.**

[Live demo](https://mikiye2k--hangar-scan-web.us-east.modal.run) •
[Demo video](docs/demo.mp4) •
[BOM and write-up](docs/BOM_and_writeup.pdf) •
[Quick start](#run-locally) •
[Results](#test-results) •
[3D viewer](#3d-viewer)

![3D replay of a Boeing 787-10 scan](docs/images/787_playback.jpg)

*Replay of a Boeing 787-10 scan. The point cloud is coloured by scanner, the red lines
are the rover's paths, and the labels mark the fixed scanners on the catwalks and the roof.*

Everything runs in simulation, but all the hardware is real products, modelled with
their datasheet specifications. A standard 787 run finds the object, scans it and
covers 98.4% of its surface within 10 mm in 24.4 minutes of simulated time, with no
collisions.

Live link: https://mikiye2k--hangar-scan-web.us-east.modal.run

## Run locally

Install the requirements and start a run:

```
pip install -r requirements.txt
python run.py --object data/b787_10.stl --out out/run1 --seed 0 --quality standard
```

A run writes 3 files to `out/run1/`:

* `scan.ply` is the final point cloud.
* `run_log.json` has the timeline, poses, planned and driven rover paths and any collisions.
* `score.json` shows how close the scan came to the real object. It is only for
  checking the result; the pipeline never reads it.

There are 3 quality levels: `quick` (15 mm point spacing), `standard` (8 mm) and
`high` (5 mm, needs a large amount of memory).

## Test results

### Boeing 787-10

At the position given in the STL (seed 0, standard quality):

| | Result |
|---|---|
| Surface within 3 mm | 56.9% |
| Surface within 10 mm | 98.4% |
| Surface within 100 mm | 99.5% |
| Average point error (RMS) | 1.5 mm |
| Time to full scan | 24.4 min |
| Collisions | 0 |

### Other shapes

8 other shapes, each at a random position and heading (quick quality):

| Shape | Within 3 mm | Within 10 mm | Within 100 mm | RMS | Time |
|---|---|---|---|---|---|
| Wing panel on stands | 64.0% | 98.8% | 99.8% | 2.10 mm | 7.4 min |
| Radome sphere | 68.9% | 95.7% | 96.8% | 2.54 mm | 5.7 min |
| Small part, 0.8 m, tilted | 70.8% | 79.1% | 94.0% | 2.20 mm | 4.1 min |
| Inlet ring, tilted | 48.3% | 91.5% | 94.6% | 3.10 mm | 6.0 min |
| Fuselage section on cradles | 53.7% | 89.7% | 92.1% | 1.38 mm | 12.4 min |
| Tail fin | 47.4% | 86.0% | 88.2% | 1.89 mm | 5.9 min |
| Rotor blade | 36.3% | 59.4% | 72.4% | 2.56 mm | 8.7 min |
| Ground vehicle | 53.8% | 63.0% | 70.9% | 2.39 mm | 5.5 min |

The rotor blade and the ground vehicle are low and flat. A face that rests on the
floor, or that faces down less than about 0.5 m above it, is not visible from any
scanner position, which limits their coverage.

### Edge cases

6 edge cases test the rover's planning around obstacles. The rover had no collisions
in any of them.

* An object next to the rover dock.
* An object in a corner, next to the stairs.
* An object that overlaps a catwalk scanner. That scanner is left out and the run
  completes.
* A panel with a box hanging under it at rover height.
* A stepladder under the 787's wing.
* A 25 mm hose lying on the floor from a ground cart to the 787's main gear.

Before the floor check was added, the rover drove over the hose 3 times. Now low
items on the floor are marked as no-drive, and the collision check follows the track
of each tyre. The test scripts are in `tools/`.

### Roof scanners

A test without the 3 roof scanners shows what they add. On the 787, coverage within
10 mm fell from 98.4% to 91.0%, and on the tops of the fuselage and wings from 98.2%
to 73.8%. To repeat it, add `--without R1,R2,R3` to the run command.

## The hardware

| Part | Product | Qty | What it does |
|---|---|---|---|
| Roof scanners at 27.5 m | FARO Focus Premium 150 | 3 | top of the object |
| Scanners on the 12 m catwalks | FARO Focus Premium 150 | 6 | upper sides, and detecting the object |
| Scanners on the 6 m catwalks | FARO Focus Premium 150 | 4 | lower sides, nose and tail |
| Rover | Clearpath Husky A200 carrying a FARO Focus Premium 150 | 1 + 1 | the belly and the undersides of the wings |
| Rover lidar | Ouster OS0-32 | 1 | gives the rover its position and detects obstacles |
| Rover safety scanner | SICK nanoScan3 | 1 | stops the rover if a person comes too close |
| Wall targets | printed checkerboard targets | 160 | give every scan its exact position |

That is 16 sensors: 14 FARO scanners, plus the Ouster and the SICK safety scanner on
the rover. The wall targets are printed boards, not sensors.

The scanners are FARO units because the goal is points within 3 mm of the real
surface, and a survey-grade scanner is accurate to about 1 mm. The whole system
costs about $510,000. The full cost breakdown and the justification for each part
are in [`docs/BOM_and_writeup.pdf`](docs/BOM_and_writeup.pdf).

## How it works

1. **Localize.** Each scanner finds the targets on the walls and matches them to
   the surveyed target map. That gives its position to within about 1 mm.
2. **Detect.** The fixed scanners do a quick low-detail scan of the whole hangar.
   Every point that does not match the empty hangar belongs to the object.
3. **Fine scan.** Each fixed scanner then scans only the area around the object,
   at a point spacing set by the quality level.
4. **Rover scan.** The fixed scanners cannot see the underside, so the rover
   selects stations that show the most of the underside not yet scanned. It plans
   a path on the floor, and the Ouster checks the path ahead. If the path is
   blocked, the rover stops and plans again. Low items on the floor, such as a
   hose, are marked as no-drive. A SICK safety scanner on the front also stops the
   rover if a person comes too close. At each station the rover measures its
   position against the wall targets and then scans.
5. **Battery check.** The Husky and the rover's FARO run on batteries. Their run
   times are from the datasheets, and the charge times are estimates. The Ouster,
   SICK, Wi-Fi client and warning light draw 39 W from the Husky's 480 Wh battery,
   which takes its run time from 3 h to 2.4 h. Drive and turn times use the Husky's
   acceleration limits (3 m/s² and 6 rad/s²). Before each
   station the rover checks that it can drive there, scan, and return to its dock
   with 20% charge left. If it cannot, it charges first. The fixed scanners run on
   mains power.
6. **Merge.** Every scan is placed in the hangar's coordinate frame, the hangar
   walls and floor are removed, and overlapping points are merged on a 2 mm grid.
   The result is one binary PLY file with x, y, z and a sensor number for each
   point.

## Truth / pipeline separation

Rules 7, 8 and 12 say the system can't peek at the answer, so the code is split
in two:

* `hangarscan/truth/` plays the real world. It's the only code that opens the
  object STL. It fires the simulated laser beams, checks for collisions, and
  scores the result.
* `hangarscan/pipeline/` is the robot's brain. It never sees the object STL. It
  only gets the hangar model (the published map), the config files, and the raw
  measurements the instruments would really give it.
* `hangarscan/executor.py` connects the two and only passes across what a real
  instrument would report.

The object stays exactly where the uploaded STL puts it. The pipeline still has to
find it from its own scans.

## Config files

* `config/hardware.json` is the sensor configuration file: the specifications of
  every sensor and the rover, with links to the datasheets.
* `config/site.json` has the hangar dimensions, where every scanner is mounted,
  the target layout and the scan settings.

## The web link

`app.py` runs the site at the link above. You upload an STL and pick live or
background mode. When the run finishes you can download the PLY and the run
report, and watch a 3D replay that you can fast-forward up to 300x. Runs are
kept for 6 days.

To run the site locally:

```
pip install -r requirements.txt -r requirements-web.txt
uvicorn app:app --port 7860
```

Then open http://localhost:7860.

## 3D viewer

`viewer/index.html` replays any run. Every robot and sensor comes from a URDF file in
`viewer/models/`, written by `tools/make_urdf.py`:

| Model | Source | Joints |
|---|---|---|
| Clearpath Husky A200 | Clearpath's official meshes (BSD-3, github.com/husky/husky) | 4 wheels |
| Ouster OS0-32 | Clearpath's official Ouster meshes (BSD-3, clearpath_sensors_description); the OS1 mesh, which has the same housing as the OS0 | fixed |
| SICK nanoScan3 | SICK's STEP file for part 1100334, converted with `tools/convert_cad.py` | fixed |
| FARO Focus Premium | Built to FARO's published dimensions (230 × 183 × 103 mm); FARO does not publish CAD of the scanner | head and mirror |

The viewer also shows the mounts, the wall targets, the area each scanner covers
while it scans, the rover lidars' fields of view while it drives, the rover's
planned path (dashed) and driven path, the battery levels and any collisions.

## Collision detection

The rover's body is checked against the object and the hangar structure along every
drive and through every turn: its faces every 1.5 cm and its inside every 3 cm, so a
thin pole or rail cannot slip between the test points. The tyre tracks are checked
for anything lying on the floor, and every installed scanner and mount is checked
against the object at the start. Each contact shows in the 3D view as a red marker
and a COLLISION line, and goes in `run_log.json` with its time, the robot, the part
and what it touched. The tests are in `tests/test_collision.py`
(`python -m tests.test_collision`).

## Built with

* [Open3D](https://www.open3d.org/) for the ray casting, point clouds and registration.
* [three.js](https://threejs.org/) for the 3D viewer.
* [Clearpath Robotics Husky models](https://github.com/husky/husky) (BSD-3) for the rover in the 3D viewer.
* [Clearpath sensor models](https://github.com/clearpathrobotics/clearpath_common) (BSD-3) for the Ouster lidar.
* SICK's CAD data for the nanoScan3.
* [Modal](https://modal.com/) for hosting the live demo.

# Hangar Scan Challenge

An object gets placed somewhere in the hangar, and the system has to find it on its own and
scan all of it into one point cloud. Everything here runs in simulation, but the
hardware is real products with their datasheet specs.

Live link: https://mikiye2k--hangar-scan-web.us-east.modal.run

## The hardware

| Part | Product | Qty | What it does |
|---|---|---|---|
| Roof scanners at 27.5 m | FARO Focus Premium 150 | 3 | top of the object |
| Scanners on the 12 m catwalks | FARO Focus Premium 150 | 6 | upper sides, and finding the object |
| Scanners on the 6 m catwalks | FARO Focus Premium 150 | 4 | lower sides, nose and tail |
| Rover | Clearpath Husky A200 carrying a FARO Focus Premium 150 | 1 + 1 | the underside, belly and under the wings |
| Rover lidar | Ouster OS0-32 | 1 | lets the rover know where it is and see obstacles |
| Rover safety scanner | SICK nanoScan3 | 1 | stops the rover if a person gets too close |
| Wall targets | printed checkerboard targets | 160 | give every scan its exact position |

That's 16 sensors: 14 FARO scanners, plus the Ouster and the SICK safety scanner on
the rover, which is under the limit of 20. The wall targets are just printed boards, and the FAQ confirms
they don't count as sensors.

The scanners are FARO units because the scoring counts points within 3 mm of the
real surface, and a survey scanner is accurate to about a millimetre. The whole
system costs about $510,000. The full cost breakdown and the reason for each part
are in `docs/BOM_and_writeup.pdf`.

## Pipeline steps

1. **Localize.** Each scanner finds the targets on the walls and
   matches them to the surveyed target map. That puts it within about 0.1 to 1 mm
   of its true position.
2. **Detect.** The fixed scanners do a quick low-detail scan of the whole
   hangar. Anything that isn't part of the empty hangar is the object.
3. **Fine scan.** Each fixed scanner then scans only the area around the
   object, at a point spacing set by the quality level.
4. **Rover scan.** The fixed scanners can't see the bottom, so the
   rover picks spots that will show the most of the underside it hasn't seen yet.
   It plans a path on the floor, and the Ouster watches the way ahead. If
   something is in the way, it stops and replans. A SICK safety scanner on the
   front also stops it if a person gets too close. At each stop it checks its
   position against the wall targets and scans.
5. **Battery check.** Rule 3 asks for battery modeling. The Husky and the rover's FARO
   run on batteries. Their run times are from the datasheets, and the charge times
   are estimates. Before each
   stop the rover checks it can get there, scan, and get back to its dock with 20%
   left. If it can't, it goes and charges first. The fixed scanners are plugged in.
6. **Stitch.** Every scan is moved into the hangar's coordinates, the
   hangar walls and floor are cut out, and overlapping points are merged on a 2 mm
   grid. The result is one binary PLY file with x, y, z and a sensor number per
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

## Run locally

To run a scan locally, install the requirements and start a run:

```
pip install -r requirements.txt
python run.py --object data/b787_10.stl --out out/run1 --seed 0 --quality standard
```

A local run writes 3 files to `out/run1/`:

* `scan.ply` is the point cloud to submit.
* `run_log.json` has the timeline, poses, planned and driven rover paths and any collisions.
* `score.json` is how close the scan came to the real object. It's only for
  checking the work; the pipeline never reads it.

Local runs have 3 quality levels: `quick` (15 mm point spacing), `standard` (8 mm,
runs on a 16 GB laptop) and `high` (5 mm, needs a big machine).

## Test results

Test results for the Boeing 787-10, left where the STL puts it (seed 0, standard
quality):

| | Result |
|---|---|
| Surface within 3 mm | 57.0% |
| Surface within 10 mm | 98.4% |
| Surface within 100 mm | 99.5% |
| Average point error (RMS) | 1.5 mm |
| Time to full scan | 24.2 min |
| Collisions | 0 |

Other test results: the system was also tested on 8 other shapes at random
positions and headings, including a wing on stands, a radome, a rotor blade and a ground vehicle, plus some edge cases: an
object next to the rover dock, one pushed into a corner, one hitting a catwalk
scanner, a panel with a box hanging underneath it at rover height, a stepladder
under the 787's wing, and a 25 mm hose lying on the floor from a ground cart to
the 787's main gear. The rover had no collisions in any of these tests. Before the
floor check was added, the rover drove over the hose 3 times; now low items on
the floor are marked as no-drive and the collision check follows each tyre's
track. The test scripts are in `tools/`.

A test without the 3 roof scanners showed what they add. On the 787, coverage
within 10 mm dropped from 98.4% to 91.0%, and on the top of the fuselage and wings
from 98.2% to 73.8%. To repeat it, add `--without R1,R2,R3` to the run command.

## Config files

* `config/hardware.json` is the sensor config file: specs for every sensor and
  the rover, with links to the datasheets.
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

Rule 16 asks for this. `viewer/index.html` replays any run. It shows the Husky
using Clearpath's official 3D models (BSD-3 license, from github.com/husky/husky),
and the FARO built to its published dimensions with both moving parts: the head
that turns and the spinning mirror. You also see the mounts, the wall targets,
what each scanner is looking at while it scans, the rover lidars' fields of view
while it drives, the rover's planned path (dashed) and driven path, the battery
levels and any collisions.

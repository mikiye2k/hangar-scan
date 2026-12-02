"""Debug: show the rover floor grid (static hangar obstacles) and the dock."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hangarscan.common import load_json  # noqa: E402
from hangarscan.pipeline.hangar_map import HangarMap  # noqa: E402
from hangarscan.pipeline.plan import FloorGrid  # noqa: E402

site = load_json("site.json")
g = FloorGrid(site, HangarMap("data/hangar.stl", site), inflate=1.0)
print("blocked fraction", g.static.mean())
dock = np.array(site["rover"]["dock"][:2])
print("dock free", g.free(dock[None]))
p = g.astar(dock, np.array([0.0, 0.0]))
print("path dock->centre", None if p is None else len(p))
# coarse ascii map (2 m per char)
step = int(2 / g.cell)
for j in range(g.ny - 1, -1, -step):
    print("".join("#" if g.static[i:i + step, j:j + step].any() else "." for i in range(0, g.nx, step)))

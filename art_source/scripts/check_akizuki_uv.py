"""Independent UV checks on the triangles exported by unwrap_akizuki.py."""

import sys
import shapely as sh
import numpy as np

file, count = "/tmp/akizuki_uv.npy", 154908
if "--turret-b" in sys.argv:
    file, count = "/tmp/turret_b_uv.npy", 13916
elif "--battery" in sys.argv:
    file, count = "/tmp/battery_uv.npy", 41108
elif "--heavy" in sys.argv:
    file, count = "/tmp/heavy_uv.npy", 10328
elif "--autocannons" in sys.argv:
    file, count = "/tmp/autocannons_uv.npy", 10368
elif "--pd" in sys.argv:
    file, count = "/tmp/pd_uv.npy", 21840
t = np.load(file).astype(float)
assert len(t) == count and t.min() > 0 and t.max() < 1
a, b, c = t.transpose(1, 0, 2)
area = np.linalg.det(np.stack((b - a, c - a), axis=1)) / 2
print(
    "coverage",
    area.sum(),
    "flipped/zero",
    sum(area <= 0),
    "smallest",
    area.min(),
    flush=True,
)
p = sh.polygons(t)
tree = sh.STRtree(p)
i, j = tree.query(p)
keep = i < j
i, j = i[keep], j[keep]
hits = sh.relate_pattern(p[i], p[j], "2********")
print("overlaps", sum(hits), i[hits][:20])
assert not hits.any() and area.min() > 0

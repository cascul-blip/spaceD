"""Independent UV checks on the triangles exported by unwrap_akizuki.py."""

import sys
import shapely as sh
import numpy as np

turret = "--turret-b" in sys.argv
t = np.load("/tmp/turret_b_uv.npy" if turret else "/tmp/akizuki_uv.npy").astype(float)
assert len(t) == (13916 if turret else 154908) and t.min() > 0 and t.max() < 1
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

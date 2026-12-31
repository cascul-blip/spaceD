"""Build a single hard-surface UV atlas for the reviewed near-camera mesh."""

from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
assert Path(bpy.data.filepath).resolve() == root / "akizuki_game.blend"
size = 8192
pad = 5
charts = []
meshes = [o.data for o in bpy.context.scene.objects if o.type == "MESH"]


def unwrap(m):
    assert not m.uv_layers
    m.uv_layers.new(name="Akizuki")
    adjacent = defaultdict(list)
    for f in m.polygons:
        for key in f.edge_keys:
            adjacent[key].append(f.index)
    faces = list(m.polygons)
    seen = set()
    for f in faces:
        if f.index in seen:
            continue
        n = f.normal.copy()
        ids = []
        stack = [f]
        seen.add(f.index)
        while stack:
            p = stack.pop()
            ids.extend(p.loop_indices)
            for key in p.edge_keys:
                for index in adjacent[key]:
                    if index in seen:
                        continue
                    q = faces[index]
                    if q.normal.dot(n) > 0.84 and q.normal.dot(p.normal) > 0.86:
                        seen.add(index)
                        stack.append(q)
        # Align the chart to a long edge of its seed face.
        v = [m.vertices[i].co for i in f.vertices]
        axis = max(
            (a - b for a, b in zip(v, v[1:] + v[:1])), key=lambda e: e.length_squared
        )
        y = n.cross(axis).normalized()
        x = y.cross(n)
        points = [m.vertices[m.loops[i].vertex_index].co for i in ids]
        uv = np.array([(p.dot(x), p.dot(y)) for p in points])
        uv -= uv.min(axis=0)
        w, h = uv.max(axis=0)
        if h > w:
            uv = np.column_stack((uv[:, 1], w - uv[:, 0]))
            w, h = h, w
        assert h > 0, (m.name, f.index)
        charts.append((w, h, m, ids, uv))


for m in meshes:
    unwrap(m)
charts.sort(key=lambda c: (-c[1], -c[0]))
print(len(charts), "charts", flush=True)


def pack(density):
    rows = []
    result = []
    y = 0
    for w, h, *_ in charts:
        scale = max(density, min(3 / h, 128 / w))
        a, b = int(np.ceil(w * scale)) + pad * 2, int(np.ceil(h * scale)) + pad * 2
        if a > size:
            return
        for row in rows:
            if row[0] + a <= size and b <= row[2]:
                break
        else:
            row = [0, y, b]
            rows.append(row)
            y += b
            if y > size:
                return
        result.append((row[0] + pad, row[1] + pad, scale))
        row[0] += a
    return result


lo, hi = 0, 24
for _ in range(14):
    mid = (lo + hi) / 2
    if pack(mid):
        lo = mid
    else:
        hi = mid
print("density", lo, flush=True)
assert lo > 0
coords = {m: np.zeros((len(m.loops), 2), np.float32) for m in meshes}
for (w, h, m, ids, uv), (x, y, scale) in zip(charts, pack(lo)):
    coords[m][ids] = (uv * scale + (x, y)) / size
image = Image.new("RGB", (size, size), "#101b28")
draw = ImageDraw.Draw(image)
triangles = []
for m, uv in coords.items():
    m.uv_layers.active.data.foreach_set("uv", uv.ravel())
    m.update()
    triangles.extend(uv[list(t.loops)] for t in m.loop_triangles)
    pixels = uv * np.array([size, -size]) + [0, size]
    for p in m.polygons:
        draw.polygon(
            [tuple(pixels[i]) for i in p.loop_indices],
            fill="#e3dbc4" if m.name.endswith("Hull") else "#f4ae55",
            outline="#273a4d",
        )
np.save("/tmp/akizuki_uv.npy", triangles)
image.resize((1600, 1600), Image.Resampling.LANCZOS).save(
    root.parent / "docs/models/akizuki/uv-layout.png"
)
bpy.ops.wm.save_as_mainfile(filepath="/tmp/akizuki_uv.blend", compress=True)

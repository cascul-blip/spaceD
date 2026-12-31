"""Isolated nearest-surface tangent bake. Start on the original master."""

from pathlib import Path
from collections import defaultdict
import runpy
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.ndimage import distance_transform_edt

root = Path(__file__).resolve().parents[1]
size = 8192
scene = bpy.context.scene
assert Path(bpy.data.filepath).resolve() == root / "akizuki.blend"
scene.frame_set(1)
deps = bpy.context.evaluated_depsgraph_get()


def read(items, key, width=3, dtype=np.float32):
    a = np.empty((len(items), width), dtype)
    items.foreach_get(key, a.ravel())
    return a


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)


def dot(a, b):
    return (a * b).sum(axis=-1)


def high(o):
    m = o.evaluated_get(deps).data
    transform = np.array(o.matrix_world, dtype=np.float32)
    v = read(m.vertices, "co") @ transform[:3, :3].T + transform[:3, 3]
    tri = read(m.loop_triangles, "vertices", 3, np.int32)
    normals = unit(read(m.corner_normals, "vector") @ np.linalg.inv(transform[:3, :3]))
    return v, tri, normals[read(m.loop_triangles, "loops", 3, np.int32)]


source = {o.name: high(o) for o in scene.objects if o.type == "MESH"}
# Recreate the batching order and verify the exact local geometry before sampling.
sys.argv.append("check")
parts = runpy.run_path(str(root / "scripts/optimize_akizuki.py"))["parts"]
groups = defaultdict(list)
for o in parts:
    m = o.evaluated_get(deps).data
    key = "Geometry | " + (o.parent.name if o.parent else "Hull")
    mat = np.array(o.matrix_world, dtype=np.float32)
    groups[key].append(
        (o.name, read(m.vertices, "co") @ mat[:3, :3].T + mat[:3, 3], len(m.polygons))
    )
bpy.ops.wm.open_mainfile(filepath="/tmp/akizuki_uv.blend")
scene = bpy.context.scene
scene.frame_set(1)
out = np.zeros((size, size, 3), np.uint8)
filled = 0


def raster(uv):
    # Vectorize batches of pixel centers inside the triangle bounding boxes.
    lo = np.ceil(uv.min(1) - 0.5).astype(int)
    dim = np.maximum(np.floor(uv.max(1) - 0.5).astype(int) - lo + 1, 0)
    counts = dim.prod(axis=1)
    ends = counts.cumsum()
    for begin in range(0, ends[-1], 200000):
        idx = np.arange(begin, min(begin + 200000, ends[-1]))
        t = np.searchsorted(ends, idx, side="right")
        y, x = np.divmod(idx - ends[t] + counts[t], dim[t, 0])
        x += lo[t, 0]
        y += lo[t, 1]
        a, b, c = uv[t].transpose(1, 0, 2)

        def cross(u, v):
            return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

        ab, ac, ap = b - a, c - a, np.column_stack((x, y)) + 0.5 - a
        det = cross(ab, ac)
        u = cross(ap, ac) / det
        v = cross(ab, ap) / det
        keep = (u >= 0) & (v >= 0) & (u + v <= 1)
        if keep.any():
            yield x[keep], y[keep], t[keep], np.column_stack((1 - u - v, u, v))[
                keep
            ].astype(np.float32)


def interp(values, weights):
    return (values * weights[:, :, None]).sum(axis=1)


def sample(tree, triangles, normals, points):
    hits = [tree.find_nearest(p) for p in points.tolist()]
    q = np.asarray([h[0] for h in hits], np.float32)
    index = np.asarray([h[2] for h in hits])
    a, b, c = triangles[index].transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    d = np.maximum(dot(n, n), 1e-30)
    u = dot(n, np.cross(q - a, c - a)) / d
    v = dot(n, np.cross(b - a, q - a)) / d
    w = np.clip(np.column_stack((1 - u - v, u, v)), 0, 1)
    return unit(interp(normals[index], w))


for name, group in groups.items():
    obj = scene.objects[name]
    m = obj.data

    mat = np.array(obj.matrix_world, dtype=np.float32)
    assert np.allclose(mat[:3, :3].T @ mat[:3, :3], np.eye(3), atol=1e-5)
    verts = read(m.vertices, "co") @ mat[:3, :3].T + mat[:3, 3]
    loops = read(m.loop_triangles, "loops", 3, np.int32)
    positions = verts[read(m.loop_triangles, "vertices", 3, np.int32)]
    uv = read(m.uv_layers.active.data, "uv", 2).astype(float)[loops] * size
    normal = read(m.corner_normals, "vector") @ mat[:3, :3].T
    # Blender's tangent API requires tris or quads. Use its own tessellation.
    proxy = bpy.data.meshes.new("Tangent basis")
    proxy.from_pydata(
        verts.tolist(), [], read(m.loop_triangles, "vertices", 3, np.int32).tolist()
    )
    proxy.uv_layers.new(name="Akizuki").data.foreach_set(
        "uv", (uv / size).astype(np.float32).ravel()
    )
    for p in proxy.polygons:
        p.use_smooth = True
    proxy.normals_split_custom_set(normal[loops].reshape(-1, 3).tolist())
    proxy.update()
    proxy.calc_tangents()
    tangent = read(proxy.loops, "tangent").reshape(-1, 3, 3)
    sign = read(proxy.loops, "bitangent_sign", 1).reshape(-1, 3)
    bpy.data.meshes.remove(proxy)
    polygons = read(m.loop_triangles, "polygon_index", 1, np.int32).ravel()
    start = face = 0
    for part, check, num in group:
        assert np.allclose(
            check, verts[start : start + len(check)], atol=0.0001, rtol=0
        ), part
        start += len(check)
        ids = np.flatnonzero((polygons >= face) & (polygons < face + num))
        face += num
        hv, ht, hn = source.pop(part)
        tree = BVHTree.FromPolygons(hv.tolist(), ht.tolist(), all_triangles=True)
        triangles = hv[ht]
        for x, y, t, w in raster(uv[ids]):
            i = ids[t]
            corners = loops[i]
            pos = interp(positions[i], w)
            hi = sample(tree, triangles, hn, pos)
            n = unit(interp(normal[corners], w))
            tan = interp(tangent[i], w)
            tan = unit(tan - dot(tan, n)[:, None] * n)
            bitan = np.cross(n, tan) * sign[i, :1]
            rgb = np.column_stack((dot(hi, tan), dot(hi, bitan), dot(hi, n)))
            # Reject a back face across a thin wall or an unrelated perpendicular side.
            rgb[rgb[:, 2] < 0.24] = (0, 0, 1)
            assert np.isfinite(rgb).all()
            out[size - 1 - y, x] = np.rint((np.clip(rgb, -1, 1) + 1) * 127.5).astype(
                np.uint8
            )
            filled += len(t)
    assert start == len(verts) and face == len(m.polygons)
    print(name, filled, flush=True)
assert not source
empty = out[:, :, 2] == 0
print("sampled", np.count_nonzero(~empty), "texels", flush=True)
dist, index = distance_transform_edt(empty, return_indices=True)
edge = empty & (dist <= 5)
out[edge] = out[index[0][edge], index[1][edge]]
out[empty & ~edge] = (128, 128, 255)
image = Image.fromarray(out)
image.save(root / "akizuki_normal.png")
image.resize((1200, 1200), Image.Resampling.LANCZOS).save(
    root.parent / "docs/models/akizuki/normal-preview.png"
)

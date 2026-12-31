"""Factory materials for the two fixed bow guns, on top of the painted ABC copy."""

from pathlib import Path
import sys
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
from factory_material import apply_finish, pack_charts, palette
from uv_raster import raster, interp

sys.path.pop(0)

assert Path(bpy.data.filepath).resolve() == root / "akizuki_battery_factory.blend"
scene = bpy.context.scene
scene.frame_set(1)
parts = {
    o.data: o.name for o in scene.objects if o.name.startswith("Geometry | Heavy ")
}
assert len(parts) == 4
size, pad = 2048, 6
maps = pack_charts(parts, size, pad, armor_scale=1.5)
paint = np.zeros((size, size, 7), np.float32)
filled = np.zeros((size, size), bool)
random = np.random.default_rng(101)
layer_name = "Heavy Finish"


def shade(pos, normal, material, moving):
    x, y, z = pos.T
    # Axial measurements follow each sliding tube from its own muzzle.
    d = -y
    r = np.hypot(x, z)
    angle = np.arctan2(z, x)
    surface = np.array([palette[key] for key in material])
    height = np.full(len(x), 0.5)

    def coat(mask, rgb, rough, metal, h=0.5):
        surface[mask, :3] = rgb
        surface[mask, 3:] = rough, metal
        height[mask] = h

    def bolts(mask, radius, count, diameter):
        # Angular distance to the nearest fastener on this annular face.
        arc = 2 * np.pi / count
        dist = np.hypot(r - radius, radius * ((angle + arc / 2) % arc - arc / 2))
        coat(mask & (dist < diameter * 0.5), (28, 28, 31), 0.48, 0.64, 0.27)
        coat(mask & (dist < diameter * 0.32), (163, 153, 137), 0.32, 0.8, 0.45)

    if moving:
        tube = (r > 1.85) & (d > 1.66) & (d < 26.01)
        coat(tube, (85, 85, 89), 0.3, 0.84)
        # Sleeves, machined joints and paired recognition bands.
        coat(tube & (d > 9.8) & (d < 17.6), (77, 79, 84), 0.32, 0.83)
        for station in (3.3, 9.6, 17.6, 24.7):
            coat(tube & (abs(d - station - 0.1) < 0.14), (31, 32, 35), 0.46, 0.64, 0.27)
            coat(
                tube & (abs(d - station - 0.30) < 0.073),
                (163, 153, 137),
                0.28,
                0.83,
                0.57,
            )
        coat(
            tube & ((abs(d - 2.1) < 0.18) | (abs(d - 2.83) < 0.18)),
            palette["Vermilion"][:3],
            0.38,
            0.12,
        )
        coat((d < 0.29) & (r > 1.38), (177, 166, 146), 0.29, 0.81)
        bolts((d < 0.02) & (normal[:, 1] > 0.95), 1.74, 12, 0.18)
        coat((d > 0.29) & (d < 1.49) & (r > 1.92), (58, 60, 65), 0.28, 0.85)
        coat((d > 26.04) & (r > 1.86), (160, 154, 143), 0.22, 0.91)
        # Indexed slots and witness marks at the sliding end.
        arc = (angle + np.pi / 8) % (np.pi / 4) - np.pi / 8
        slot = tube & (abs(d - 21) < 2.65) & (abs(arc) < 0.067)
        coat(slot, (40, 42, 47), 0.42, 0.72, 0.26)
        coat(
            slot & (abs(arc) < 0.031) & (abs(d - 21) < 2.45),
            (113, 110, 106),
            0.33,
            0.8,
            0.39,
        )
        coat(
            tube & (abs(d - 25.5) < 0.14) & (abs(arc) < 0.078),
            (227, 155, 48),
            0.41,
            0.38,
        )
        surface[:, 3] += 0.026 * np.sin(57 * d)
    else:
        collar = (d < 32.5) & (r > 2.01)
        coat(collar, (94, 95, 99), 0.36, 0.79)
        coat(collar & (d < 29.42), (167, 155, 137), 0.27, 0.85)
        bolts(collar & (d < 29.15), 2.25, 16, 0.19)
        coat(
            collar & ((abs(d - 29.75) < 0.12) | (abs(d - 31.86) < 0.09)),
            (38, 39, 42),
            0.44,
            0.69,
            0.28,
        )
        coat(collar & (abs(d - 30.2) < 0.10), (151, 137, 114), 0.31, 0.8)
        bolts((abs(d - 32.5) < 0.01) & (normal[:, 1] > 0.94), 3.15, 16, 0.20)
        # Ivory underside inspection door, inset lock and two lift markings.
        door = (z < -5.63) & (normal[:, 2] < -0.99)
        border = np.maximum(abs(x) - 1.35, abs(d - 36.4) - 1.61)
        coat(door, (216, 199, 173), 0.45, 0.05)
        coat(door & (abs(border) < 0.04), (89, 79, 67), 0.5, 0.3, 0.32)
        coat(
            door & (abs(x) < 0.49) & (abs(d - 35.36) < 0.13),
            (59, 60, 61),
            0.41,
            0.7,
            0.25,
        )
        mark = door & (abs(abs(x) - 1.04) < 0.14) & (abs(d - 36.4) < 0.8)
        coat(mark, (62, 61, 57), 0.42, 0.31)
        coat(mark & ((d + 0.75 * x) % 0.43 < 0.215), (224, 156, 51), 0.39, 0.2)
    surface[:, 3] += random.normal(0, 0.007, len(x))
    return np.column_stack((surface, height, material == "Glazing"))


for mesh, name in parts.items():
    uv = maps[mesh]
    layer = mesh.uv_layers.new(name=layer_name)
    layer.data.foreach_set("uv", (uv / size).astype(np.float32).ravel())
    mesh.uv_layers.active_index = 0
    mesh.uv_layers["Akizuki"].active_render = True
    tris = list(mesh.loop_triangles)
    points = np.array([v.co[:] for v in mesh.vertices])[
        [list(t.vertices) for t in tris]
    ]
    normals = np.array([t.normal[:] for t in tris])
    names = np.array([mesh.materials[t.material_index].name for t in tris])
    for u, v, t, w in raster(uv[[list(f.loops) for f in tris]]):
        filled[size - 1 - v, u] = True
        paint[size - 1 - v, u] = shade(
            interp(points[t], w), normals[t], names[t], "recoil" in name
        )
folder = root / "heavy_factory"
folder.mkdir(exist_ok=True)
apply_finish(
    parts, folder, layer_name, "Akizuki | Heavy • twin bow cannons", paint, filled, pad
)
scene.camera = scene.objects["Heavy battery"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "akizuki_heavy_factory.blend"), compress=True
)

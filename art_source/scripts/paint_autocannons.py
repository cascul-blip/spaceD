"""Factory materials for the four twin flank autocannons, on top of the painted heavy copy."""

from pathlib import Path
import sys
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
from factory_material import apply_finish, pack_charts, palette
from uv_raster import raster, interp

sys.path.pop(0)

assert Path(bpy.data.filepath).resolve() == root / "akizuki_heavy_factory.blend"
scene = bpy.context.scene
scene.frame_set(1)
parts = {
    o.data: o.name for o in scene.objects if o.name.startswith("Geometry | AC ")
}
assert len(parts) == 16
size, pad = 2048, 6
maps = pack_charts(parts, size, pad, armor_scale=1.5)
paint = np.zeros((size, size, 7), np.float32)
filled = np.zeros((size, size), bool)
random = np.random.default_rng(203)
layer_name = "Autocannon Finish"


def shade(pos, normal, material, name):
    x, y, z = pos.T
    surface = np.array([palette[key] for key in material])
    height = np.full(len(x), 0.5)

    def coat(mask, rgb, rough, metal, h=0.5):
        surface[mask, :3] = rgb
        surface[mask, 3:] = rough, metal
        height[mask] = h

    def bolts(mask, r_val, angle_val, radius, count, diameter):
        arc = 2 * np.pi / count
        dist = np.hypot(
            r_val - radius, radius * ((angle_val + arc / 2) % arc - arc / 2)
        )
        coat(mask & (dist < diameter * 0.5), (28, 28, 31), 0.48, 0.64, 0.27)
        coat(mask & (dist < diameter * 0.32), (163, 153, 137), 0.32, 0.8, 0.45)

    if "recoil" in name:
        # Local +Y runs from the rear sliding breech (0.98) to the muzzle (8.128).
        r = np.hypot(x, z)
        angle = np.arctan2(z, x)
        bore = material == "Bores"
        tube = (~bore) & (r > 0.35) & (y > 2.12) & (y < 7.05)
        coat(tube, (85, 86, 90), 0.30, 0.84)
        # Darker mid-barrel cooling jacket and machined collar stations.
        coat(tube & (y > 3.2) & (y < 5.12), (75, 77, 82), 0.32, 0.83)
        for station in (2.22, 3.20, 5.20, 6.96):
            coat(
                tube & (abs(y - station) < 0.045),
                (31, 32, 35),
                0.46,
                0.64,
                0.27,
            )
            coat(
                tube & (abs(y - station - 0.068) < 0.028),
                (163, 153, 137),
                0.28,
                0.83,
                0.57,
            )
        # Indexed recessed flutes along the mid-jacket and amber recoil witness ticks.
        arc = (angle + np.pi / 8) % (np.pi / 4) - np.pi / 8
        slot = tube & (abs(y - 4.15) < 0.72) & (abs(arc) < 0.085)
        coat(slot, (40, 42, 47), 0.42, 0.72, 0.26)
        coat(
            slot & (abs(arc) < 0.042) & (abs(y - 4.15) < 0.65),
            (113, 110, 106),
            0.33,
            0.80,
            0.39,
        )
        coat(
            tube & (abs(y - 2.48) < 0.055) & (abs(arc) < 0.09),
            (227, 155, 48),
            0.41,
            0.38,
        )
        # Bright machined rear sliding piston that retracts into the sleeve.
        coat((~bore) & (y <= 2.13) & (r > 0.34), (160, 154, 143), 0.22, 0.91)
        # Darker muzzle shroud with paired vermilion recognition bands.
        shroud = (~bore) & (y >= 7.05) & (y < 8.03) & (r > 0.41)
        coat(shroud, (60, 62, 68), 0.29, 0.85)
        coat(
            shroud & ((abs(y - 7.36) < 0.085) | (abs(y - 7.66) < 0.085)),
            palette["Vermilion"][:3],
            0.38,
            0.12,
        )
        # Machined muzzle crown and annular face fasteners.
        coat((~bore) & (y >= 8.02) & (r > 0.31), (177, 166, 146), 0.28, 0.82)
        bolts(
            (~bore) & (y > 8.11) & (normal[:, 1] > 0.94),
            r,
            angle,
            0.38,
            8,
            0.055,
        )
        surface[:, 3] += 0.022 * np.sin(85 * y)
    elif "elevation" in name:
        # Pivot boot and twin upper/lower recoil sleeves centered at z = +/-0.56.
        boot = y < 0.56
        coat(boot, (56, 59, 65), 0.45, 0.72)
        coat(boot & (abs(z) < 0.035), (32, 34, 38), 0.48, 0.65, 0.28)
        coat(
            boot & (abs(y - 0.14) < 0.03),
            (36, 38, 42),
            0.46,
            0.66,
            0.30,
        )
        z_local = z - np.where(z >= 0, 0.56, -0.56)
        r_s = np.hypot(x, z_local)
        ang_s = np.arctan2(z_local, x)
        sleeve = (y >= 0.54) & (material != "Bores")
        coat(sleeve, (92, 94, 98), 0.34, 0.81)
        coat(
            sleeve & (y > 1.26) & (y < 1.52) & (r_s > 0.48),
            (167, 155, 137),
            0.27,
            0.85,
        )
        coat(
            sleeve & ((abs(y - 1.23) < 0.035) | (abs(y - 1.51) < 0.028)),
            (36, 38, 41),
            0.44,
            0.68,
            0.28,
        )
        coat(
            sleeve & (abs(y - 0.88) < 0.045) & (abs(z_local) < 0.06) & (abs(x) > 0.48),
            (227, 155, 48),
            0.40,
            0.35,
        )
        bolts(
            sleeve & (y > 1.54) & (normal[:, 1] > 0.90),
            r_s,
            ang_s,
            0.45,
            8,
            0.052,
        )
    else:
        # Fixed receiver drum, inboard seat, raised bands and outboard service hatch.
        side = -1.0 if "Port" in name else 1.0
        out = x * side
        d = -y
        r_d = np.hypot(out + 0.54, z)
        ang_d = np.arctan2(z, out + 0.54)
        glazing = material == "Glazing"
        bore = material == "Bores"
        # Inboard structural seat.
        seat = (~glazing) & (~bore) & (out < -0.54) & (r_d > 1.56)
        coat(seat, (54, 57, 63), 0.49, 0.68)
        # Main cylindrical receiver drum.
        drum = (~glazing) & (~bore) & (~seat)
        coat(drum, (96, 98, 103), 0.35, 0.80)
        coat(drum & (d > 4.66) & (d < 5.88), (60, 63, 69), 0.40, 0.78)
        # Machined receiver grooves.
        for station in (0.58, 1.02, 1.24, 4.30, 4.52, 5.86, 6.08):
            coat(
                drum & (abs(d - station) < 0.035),
                (34, 36, 40),
                0.45,
                0.68,
                0.28,
            )
        # Three machined warm-steel receiver bands with radial fasteners.
        band = drum & (
            ((d >= 1.03) & (d <= 1.23))
            | ((d >= 4.31) & (d <= 4.51))
            | ((d >= 5.87) & (d <= 6.07))
        ) & (r_d > 1.57)
        coat(band, (168, 157, 139), 0.27, 0.85)
        for station in (1.13, 4.41, 5.97):
            arc = (ang_d + np.pi / 16) % (np.pi / 8) - np.pi / 16
            bolt = band & (abs(d - station) < 0.045) & (abs(arc) < 0.028)
            coat(bolt, (36, 37, 40), 0.46, 0.66, 0.29)
        # Forward receiver face flange and fastener ring.
        front = drum & (d < 0.24) & (normal[:, 1] > 0.82)
        coat(front, (144, 138, 128), 0.31, 0.82)
        bolts(front, r_d, ang_d, 1.38, 12, 0.11)
        # Outboard service hatch in pristine ivory ceramic with dark recessed bezel.
        hatch = (
            (~glazing)
            & (~bore)
            & (out > 0.72)
            & (d > 1.25)
            & (d < 4.21)
            & (abs(z) < 0.95)
        )
        coat(hatch, (228, 212, 186), 0.44, 0.05)
        hatch_face = hatch & (out > 1.06) & (normal[:, 0] * side > 0.92)
        border = np.maximum(abs(d - 2.73) - 1.28, abs(z) - 0.76)
        coat(hatch_face & (abs(border) < 0.032), (89, 79, 67), 0.50, 0.30, 0.31)
        # Subtle lift/service markings above and below the amber indicator bezel.
        mark = (
            hatch_face
            & (abs(d - 2.73) < 0.62)
            & (abs(abs(z) - 0.52) < 0.07)
        )
        coat(mark, (62, 61, 57), 0.42, 0.31)
        coat(mark & ((d + 0.6 * z) % 0.26 < 0.13), (224, 156, 51), 0.39, 0.20)
        # Recessed indicator bezel around the three amber windows.
        bezel = (
            hatch
            & (out > 1.08)
            & (abs(d - 2.73) < 1.08)
            & (abs(z) < 0.35)
        )
        coat(bezel, (54, 56, 62), 0.42, 0.72, 0.36)
        # Four machined steel corner latches.
        latch = (
            hatch
            & (out > 1.09)
            & ((abs(d - 1.61) < 0.14) | (abs(d - 3.85) < 0.14))
            & (abs(abs(z) - 0.60) < 0.12)
        )
        coat(latch, (166, 155, 138), 0.30, 0.83, 0.58)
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
            interp(points[t], w), normals[t], names[t], name
        )

folder = root / "autocannon_factory"
folder.mkdir(exist_ok=True)
apply_finish(
    parts,
    folder,
    layer_name,
    "Akizuki | Autocannons • twin flank mounts",
    paint,
    filled,
    pad,
)
scene.camera = scene.objects["Forward autocannon"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "akizuki_autocannon_factory.blend"), compress=True
)

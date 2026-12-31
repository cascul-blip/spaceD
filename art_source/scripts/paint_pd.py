"""Factory materials for the six rotary point-defense mounts, on top of the autocannon copy."""

from pathlib import Path
import sys
import bpy
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
from factory_material import apply_finish, pack_charts, palette
from uv_raster import raster, interp

sys.path.pop(0)

assert Path(bpy.data.filepath).resolve() == root / "akizuki_autocannon_factory.blend"
scene = bpy.context.scene
scene.frame_set(1)
parts = {
    o.data: o.name for o in scene.objects if o.name.startswith("Geometry | PD ")
}
assert len(parts) == 24
size, pad = 4096, 7
maps = pack_charts(parts, size, pad, armor_scale=2.4)
paint = np.zeros((size, size, 7), np.float32)
filled = np.zeros((size, size), bool)
random = np.random.default_rng(307)
layer_name = "PD Finish"

# Three rotary barrel centers in rotor local (x, z).
BARREL_CENTERS = np.array(
    [[0.238 * np.sin(i * 2 * np.pi / 3), 0.238 * np.cos(i * 2 * np.pi / 3)] for i in range(3)]
)


def shade(pos, normal, material, name):
    x, y, z = pos.T
    surface = np.array([palette[key] for key in material])
    height = np.full(len(x), 0.5)
    glazing = material == "Glazing"
    bore = material == "Bores"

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
        coat(mask & (dist < diameter * 0.32), (163, 153, 137), 0.32, 0.80, 0.45)

    if "socket" in name:
        r = np.hypot(x, y)
        ang = np.arctan2(y, x)
        pedestal = (~bore) & (z < -0.075)
        coat(pedestal, (54, 57, 63), 0.48, 0.70)
        # Top deck perimeter seam and corner mounting bolts on the pedestal.
        top = pedestal & (z > -0.10) & (normal[:, 2] > 0.90)
        border = np.maximum(abs(x) - 1.23, abs(y) - 1.29)
        coat(top & (abs(border) < 0.024), (30, 32, 36), 0.50, 0.65, 0.28)
        corner_d = np.hypot(abs(x) - 1.15, abs(y) - 1.21)
        coat(top & (corner_d < 0.075), (28, 28, 31), 0.48, 0.64, 0.27)
        coat(top & (corner_d < 0.048), (163, 153, 137), 0.32, 0.80, 0.46)
        # Circular bearing seat with warm machined flange and 12 fasteners.
        seat = (~bore) & (z >= -0.075)
        coat(seat, (86, 88, 93), 0.36, 0.80)
        coat(seat & (z < 0.065) & (r > 1.14), (167, 155, 137), 0.28, 0.85)
        coat(seat & (abs(z - 0.062) < 0.014), (34, 36, 40), 0.46, 0.68, 0.28)
        coat(seat & (z > 0.13) & (r < 1.18), (42, 44, 49), 0.46, 0.72)
        bolts(seat & (z > 0.04) & (z < 0.15) & (normal[:, 2] > 0.45), r, ang, 1.21, 12, 0.068)

    elif "traverse" in name:
        r = np.hypot(x, y)
        ceramic = material == "Ceramic"
        # Bearing race and index tabs (z < 0.40).
        race = (~glazing) & (~bore) & (~ceramic) & (z < 0.40)
        coat(race, (66, 68, 74), 0.36, 0.82)
        coat(race & (z > 0.245) & (z < 0.302) & (r > 1.03), (163, 153, 137), 0.28, 0.84)
        coat(race & (abs(z - 0.298) < 0.012), (32, 34, 38), 0.46, 0.66, 0.28)
        coat(
            race & (material == "Secondary armor") & (r > 1.06),
            (168, 158, 140),
            0.30,
            0.83,
            0.56,
        )
        # Inner structural fork.
        fork = (~glazing) & (~bore) & (~ceramic) & (z >= 0.40)
        coat(fork, (62, 65, 71), 0.44, 0.74)
        # Satin warm-steel lower cheek guards.
        guard = fork & (material == "Secondary armor") & (z < 0.82) & (abs(x) > 0.64)
        coat(guard, (146, 139, 126), 0.32, 0.80)
        coat(guard & (abs(z - 0.76) < 0.022), (36, 38, 42), 0.46, 0.68, 0.28)
        # Side louvers/vents.
        vent = fork & (abs(x) > 1.11) & (z < 1.12)
        coat(vent, (34, 36, 40), 0.50, 0.66, 0.26)
        # Trunnion pivot caps centered at (y=0, z=1.47).
        r_cap = np.hypot(y, z - 1.47)
        ang_cap = np.arctan2(z - 1.47, y)
        cap = fork & (abs(x) > 1.07) & (r_cap < 0.37)
        coat(cap, (58, 60, 66), 0.38, 0.80)
        coat(cap & (r_cap > 0.295) & (abs(x) > 1.14), (167, 155, 137), 0.27, 0.85)
        coat(cap & (r_cap < 0.195) & (abs(x) > 1.20), (156, 148, 134), 0.30, 0.83)
        coat(cap & (abs(r_cap - 0.292) < 0.016), (30, 32, 36), 0.46, 0.68, 0.28)
        bolts(
            cap & (abs(normal[:, 0]) > 0.88) & (abs(x) > 1.18),
            r_cap,
            ang_cap,
            0.245,
            8,
            0.038,
        )
        # Paired pristine ivory ceramic cheek shields with twin vermilion slashes.
        coat(ceramic, palette["Ceramic"][:3], 0.43, 0.05)
        surface[ceramic & (z < 0.94), :3] *= 0.95
        outer = ceramic & (abs(x) > 1.09) & (abs(normal[:, 0]) > 0.90)
        border = np.maximum(abs(y + 0.055) - 0.66, abs(z - 1.26) - 0.58)
        coat(outer & (abs(border) < 0.018), (94, 84, 72), 0.50, 0.28, 0.32)
        # Paired vermilion recognition stripes on upper-forward cheek shoulder.
        u_stripe = y + 0.22 * (z - 1.62)
        stripe = (
            ceramic
            & (abs(x) > 0.84)
            & (z > 1.46)
            & ((abs(u_stripe - 0.41) < 0.046) | (abs(u_stripe - 0.55) < 0.046))
        )
        coat(stripe, palette["Vermilion"][:3], 0.38, 0.12)
        # Subtle recessed corner fasteners on the outer ceramic cheek faces.
        rivet_d = np.hypot(abs(y + 0.055) - 0.54, abs(z - 1.26) - 0.47)
        coat(outer & (rivet_d < 0.032), (82, 76, 68), 0.48, 0.45, 0.30)
        coat(outer & (rivet_d < 0.019), (166, 156, 140), 0.32, 0.78, 0.46)

    elif "elevation" in name:
        r_sp = np.hypot(x, z)
        ang_sp = np.arctan2(z, x)
        # Main elevating gun cradle.
        cradle = (~glazing) & (~bore) & (z < 0.46) & (y < 0.51)
        coat(cradle, (64, 67, 73), 0.42, 0.76)
        rear = cradle & (y < -0.56) & (normal[:, 1] < -0.90)
        rear_border = np.maximum(abs(x) - 0.38, abs(z) - 0.34)
        coat(rear & (abs(rear_border) < 0.020), (32, 34, 38), 0.48, 0.66, 0.28)
        rear_bolt = np.hypot(abs(x) - 0.30, abs(z) - 0.26)
        coat(rear & (rear_bolt < 0.036), (28, 28, 31), 0.48, 0.64, 0.27)
        coat(rear & (rear_bolt < 0.022), (163, 153, 137), 0.32, 0.80, 0.46)
        # Forward rotor spindle collar.
        spindle = (~glazing) & (~bore) & (y >= 0.50) & (z < 0.56)
        coat(spindle, (90, 92, 97), 0.34, 0.82)
        coat(spindle & (y > 0.635) & (y < 0.705) & (r_sp > 0.48), (168, 157, 139), 0.27, 0.85)
        coat(spindle & (abs(y - 0.63) < 0.018), (34, 36, 40), 0.45, 0.68, 0.28)
        bolts(
            spindle & (y > 0.68) & (normal[:, 1] > 0.65),
            r_sp,
            ang_sp,
            0.51,
            8,
            0.042,
        )
        # Top electro-optical sight hood in pristine ivory ceramic.
        hood = (~glazing) & (~bore) & (z >= 0.46) & (material == "Secondary armor") & (y < 0.43)
        coat(hood, (232, 216, 190), 0.43, 0.05)
        hood_top = hood & (z > 0.74) & (normal[:, 2] > 0.90)
        hood_border = np.maximum(abs(x) - 0.37, abs(y + 0.02) - 0.31)
        coat(hood_top & (abs(hood_border) < 0.016), (92, 82, 70), 0.50, 0.28, 0.32)
        mark = hood_top & (abs(abs(x) - 0.28) < 0.045) & (abs(y + 0.02) < 0.19)
        coat(mark, (62, 61, 57), 0.42, 0.31)
        coat(mark & ((y + 0.65 * x) % 0.14 < 0.07), (224, 156, 51), 0.39, 0.20)
        # Forward optic bezel and machined lens rings.
        optic_ring = (~glazing) & (~bore) & (z >= 0.46) & (y >= 0.43)
        coat(optic_ring, (164, 154, 138), 0.26, 0.86)
        bezel = (~glazing) & (~bore) & (z >= 0.46) & (y > 0.34) & (y < 0.435) & (material != "Secondary armor")
        coat(bezel, (34, 36, 40), 0.36, 0.72)

    else:
        # 3-barrel rotary cluster: rear drive drum, two clamps, three barrels.
        r_all = np.hypot(x, z)
        ang_all = np.arctan2(z, x)
        # Distance to the nearest of the three barrel axes.
        dx = x[:, None] - BARREL_CENTERS[None, :, 0]
        dz = z[:, None] - BARREL_CENTERS[None, :, 1]
        r_t = np.hypot(dx, dz).min(axis=1)
        # Rear rotor drive drum.
        drive = (~bore) & (y < 0.995) & (r_t > 0.135)
        coat(drive, (66, 68, 74), 0.30, 0.86)
        coat(drive & (y > 0.915) & (y < 0.962) & (r_all > 0.38), (164, 154, 138), 0.27, 0.85)
        coat(drive & (abs(y - 0.912) < 0.015), (30, 32, 36), 0.46, 0.68, 0.28)
        # Three rotary barrels.
        barrels = (~bore) & (y >= 0.96) & (r_t <= 0.152)
        coat(barrels, (80, 82, 87), 0.28, 0.87)
        for station in (1.27, 1.45, 2.55):
            coat(barrels & (abs(y - station) < 0.018), (30, 32, 36), 0.46, 0.66, 0.28)
            coat(
                barrels & (abs(y - station - 0.028) < 0.012),
                (162, 152, 136),
                0.28,
                0.84,
                0.56,
            )
        # Dark blued forward muzzle sleeves and machined warm-steel crowns.
        coat(barrels & (y >= 2.57) & (y < 2.89), (60, 62, 68), 0.29, 0.85)
        coat(barrels & (y >= 2.89) & (r_t > 0.105), (177, 166, 146), 0.27, 0.84)
        # Two barrel clamp rings (separate from barrels by r_t > 0.152).
        clamp = (
            (~bore)
            & (r_t > 0.152)
            & (((y >= 1.335) & (y <= 1.475)) | ((y >= 2.645) & (y <= 2.785)))
        )
        coat(clamp, (58, 60, 66), 0.34, 0.83)
        coat(
            clamp
            & (((y > 1.425) & (y < 1.465)) | ((y > 2.735) & (y < 2.775)))
            & (r_all > 0.385),
            (168, 157, 139),
            0.27,
            0.85,
        )
        # Crisp vermilion recognition band around the forward barrel clamp.
        coat(
            clamp & (abs(y - 2.695) < 0.032) & (r_all > 0.405),
            palette["Vermilion"][:3],
            0.38,
            0.12,
        )
        # Indexed fastener notches around the clamp rims.
        arc6 = (ang_all + np.pi / 6) % (np.pi / 3) - np.pi / 6
        coat(
            clamp & (r_all > 0.408) & (abs(arc6) < 0.045) & ((abs(y - 1.385) < 0.022) | (abs(y - 2.752) < 0.016)),
            (32, 34, 38),
            0.46,
            0.68,
            0.29,
        )
        surface[:, 3] += 0.020 * np.sin(120 * y)

    surface[:, 3] += random.normal(0, 0.007, len(x))
    return np.column_stack((surface, height, glazing))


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

folder = root / "pd_factory"
folder.mkdir(exist_ok=True)
apply_finish(
    parts,
    folder,
    layer_name,
    "Akizuki | Point defense • rotary mounts",
    paint,
    filled,
    pad,
)
scene.camera = scene.objects["PD Fore"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "akizuki_pd_factory.blend"), compress=True
)

"""Paint B or pass -- battery for all three twin mounts. Run on the UV master in Blender 4.3."""

import sys
from pathlib import Path
from collections import defaultdict
import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "scripts"))
from uv_raster import raster, interp

sys.path.pop(0)
assert Path(bpy.data.filepath).resolve() == root / "akizuki_uv.blend"
scene = bpy.context.scene
scene.frame_set(1)
battery = "battery" in sys.argv
mounts = "ABC" if battery else "B"
labels = {
    o.data: (letter, f"{letter}-0{number}")
    for number, letter in enumerate("ABC", 1)
    if letter in mounts
    for o in scene.objects
    if o.name.startswith(f"Geometry | {letter} ")
}
meshes = list(labels)
assert len(meshes) == 5 * len(mounts)
size = 4096 if battery else 2048
padding = 7 if battery else 5
finish = "Battery Finish" if battery else "B Finish"
weathered = "weathered" in sys.argv
variant = "turret_b" if weathered else "turret_b_factory"
if battery:
    assert not weathered
    variant = "battery_factory"
folder = root / variant
folder.mkdir(exist_ok=True)
# Repack the existing charts without introducing new seams or changing UV0.
charts = []
maps = {}
for m in meshes:
    base = m.uv_layers["Akizuki"]
    uv = np.array([v.uv[:] for v in base.data]) * 8192
    maps[m] = np.zeros_like(uv)
    linked = defaultdict(list)
    for p in m.polygons:
        for i in p.loop_indices:
            linked[tuple(uv[i])].append(p.index)
    seen = set()
    for p in m.polygons:
        if p.index in seen:
            continue
        ids = []
        stack = [p.index]
        while stack:
            j = stack.pop()
            if j in seen:
                continue
            seen.add(j)
            for i in m.polygons[j].loop_indices:
                ids.append(i)
                stack.extend(linked[tuple(uv[i])])
        xy = uv[ids] - uv[ids].min(0)
        # Give paintable armor priority over hidden surfaces and small mechanism parts.
        if m.materials[p.material_index].name in ("Ceramic", "Vermilion"):
            xy *= 3.6
        w, h = xy.max(0)
        charts.append((w, h, m, ids, xy))
charts.sort(key=lambda item: (-item[1], -item[0]))


def pack(scale):
    rows = []
    y = 0
    for w, h, m, ids, xy in charts:
        a, b = (
            int(np.ceil(w * scale)) + 2 * padding,
            int(np.ceil(h * scale)) + 2 * padding,
        )
        if a > size:
            return False
        for row in rows:
            if row[0] + a <= size:
                break
        else:
            row = [0, y]
            rows.append(row)
            y += b
            if y > size:
                return False
        maps[m][ids] = xy * scale + np.array(row) + padding
        row[0] += a
    return True


lo, hi = 0, 6
for _ in range(13):
    trial = (lo + hi) / 2
    if pack(trial):
        lo = trial
    else:
        hi = trial
assert lo > 0 and pack(lo)
print(len(charts), "charts at", lo, "x ship density", flush=True)
# sRGB base reflectance, perceptual roughness, metallic.
palette = {
    "Ceramic": (235, 219, 193, 0.43, 0.05),
    "Vermilion": (179, 50, 30, 0.39, 0.12),
    "Secondary armor": (147, 139, 124, 0.31, 0.78),
    "Gunmetal": (96, 98, 102, 0.36, 0.8),
    "Structure": (62, 65, 71, 0.48, 0.69),
    "Bores": (22, 22, 25, 0.74, 0.42),
    "Burnished barrel": (84, 82, 84, 0.27, 0.88),
    "Glazing": (255, 118, 12, 0.23, 0),
    "Insignia": (215, 144, 49, 0.37, 0.58),
}
shape = (size, size)
filled = np.zeros(shape, bool)
paint = np.zeros((*shape, 7), np.float32)
triangles = []
rng = np.random.default_rng(193)


def noise(sigma):
    field = gaussian_filter(rng.standard_normal(shape, dtype=np.float32), sigma)
    return field / field.std()


grain = noise(0.42)
fleck = noise(1.6)
wash = noise(8)
cloud = noise(29)
# Each face is shaded in its own moving part's local space.
for m in meshes:
    uv = maps[m]
    letter, stencil = labels[m]
    # C is rolled 180 degrees around the forward axis. Rotate the lettering
    # within each cheek so both flanks read upright from the ship's broadside.
    upright = -1 if letter == "C" else 1
    layer = m.uv_layers.new(name=finish)
    layer.data.foreach_set("uv", (uv / size).astype(np.float32).ravel())
    m.uv_layers.active_index = 0
    m.uv_layers["Akizuki"].active_render = True
    ts = list(m.loop_triangles)
    tuv = uv[[list(t.loops) for t in ts]]
    triangles.extend(tuv / size)
    vertices = np.array([v.co[:] for v in m.vertices])[[list(t.vertices) for t in ts]]
    normals = np.array([t.normal[:] for t in ts])
    slots = np.array([t.material_index for t in ts])
    colors = np.array([palette[a.name] for a in m.materials])
    names = [a.name for a in m.materials]
    for u, v, t, w in raster(tuv):
        key = (size - 1 - v, u)
        filled[key] = True
        x, y, z = interp(vertices[t], w).T
        nx, ny, nz = normals[t].T
        slot = slots[t]

        def ismat(name):
            return (
                slot == names.index(name) if name in names else np.zeros(len(u), bool)
            )

        armor = ismat("Ceramic")
        data = colors[slot].copy()
        rgb = data[:, :3]
        rough = data[:, 3]
        metal = data[:, 4]
        height = np.full(len(u), 0.5)
        # Warmer hatch, shaded lower belt and paler forward cheek caps.
        rgb[armor & (z < 3.55) & (abs(x) > 5.98)] *= [0.91, 0.90, 0.89]
        rgb[armor & (z > 6.32)] *= [0.92, 0.91, 0.88]
        rgb[armor & (y > 4.5)] *= 1.035
        # A restrained heat tint on the carbon steel sleeve and muzzle soot.
        if "recoil" in m.name:
            heat = 0
            if weathered:
                heat = np.exp(-(((y - 13.1) / 1.35) ** 2))
                rgb += heat[:, None] * [15, 5, -6]
                rgb *= 1 - 0.37 * np.clip((y - 14) / 1.6, 0, 1)[:, None]
            rings = (
                (abs(y - 13.08) < 0.034)
                | (abs(y - 5.68) < 0.046)
                | (abs(y - 5.86) < 0.026)
            )
            rgb[rings] *= 0.53
            height[rings] = 0.31
            rough += 0.045 * np.sin(y * 95) + 0.065 * heat
        if "traverse" in m.name:
            # Lid seal and segmented amber lift markings.
            lid = armor & (nz > 0.99) & (z > 6.4)
            mark = lid & (abs(x) > 1.34) & (abs(x) < 1.68) & (abs(y + 0.76) < 0.88)
            rgb[mark] = [72, 65, 57]
            rgb[mark & ((y + x * 0.72) % 0.44 < 0.22)] = [228, 158, 53]
            # Number the mount on both rear cheeks, upright from either side.
            side = (
                armor
                & (abs(nx) > 0.9)
                & (z > 3.7)
                & (z < 5.7)
                & (y < -2.12)
                & (y > -4.31)
            )
            if side.any():
                label = Image.new("L", (320, 144))
                draw = ImageDraw.Draw(label)
                font = ImageFont.truetype(
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 95
                )
                draw.text((160, 60), stencil, font=font, fill=255, anchor="mm")
                draw.rectangle((29, 111, 191, 120), fill=255)
                for i in range(4):
                    draw.rectangle((215 + i * 20, 111, 225 + i * 20, 120), fill=255)
                a = (
                    (160 + (y + 3.215) * np.sign(x) * upright * 146)
                    .astype(int)
                    .clip(0, 319)
                )
                b = (72 - (z - 4.58) * upright * 146).astype(int).clip(0, 143)
                ink = np.asarray(label)[b, a] / 255 * side
                rgb[:] = rgb * (1 - ink[:, None]) + ink[:, None] * [68, 62, 58]
            # Local maintenance marks on forward side plates.
            tiny = armor & (abs(nx) > 0.9) & (abs(y - 1.94) < 0.4)
            rgb[tiny & (abs(z - 4.48) < 0.07)] = [169, 62, 32]
            rgb[tiny & (abs(z - 4.28) < 0.09) & ((y * 9) % 1 < 0.6)] = [70, 65, 57]
        paint[key] = np.column_stack((rgb, rough, metal, height, ismat("Glazing")))
np.save("/tmp/battery_uv.npy" if battery else "/tmp/turret_b_uv.npy", triangles)
# Recesses and fasteners follow the individual armor plates, including the sloped nose.
bolts = Image.new("L", shape)
draw = ImageDraw.Draw(bolts)
for m in meshes:
    for p in m.polygons:
        if m.materials[p.material_index].name != "Ceramic" or p.area < 3:
            continue
        if abs(p.normal.x) < 0.9 and p.normal.y < 0.5 and p.normal.z < 0.9:
            continue
        if (
            p.center.z > 6.4
            or p.center.z < 2.4
            or (abs(p.normal.x) > 0.9 and p.normal.x * p.center.x < 0)
        ):
            continue
        outline = maps[m][list(p.loop_indices)]
        for i, c in enumerate(outline):
            a, b = outline[i - 1] - c, outline[(i + 1) % len(outline)] - c
            if min(np.linalg.norm(a), np.linalg.norm(b)) < 26:
                continue
            d = a / np.linalg.norm(a) + b / np.linalg.norm(b)
            x, y = c + 9 * d
            y = size - y
            for r, value in [(3, 1), (2, 2), (0.7, 3)]:
                draw.ellipse((x - r, y - r, x + r, y + r), fill=value)
rgb = paint[:, :, :3]
rough, metal, height, emit = paint[:, :, 3:].transpose(2, 0, 1)
ceramic = filled & (metal < 0.2) & (emit == 0)
dist = distance_transform_edt(filled)
if weathered:
    patina = 0.025 * cloud + 0.029 * wash + 0.022 * fleck + 0.019 * grain
    rgb *= 1 + patina[:, :, None]
    rough += 0.035 * wash + 0.02 * grain + 0.021 * cloud
else:
    rough += 0.008 * grain
# Manufactured joint and lip.
rim = ceramic & (dist <= 1.45)
rgb[rim] *= 0.60
rough[rim] = 0.69
height[rim] = 0.18
lip = ceramic & (dist > 1.45) & (dist <= 2.35)
rgb[lip] *= 1.12
height[lip] = 0.63
if weathered:
    dirt = np.exp(-dist / 6) * np.clip(0.18 + 0.08 * fleck + 0.08 * wash, 0, 0.48)
    rgb[ceramic] *= 1 - dirt[ceramic, None]
    chips = ceramic & (dist < 6) & (fleck + 0.48 * grain + 0.4 * wash > 2.32)
    rgb[chips] = [103, 91, 77]
    height[chips] = 0.34
    metal[chips] = 0.62
    rough[chips] = 0.56
    steel = filled & (metal > 0.4)
    rgb[steel & (dist < 2) & (fleck > 0.4)] *= 1.05
bolts = np.asarray(bolts)
for i, c, h in [
    (1, [73, 60, 46], 0.18),
    (2, [183, 161, 130], 0.44),
    (3, [61, 53, 48], 0.23),
]:
    mask = (bolts == i) & ceramic
    rgb[mask] = c
    height[mask] = h
    metal[mask] = 0.54
height += 0.005 * grain + 0.006 * fleck
paint[~filled] = 0
# Dilate into the atlas gutters for bilinear filtering.
d, idx = distance_transform_edt(~filled, return_indices=True)
edge = (d <= padding) & ~filled
paint[edge] = paint[idx[0][edge], idx[1][edge]]
print("painted", filled.sum(), flush=True)

mat = bpy.data.materials["Ceramic"].copy()
mat.name = f"Akizuki | {mounts} • ivory and steel"
tree = mat.node_tree
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
normal = shader.inputs["Normal"].links[0].from_node
source = normal.inputs["Color"].links[0].from_node
normal.location = (-560, -630)
source.location = (-920, -630)
shader.location = (100, 330)
next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").location = (520, 330)


def node(kind, x, y):
    n = tree.nodes.new("ShaderNode" + kind)
    n.location = (x, y)
    return n


link = tree.links.new
uv = node("UVMap", -1430, 330)
uv.uv_map = finish


def texture(name, values, y):
    path = folder / (name + ".png")
    Image.fromarray(np.rint(values.clip(0, 255)).astype(np.uint8)).save(path)
    tex = node("TexImage", -1120, y)
    tex.image = bpy.data.images.load(str(path))
    if name != "albedo":
        tex.image.colorspace_settings.name = "Non-Color"
    tex.image.pack()
    tex.extension = "EXTEND"
    link(uv.outputs[0], tex.inputs["Vector"])
    return tex.outputs[0]


link(texture("albedo", rgb, 650), shader.inputs["Base Color"])
split = node("SeparateColor", -710, 300)
link(
    texture("height_roughness_metallic", paint[:, :, [5, 3, 4]] * 255, 300),
    split.inputs[0],
)
link(split.outputs[1], shader.inputs["Roughness"])
link(split.outputs[2], shader.inputs["Metallic"])
bump = node("Bump", -230, -280)
bump.inputs["Distance"].default_value = 0.065
bump.inputs["Strength"].default_value = 0.62
link(split.outputs[0], bump.inputs["Height"])
link(normal.outputs[0], bump.inputs["Normal"])
link(bump.outputs[0], shader.inputs["Normal"])
glow = node("Math", -490, -95)
glow.operation = "MULTIPLY"
glow.inputs[1].default_value = 4.2
link(texture("amber", emit * 255, -70), glow.inputs[0])
shader.inputs["Emission Color"].default_value = (1, 0.26, 0.009, 1)
link(glow.outputs[0], shader.inputs["Emission Strength"])
for m in meshes:
    m.materials.clear()
    m.materials.append(mat)
    m.update()
scene.camera = scene.objects["Dorsal pair" if battery else "Turret B"]
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / f"akizuki_{variant}.blend"), compress=True
)

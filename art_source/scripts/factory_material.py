"""Akizuki paint atlas packing and packed Blender material setup."""

from collections import defaultdict

import bpy
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt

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


def pack_charts(meshes, size, padding, armor_scale=3.6):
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
                xy *= armor_scale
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
    return maps


def apply_finish(meshes, folder, finish, name, paint, filled, padding):
    rgb = paint[:, :, :3]
    emit = paint[:, :, 6]
    paint[~filled] = 0
    # Dilate into the atlas gutters for bilinear filtering.
    d, idx = distance_transform_edt(~filled, return_indices=True)
    edge = (d <= padding) & ~filled
    paint[edge] = paint[idx[0][edge], idx[1][edge]]
    print("painted", filled.sum(), flush=True)

    mat = bpy.data.materials["Ceramic"].copy()
    mat.name = name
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

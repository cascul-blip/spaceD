"""Build the CV-02 Inazuma (85 m trimaran missile corvette) Blender model and review renders.

Run from the repository root:
    blender -b --python-exit-code 1 -P art_source/scripts/build_inazuma.py

Optional flags:
    --no-render              Build and save inazuma.blend without rendering PNGs
    --only=Cam1,Cam2         Render only the named cameras

Produces:
    - art_source/inazuma.blend (with packed orthographic references)
    - docs/models/inazuma/blockout-{overview,port,plan,ventral,bow,stern,drives}.png
    - docs/models/inazuma/assembly-pod.png
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT / "art_source" / "inazuma.blend"
DOCS_OUT = ROOT / "docs" / "models" / "inazuma"
DOCS_OUT.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Scene reset & helpers
# ---------------------------------------------------------------------------

def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def make_collection(name: str, parent=None) -> bpy.types.Collection:
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_bevel(obj: bpy.types.Object, width: float = 0.2, segments: int = 1, angle_deg: float = 30.0) -> None:
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    mod.use_clamp_overlap = True


# ---------------------------------------------------------------------------
# Materials (Hoshi no Tami palette matching Hotaru & Kagerō)
# ---------------------------------------------------------------------------

def make_material(
    name: str,
    color: tuple[float, float, float],
    roughness: float = 0.55,
    metallic: float = 0.05,
    emission: tuple[float, float, float] | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def create_materials() -> dict[str, bpy.types.Material]:
    return {
        "chalk": make_material("Chalk", (0.76, 0.70, 0.61), roughness=0.58, metallic=0.04),
        "warm_grey": make_material("Warm grey", (0.56, 0.52, 0.46), roughness=0.60, metallic=0.08),
        "slate": make_material("Slate", (0.14, 0.17, 0.22), roughness=0.52, metallic=0.25),
        "graphite": make_material("Graphite", (0.09, 0.11, 0.14), roughness=0.42, metallic=0.45),
        "oxide": make_material("Oxide", (0.52, 0.10, 0.07), roughness=0.55, metallic=0.05),
        "insignia": make_material("Insignia", (0.82, 0.58, 0.12), roughness=0.35, metallic=0.45),
        "amber": make_material(
            "Work lamp",
            (0.85, 0.46, 0.08),
            roughness=0.25,
            metallic=0.0,
            emission=(1.0, 0.58, 0.12),
            emission_strength=3.2,
        ),
        "cyan": make_material(
            "Ion core",
            (0.18, 0.85, 1.0),
            roughness=0.2,
            metallic=0.0,
            emission=(0.25, 0.90, 1.0),
            emission_strength=5.5,
        ),
    }


def assign_mat(obj: bpy.types.Object, mat: bpy.types.Material) -> bpy.types.Object:
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------------------
# Procedural mesh primitives (bmesh)
# ---------------------------------------------------------------------------

def create_mesh_obj(name: str, bm: bmesh.types.BMesh, col: bpy.types.Collection, mat: bpy.types.Material) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    assign_mat(obj, mat)
    return obj


def make_box(
    name: str,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel: float = 0.16,
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    cx, cy, cz = center
    for v in bm.verts:
        v.co.x = v.co.x * sx + cx
        v.co.y = v.co.y * sy + cy
        v.co.z = v.co.z * sz + cz
    obj = create_mesh_obj(name, bm, col, mat)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=1)
    return obj


def make_loft(
    name: str,
    sections: list[list[tuple[float, float, float]]],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel: float = 0.18,
    cap_ends: bool = True,
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = [[bm.verts.new(pt) for pt in ring] for ring in sections]
    n = len(rings[0])
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_ends:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    obj = create_mesh_obj(name, bm, col, mat)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=1)
    return obj


def make_cylinder_y(
    name: str,
    x: float,
    z: float,
    y0: float,
    y1: float,
    r0: float,
    r1: float,
    sides: int,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    hollow: float = 0.0,
) -> bpy.types.Object:
    bm = bmesh.new()
    ring0, ring1 = [], []
    for i in range(sides):
        a = 2.0 * math.pi * i / sides + math.pi / sides
        ca, sa = math.cos(a), math.sin(a)
        ring0.append(bm.verts.new((x + r0 * ca, y0, z + r0 * sa)))
        ring1.append(bm.verts.new((x + r1 * ca, y1, z + r1 * sa)))
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    bm.faces.new(list(reversed(ring0)))
    if hollow > 0.0:
        inner1, inner_back = [], []
        bore_depth = min(2.4, abs(y1 - y0) * 0.5)
        yb = y1 - bore_depth if y1 > y0 else y1 + bore_depth
        for i in range(sides):
            a = 2.0 * math.pi * i / sides + math.pi / sides
            ca, sa = math.cos(a), math.sin(a)
            inner1.append(bm.verts.new((x + hollow * ca, y1, z + hollow * sa)))
            inner_back.append(bm.verts.new((x + hollow * ca, yb, z + hollow * sa)))
        for i in range(sides):
            j = (i + 1) % sides
            bm.faces.new((ring1[i], ring1[j], inner1[j], inner1[i]))
            bm.faces.new((inner1[i], inner1[j], inner_back[j], inner_back[i]))
        bm.faces.new(inner_back)
    else:
        bm.faces.new(ring1)
    return create_mesh_obj(name, bm, col, mat)


def make_rod(
    name: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    r0: float,
    r1: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    sides: int = 8,
) -> bpy.types.Object:
    v0, v1 = Vector(p0), Vector(p1)
    axis = v1 - v0
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=sides,
        radius1=r0,
        radius2=r1,
        depth=axis.length,
    )
    rot = axis.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation((v0 + v1) * 0.5) @ rot, verts=bm.verts)
    return create_mesh_obj(name, bm, col, mat)


def make_star_mesh(
    name: str,
    outer_r: float,
    inner_r: float,
    thickness: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    bm = bmesh.new()
    pts = []
    for i in range(10):
        ang = math.radians(90.0 + i * 36.0)
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    r0 = [bm.verts.new((-thickness * 0.5, y, z)) for y, z in pts]
    r1 = [bm.verts.new((thickness * 0.5, y, z)) for y, z in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(r0)))
    bm.faces.new(r1)
    return create_mesh_obj(name, bm, col, mat)


def hex_ring(cx: float, y: float, cz: float, rx: float, rz: float) -> list[tuple[float, float, float]]:
    """Flat-top/bottom regular hexagon ring in X-Z plane (6 vertices)."""
    pts = []
    for i in range(6):
        ang = math.radians(i * 60.0)
        pts.append((cx + rx * math.cos(ang), y, cz + rz * math.sin(ang)))
    return pts


def oct_ring(cx: float, y: float, cz: float, hw: float, hh: float, ch: float) -> list[tuple[float, float, float]]:
    return [
        (cx - hw + ch, y, cz - hh),
        (cx + hw - ch, y, cz - hh),
        (cx + hw, y, cz - hh + ch),
        (cx + hw, y, cz + hh - ch),
        (cx + hw - ch, y, cz + hh),
        (cx - hw + ch, y, cz + hh),
        (cx - hw, y, cz + hh - ch),
        (cx - hw, y, cz - hh + ch),
    ]


# ---------------------------------------------------------------------------
# Central hull surface helper (for flush flank markings)
# ---------------------------------------------------------------------------

# (y, hw_top, hw_mid, hw_bot, z_bot, z_mid, z_top)
CENTRAL_STATIONS = [
    (-22.0, 4.4, 5.4, 4.4, 5.2, 8.4, 11.6),
    (-10.0, 4.8, 6.0, 4.8, 5.0, 8.5, 11.9),
    (10.0,  4.5, 5.7, 4.5, 5.2, 8.5, 11.8),
    (26.0,  3.2, 4.2, 3.0, 6.0, 8.5, 11.0),
    (35.5,  1.9, 2.7, 1.8, 6.8, 8.5, 10.1),
    (42.5,  0.75, 1.1, 0.7, 7.7, 8.5, 9.2),
]


def _central_x_at(y: float, z: float) -> float:
    for s0, s1 in zip(CENTRAL_STATIONS[:-1], CENTRAL_STATIONS[1:]):
        if s0[0] <= y <= s1[0]:
            ty = (y - s0[0]) / (s1[0] - s0[0])
            xot = s0[1] + ty * (s1[1] - s0[1])
            xom = s0[2] + ty * (s1[2] - s0[2])
            xob = s0[3] + ty * (s1[3] - s0[3])
            zb = s0[4] + ty * (s1[4] - s0[4])
            zm = s0[5] + ty * (s1[5] - s0[5])
            zt = s0[6] + ty * (s1[6] - s0[6])
            if z >= zm:
                tz = max(0.0, min(1.0, (z - zm) / max(0.01, zt - zm)))
                return xom + tz * (xot - xom)
            tz = max(0.0, min(1.0, (z - zb) / max(0.01, zm - zb)))
            return xob + tz * (xom - xob)
    return 5.0


# ---------------------------------------------------------------------------
# 1. Central hull & sculpted ventral keel (Y in [-22, +42.5])
# ---------------------------------------------------------------------------

def build_central_hull(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Dark inner structural core tucked cleanly inside the ivory carapace (visible only in seam gaps)
    core_secs = []
    for y, hw_t, hw_m, hw_b, zb, zm, zt in (
        (-21.6, 4.4, 5.4, 4.4, 5.2, 8.4, 11.6),
        (-10.0, 4.8, 6.0, 4.8, 5.0, 8.5, 11.9),
        (10.0,  4.5, 5.7, 4.5, 5.2, 8.5, 11.8),
        (26.0,  3.2, 4.2, 3.0, 6.0, 8.5, 11.0),
        (35.0,  1.9, 2.7, 1.8, 6.8, 8.5, 10.1),
    ):
        core_secs.append(oct_ring(0.0, y, 0.5 * (zb + zt), max(0.8, hw_t - 0.55), max(0.5, 0.5 * (zt - zb) - 0.55), 0.7))
    make_loft("Central_Core", core_secs, col, mats["slate"], bevel=0.10)

    # Segmented beveled ivory central hull carapace (4 sections with crisp dark panel seam gaps!)
    seg_ranges = [
        ("Aft",    [CENTRAL_STATIONS[0], CENTRAL_STATIONS[1]]),
        ("Mid",    [(-9.8, 4.8, 6.0, 4.8, 5.0, 8.5, 11.9), (9.8, 4.5, 5.7, 4.5, 5.2, 8.5, 11.8)]),
        ("Fwd",    [(10.05, 4.5, 5.7, 4.5, 5.2, 8.5, 11.8), CENTRAL_STATIONS[3], (35.3, 1.92, 2.72, 1.82, 6.78, 8.5, 10.12)]),
        ("Nose",   [CENTRAL_STATIONS[4], CENTRAL_STATIONS[5]]),
    ]
    for tag, st_list in seg_ranges:
        rings = []
        for y, xot, xom, xob, zb, zm, zt in st_list:
            rings.append([
                (-xob, y, zb),
                (xob,  y, zb),
                (xom,  y, zm),
                (xot,  y, zt),
                (-xot, y, zt),
                (-xom, y, zm),
            ])
        make_loft(f"Central_Hull_{tag}", rings, col, mats["chalk"], bevel=0.18)

    # Wrap-around recessed V-shaped bow sensor visor, overhanging brow & projecting chin prow (bow-study / port-study detail)
    brow_rings = [
        [(-2.55, 33.4, 9.45), (2.55, 33.4, 9.45), (2.05, 33.4, 10.22), (-2.05, 33.4, 10.22)],
        [(-1.85, 38.8, 9.25), (1.85, 38.8, 9.25), (1.35, 38.8, 9.75), (-1.35, 38.8, 9.75)],
    ]
    make_loft("Nose_UpperBrow", brow_rings, col, mats["chalk"], bevel=0.06)
    visor_rings = [
        [(-2.68, 33.4, 8.80), (2.68, 33.4, 8.80), (2.48, 33.4, 9.42), (-2.48, 33.4, 9.42)],
        [(-1.92, 38.9, 8.72), (1.92, 38.9, 8.72), (1.74, 38.9, 9.24), (-1.74, 38.9, 9.24)],
    ]
    make_loft("Nose_Visor_Recess", visor_rings, col, mats["graphite"], bevel=0.03)
    # Segmented amber visor lights across front prow & cheeks
    make_box("Nose_Visor_FrontLamp", (0.0, 38.98, 8.96), (2.40, 0.22, 0.24), col, mats["amber"], bevel=0.02)
    for mx in (-0.75, 0.0, 0.75):
        make_box(f"Nose_Visor_Mullion_{mx:+.2f}", (mx, 39.04, 8.96), (0.14, 0.20, 0.36), col, mats["graphite"], bevel=0.01)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(f"Nose_Viewport_Glow_{side}", (sgn * 2.34, 35.8, 9.06), (0.24, 3.6, 0.22), col, mats["amber"], bevel=0.02)

    # Projecting lower bow chin prow & dark chin sensor slit at bow tip (Y = +42.4)
    make_box("Nose_Chin_Skid", (0.0, 39.2, 7.65), (1.65, 5.8, 0.55), col, mats["slate"], bevel=0.06)
    make_box("Nose_Sensor_Frame", (0.0, 42.25, 8.40), (1.35, 0.65, 0.65), col, mats["graphite"], bevel=0.04)
    make_box("Nose_Sensor_Lamp", (0.0, 42.48, 8.40), (0.95, 0.30, 0.36), col, mats["amber"], bevel=0.03)

    # Recessed dark lower-mid mechanical flank galleries with bulkhead ribs, conduits & framed amber window strips
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(f"Central_Flank_Gallery_{side}", (sgn * 5.25, -3.0, 6.4), (1.1, 26.5, 2.3), col, mats["graphite"], bevel=0.08)
        make_box(f"Central_Flank_RailTop_{side}", (sgn * 5.60, -3.0, 7.55), (0.55, 26.8, 0.32), col, mats["slate"], bevel=0.04)
        make_box(f"Central_Flank_RailBot_{side}", (sgn * 5.50, -3.0, 5.25), (0.55, 26.8, 0.32), col, mats["slate"], bevel=0.04)
        for ry in (-15.0, -7.8, -0.5, 6.8, 10.2):
            make_box(f"Central_Flank_Rib_{side}_{ry:+.1f}", (sgn * 5.58, ry, 6.4), (0.52, 0.55, 2.35), col, mats["slate"], bevel=0.04)
        make_rod(f"Central_Flank_Pipe_{side}", (sgn * 5.68, -15.5, 5.85), (sgn * 5.68, 9.8, 5.85), 0.16, 0.16, col, mats["warm_grey"], sides=6)
        for yl, wl in ((-11.5, 2.8), (-4.0, 3.2), (3.5, 2.6), (11.0, 2.2)):
            make_box(f"Central_Flank_LightFrame_{side}_{yl:+.0f}", (sgn * 5.82, yl, 6.75), (0.35, wl + 0.35, 0.58), col, mats["slate"], bevel=0.03)
            make_box(f"Central_Flank_Light_{side}_{yl:+.0f}", (sgn * 5.92, yl, 6.75), (0.28, wl, 0.34), col, mats["amber"], bevel=0.02)

    # Tapered recessed dorsal centerline sensor fairing ahead of bridge (dorsal-study detail)
    make_box("Bow_Dorsal_TipSensor", (0.0, 35.8, 10.12), (0.85, 2.0, 0.38), col, mats["slate"], bevel=0.05)
    make_box("Bow_Dorsal_Sensor", (0.0, 29.8, 10.75), (1.15, 4.0, 0.44), col, mats["slate"], bevel=0.05)
    fairing_rings = [
        [(-1.35, 6.5, 11.75), (1.35, 6.5, 11.75), (1.05, 6.5, 12.22), (-1.05, 6.5, 12.22)],
        [(-1.15, 14.0, 11.55), (1.15, 14.0, 11.55), (0.85, 14.0, 12.02), (-0.85, 14.0, 12.02)],
        [(-0.65, 20.5, 11.20), (0.65, 20.5, 11.20), (0.45, 20.5, 11.58), (-0.45, 20.5, 11.58)],
    ]
    make_loft("Mid_Dorsal_Fairing", fairing_rings, col, mats["slate"], bevel=0.06)
    make_box("Mid_Dorsal_FairingCore", (0.0, 12.5, 12.05), (0.85, 8.0, 0.28), col, mats["graphite"], bevel=0.03)
    for sgn in (-1.0, 1.0):
        make_box(f"Mid_Dorsal_DeckLamp_{sgn:+.0f}", (sgn * 4.2, 6.5, 11.65), (0.40, 2.0, 0.22), col, mats["amber"], bevel=0.02)

    # Tapered recessed 5-bay X-braced ventral keel trench (clear below hull floor across ALL 5 bays!)
    trench_rings = [
        [(-2.55, -16.5, 4.92), (2.55, -16.5, 4.92), (2.75, -16.5, 5.55), (-2.75, -16.5, 5.55)],
        [(-2.50,  10.0, 5.02), (2.50,  10.0, 5.02), (2.70,  10.0, 5.65), (-2.70,  10.0, 5.65)],
        [(-1.25,  26.8, 5.88), (1.25,  26.8, 5.88), (1.45,  26.8, 6.40), (-1.45,  26.8, 6.40)],
    ]
    make_loft("Ventral_Keel_Trench", trench_rings, col, mats["graphite"], bevel=0.05)
    # Transverse ribs & 5 tapered X-braced bays matching ventral-study.png!
    ventral_bays = [
        (-4.5,  1.2, 2.25, 2.25, 4.88, 4.90),
        ( 1.8,  7.5, 2.25, 2.20, 4.90, 4.96),
        ( 8.1, 13.8, 2.15, 1.90, 4.98, 5.22),
        (14.4, 20.0, 1.85, 1.55, 5.25, 5.52),
        (20.6, 26.0, 1.50, 1.15, 5.55, 5.82),
    ]
    for yb, hw_r, zr in ((-16.2, 2.75, 4.86), (-5.0, 2.70, 4.88), (1.5, 2.65, 4.90), (7.8, 2.60, 4.96), (14.1, 2.30, 5.23), (20.3, 1.90, 5.53), (26.4, 1.45, 5.84)):
        make_box(f"Ventral_Rib_{yb:+.1f}", (0.0, yb, zr), (hw_r * 2.0, 0.78, 0.34), col, mats["slate"], bevel=0.04)
    for y0, y1, hw0, hw1, z0, z1 in ventral_bays:
        make_rod(f"Ventral_X_A_{y0:+.1f}", (-hw0, y0, z0), (hw1, y1, z1), 0.22, 0.20, col, mats["warm_grey"], sides=6)
        make_rod(f"Ventral_X_B_{y0:+.1f}", (hw0, y0, z0), (-hw1, y1, z1), 0.22, 0.20, col, mats["warm_grey"], sides=6)
    # Flush aft recessed mechanical equipment bay (Y = -16.0 to -5.4)
    make_box("Ventral_AftBay_Frame", (0.0, -10.7, 4.86), (4.0, 9.2, 0.32), col, mats["slate"], bevel=0.05)
    make_box("Ventral_AftBay_Hatch", (0.0, -10.7, 4.80), (2.9, 7.4, 0.28), col, mats["warm_grey"], bevel=0.04)


# ---------------------------------------------------------------------------
# 2. Structural open-truss cross-pylons with true X-bracing (Port & Starboard)
# ---------------------------------------------------------------------------

def build_pylons_side(side: str, sgn: float, col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    """Build Fwd/Aft lower triangular gull-wing trusses and Mid rising upper truss seated cleanly into inner vertical sidewalls."""

    # 1. FORWARD & REAR BRACES: Lower triangular gull-wing trusses
    #    Connect bottom-inner corner of octagonal missile pod to bottom & lower-center of central hull,
    #    dipping to a lower knee vertex (kept above pod bottom Z=2.60) with internal V-web beams & curved conduit hoses.
    lower_pylons = [
        # (tag, y_in, y_out, wy, x_in_top, x_in_bot)
        ("Fwd",  16.5,  14.2, 2.8, 4.6, 3.9),
        ("Aft", -16.8, -14.8, 3.6, 5.1, 4.4),
    ]
    for tag, yi, yo, wy, xit_mag, xib_mag in lower_pylons:
        x_in_top = sgn * xit_mag
        x_in_bot = sgn * xib_mag
        x_knee = sgn * 8.1
        x_out = sgn * 11.4

        z_in_top = 6.9
        z_in_bot = 5.35
        z_knee = 3.15
        z_out_top = 4.7
        z_out_bot = 3.9

        y_knee = 0.52 * yi + 0.48 * yo

        # Paired fore/aft outer-frame chords forming the triangular silhouette
        for rail, dy in (("F", wy * 0.34), ("A", -wy * 0.34)):
            make_rod(f"Pylon_{tag}_UpChord_{rail}_{side}", (x_out, yo + dy, z_out_top), (x_in_top, yi + dy, z_in_top), 0.44, 0.46, col, mats["slate"], sides=6)
            make_rod(f"Pylon_{tag}_LowOut_{rail}_{side}", (x_out, yo + dy, z_out_bot), (x_knee, y_knee + dy, z_knee), 0.44, 0.40, col, mats["slate"], sides=6)
            make_rod(f"Pylon_{tag}_LowIn_{rail}_{side}", (x_knee, y_knee + dy, z_knee), (x_in_bot, yi + dy, z_in_bot), 0.40, 0.44, col, mats["slate"], sides=6)

        # Internal support beams inside the triangle (V-web from knee up to upper chord + inner brace)
        p_u1 = (
            x_out + 0.34 * (x_in_top - x_out),
            yo + 0.34 * (yi - yo),
            z_out_top + 0.34 * (z_in_top - z_out_top),
        )
        p_u2 = (
            x_out + 0.68 * (x_in_top - x_out),
            yo + 0.68 * (yi - yo),
            z_out_top + 0.68 * (z_in_top - z_out_top),
        )
        p_knee = (x_knee, y_knee, z_knee + 0.15)
        make_rod(f"Pylon_{tag}_TriWeb1_{side}", p_knee, p_u1, 0.32, 0.30, col, mats["graphite"], sides=6)
        make_rod(f"Pylon_{tag}_TriWeb2_{side}", p_knee, p_u2, 0.32, 0.30, col, mats["graphite"], sides=6)
        make_rod(f"Pylon_{tag}_TriWeb3_{side}", p_u2, (x_in_bot, yi, z_in_bot + 0.15), 0.28, 0.28, col, mats["graphite"], sides=6)

        # Planform cross-bracing between fore/aft rails (visible in dorsal/ventral views)
        make_rod(f"Pylon_{tag}_PlanX1_{side}", (x_in_top, yi + wy * 0.32, z_in_top - 0.1), (x_out, yo - wy * 0.32, z_out_top - 0.1), 0.26, 0.26, col, mats["warm_grey"], sides=6)
        make_rod(f"Pylon_{tag}_PlanX2_{side}", (x_in_top, yi - wy * 0.32, z_in_top - 0.1), (x_out, yo + wy * 0.32, z_out_top - 0.1), 0.26, 0.26, col, mats["warm_grey"], sides=6)

        # Knee cross-tie, gusset block & visible curved U-shaped hanging conduit hoses inside inner lower bay
        make_rod(f"Pylon_{tag}_KneeTie_{side}", (x_knee, y_knee - wy * 0.36, z_knee), (x_knee, y_knee + wy * 0.36, z_knee), 0.38, 0.38, col, mats["graphite"], sides=6)
        make_box(f"Pylon_{tag}_KneeGusset_{side}", (x_knee, y_knee, z_knee + 0.14), (1.0, wy * 0.82, 0.58), col, mats["slate"], bevel=0.05)
        for h_idx, h_off in enumerate((0.0, 0.48)):
            pts = [
                (x_in_top + sgn * (0.9 + h_off), yi, z_in_top - 0.85),
                (x_in_top + sgn * (1.55 + h_off), yi, z_in_bot - 0.55 - h_off * 0.25),
                (x_in_bot + sgn * (2.25 + h_off), yi, z_in_bot - 0.65 - h_off * 0.20),
                (x_in_top + sgn * (2.45 + h_off), yi, z_in_top - 1.25),
            ]
            for seg_i in range(len(pts) - 1):
                make_rod(f"Pylon_{tag}_Hose{h_idx}_{seg_i}_{side}", pts[seg_i], pts[seg_i + 1], 0.17, 0.17, col, mats["graphite"], sides=6)

        # Compact sidewall-seated collars kept strictly clear of flat ventral hull/pod decks!
        make_box(f"Pylon_{tag}_Root_{side}", (x_in_top + sgn * 0.35, yi, 6.35), (0.65, wy + 0.25, 1.35), col, mats["slate"], bevel=0.06)
        make_box(f"Pylon_{tag}_PodMount_{side}", (x_out - sgn * 0.35, yo, 4.55), (0.65, wy + 0.25, 1.10), col, mats["slate"], bevel=0.06)
        # Amber marker strip on outer lower chord
        lx = 0.55 * x_out + 0.45 * x_knee
        ly = 0.55 * yo + 0.45 * y_knee
        lz = 0.55 * z_out_bot + 0.45 * z_knee
        make_box(f"Pylon_{tag}_Lamp_{side}", (lx, ly + (wy * 0.38 if tag == "Fwd" else -wy * 0.38), lz), (1.1, 0.22, 0.24), col, mats["amber"], bevel=0.02)

    # 2. MIDDLE BRACE: Wide upper converging truss seated strictly into inner vertical sidewalls
    yi, yo, wy = -4.5, -4.5, 5.4
    x_in_bot = sgn * 5.4
    x_in_top = sgn * 5.0
    x_out = sgn * 10.9
    z_in_bot = 6.9
    z_in_top = 10.4
    z_out_bot = 8.9
    z_out_top = 9.7

    for rail, dy in (("F", wy * 0.36), ("A", -wy * 0.36)):
        make_rod(f"Pylon_Mid_LowRise_{rail}_{side}", (x_in_bot, yi + dy, z_in_bot), (x_out, yo + dy, z_out_bot), 0.48, 0.44, col, mats["slate"], sides=6)
        make_rod(f"Pylon_Mid_UpChord_{rail}_{side}", (x_in_top, yi + dy, z_in_top), (x_out, yo + dy, z_out_top), 0.46, 0.42, col, mats["slate"], sides=6)

    def _lerp3(a: tuple[float, float, float], b: tuple[float, float, float], t: float) -> tuple[float, float, float]:
        return (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2]))

    m_lo_0 = (x_in_bot, yi, z_in_bot)
    m_lo_1 = (x_out, yo, z_out_bot)
    m_hi_0 = (x_in_top, yi, z_in_top)
    m_hi_1 = (x_out, yo, z_out_top)
    make_rod(f"Pylon_Mid_Web1_{side}", _lerp3(m_lo_0, m_lo_1, 0.28), _lerp3(m_hi_0, m_hi_1, 0.56), 0.30, 0.30, col, mats["graphite"], sides=6)
    make_rod(f"Pylon_Mid_Web2_{side}", _lerp3(m_hi_0, m_hi_1, 0.24), _lerp3(m_lo_0, m_lo_1, 0.58), 0.30, 0.30, col, mats["graphite"], sides=6)

    # Wide planform X-bracing (visible from Dorsal & Ventral views)
    make_rod(f"Pylon_Mid_PlanTopX1_{side}", (x_in_top, yi + wy * 0.34, z_in_top - 0.15), (x_out, yo - wy * 0.34, z_out_top - 0.15), 0.30, 0.30, col, mats["warm_grey"], sides=6)
    make_rod(f"Pylon_Mid_PlanTopX2_{side}", (x_in_top, yi - wy * 0.34, z_in_top - 0.15), (x_out, yo + wy * 0.34, z_out_top - 0.15), 0.30, 0.30, col, mats["warm_grey"], sides=6)
    make_rod(f"Pylon_Mid_PlanBotX1_{side}", (x_in_bot, yi + wy * 0.34, z_in_bot + 0.15), (x_out, yo - wy * 0.34, z_out_bot + 0.15), 0.28, 0.28, col, mats["graphite"], sides=6)
    make_rod(f"Pylon_Mid_PlanBotX2_{side}", (x_in_bot, yi - wy * 0.34, z_in_bot + 0.15), (x_out, yo + wy * 0.34, z_out_bot + 0.15), 0.28, 0.28, col, mats["graphite"], sides=6)

    # Mid mounting collars tucked cleanly into vertical sidewalls (no dorsal deck overlap!)
    make_box(f"Pylon_Mid_Root_{side}", (x_in_bot, yi, 0.5 * (z_in_top + z_in_bot)), (0.95, wy + 0.4, (z_in_top - z_in_bot) + 0.35), col, mats["slate"], bevel=0.08)
    make_box(f"Pylon_Mid_PodMount_{side}", (x_out - sgn * 0.15, yo, 0.5 * (z_out_top + z_out_bot)), (0.95, wy + 0.4, 1.5), col, mats["slate"], bevel=0.08)
    make_box(f"Pylon_Mid_Lamp_{side}", (0.5 * (x_in_bot + x_out), yi + wy * 0.38, 0.5 * (z_in_bot + z_out_bot)), (1.2, 0.24, 0.26), col, mats["amber"], bevel=0.02)


# ---------------------------------------------------------------------------
# 3. Massive outboard hexagonal 19-tube missile pods (Port & Starboard)
# ---------------------------------------------------------------------------

def build_missile_pod_side(side: str, sgn: float, col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    """Build one 8-sided chamfered octagonal outboard missile pod at Z=7.0 with flat vertical sidewalls and inset octagonal thruster collar."""
    px = sgn * 15.2
    pz = 7.0
    hw, hh, ch = 4.60, 4.35, 1.65

    # 1. Chamfered octagonal ivory armor sleeves (tight 0.10 m panel seams so they read as stepped armor plates, not Lego blocks)
    pod_segs = [
        ("Fwd", ((21.2, 0.94), (19.6, 1.0), (5.05, 1.0))),
        ("Mid", ((4.95, 1.0), (-15.05, 1.0))),
        ("Aft", ((-15.15, 1.0), (-34.8, 1.0), (-36.0, 0.96))),
    ]
    for tag, y_scales in pod_segs:
        rings = [oct_ring(px, y, pz, hw * s, hh * s, ch * s) for y, s in y_scales]
        make_loft(f"Pod_Armor_{tag}_{side}", rings, col, mats["chalk"], bevel=0.16)

    # Dark inner pod structural core visible through tight seams
    core_rings = [oct_ring(px, 19.5, pz, hw * 0.91, hh * 0.91, ch * 0.91), oct_ring(px, -35.0, pz, hw * 0.91, hh * 0.91, ch * 0.91)]
    make_loft(f"Pod_Core_{side}", core_rings, col, mats["slate"], bevel=0.10)

    # 2. Front stepped octagonal launcher bezel collar & deep dark launch bulkhead (Y = +21.55)
    bm = bmesh.new()
    o_front = [bm.verts.new(p) for p in oct_ring(px, 21.55, pz, hw * 0.93, hh * 0.93, ch * 0.93)]
    o_back  = [bm.verts.new(p) for p in oct_ring(px, 19.7,  pz, hw * 0.99, hh * 0.99, ch * 0.99)]
    i_front = [bm.verts.new(p) for p in oct_ring(px, 21.55, pz, hw * 0.80, hh * 0.80, ch * 0.80)]
    i_back  = [bm.verts.new(p) for p in oct_ring(px, 19.7,  pz, hw * 0.80, hh * 0.80, ch * 0.80)]
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((o_back[i], o_back[j], o_front[j], o_front[i]))
        bm.faces.new((o_front[i], o_front[j], i_front[j], i_front[i]))
        bm.faces.new((i_front[i], i_front[j], i_back[j], i_back[i]))
        bm.faces.new((i_back[i], i_back[j], o_back[j], o_back[i]))
    bezel = create_mesh_obj(f"Pod_FrontBezel_{side}", bm, col, mats["chalk"])
    add_bevel(bezel, width=0.10, segments=1)

    back_rings = [oct_ring(px, 18.6, pz, hw * 0.82, hh * 0.82, ch * 0.82), oct_ring(px, 19.5, pz, hw * 0.82, hh * 0.82, ch * 0.82)]
    make_loft(f"Pod_LauncherBack_{side}", back_rings, col, mats["graphite"], bevel=0.04)

    # 3. 35-TUBE OCTAGONAL HONEYCOMB MISSILE LAUNCHER CLUSTER (4-5-6-5-6-5-4, 70 tubes total)
    #    Close-packed to fill the 8-sided chamfered octagonal aperture wall-to-wall while leaving pockets for flanking side sensors.
    pitch = 1.11
    r_outer = 0.515
    iw, ih, ich = hw * 0.80, hh * 0.80, ch * 0.80
    margin = 0.06
    tube_coords = []
    for row in range(-4, 5):
        dz = row * pitch * math.sqrt(3.0) * 0.5
        for col_i in range(-4, 5):
            dx = (col_i + (0.5 if (row % 2) else 0.0)) * pitch
            if abs(dx) + r_outer > iw - margin:
                continue
            if abs(dz) + r_outer > ih - margin:
                continue
            if abs(dx) + abs(dz) + r_outer * math.sqrt(2.0) > (iw + ih - ich) - margin * math.sqrt(2.0):
                continue
            if abs(dx) + r_outer > 3.36 and abs(dz) - r_outer < 0.70:
                continue
            tube_coords.append((dx, dz))
    for idx, (dx, dz) in enumerate(tube_coords):
        tx, tz = px + dx, pz + dz
        make_cylinder_y(
            f"Missile_Tube_{side}_{idx:02d}",
            tx,
            tz,
            18.9,
            21.38,
            r_outer,
            r_outer - 0.02,
            12,
            col,
            mats["slate"],
            hollow=0.37,
        )
        make_cylinder_y(
            f"Missile_Tip_{side}_{idx:02d}",
            tx,
            tz,
            19.8,
            20.95,
            0.22,
            0.08,
            8,
            col,
            mats["amber"],
        )

    # Flanking vertical dark sensor/status strips tucked into the mid-row side pockets of the octagonal bezel
    for isgn in (-1.0, 1.0):
        make_box(f"Pod_FrontSensor_{side}_{isgn:+.0f}", (px + isgn * 3.46, 20.95, pz), (0.32, 0.70, 1.35), col, mats["slate"], bevel=0.03)
        for lz in (-0.34, 0.34):
            make_box(f"Pod_FrontSensorLamp_{side}_{isgn:+.0f}_{lz:+.1f}", (px + isgn * 3.46, 21.32, pz + lz), (0.16, 0.14, 0.28), col, mats["amber"], bevel=0.02)

    # 4. Continuous flush-inset mechanical side trench along the flat vertical outer sidewall (zero floating ears!)
    x_out_wall = px + sgn * hw
    make_box(f"Pod_SideTrench_Back_{side}", (x_out_wall - sgn * 0.06, -7.5, pz - 0.65), (0.28, 49.5, 2.15), col, mats["graphite"], bevel=0.04)
    make_box(f"Pod_SideTrench_RailTop_{side}", (x_out_wall + sgn * 0.04, -7.5, pz + 0.45), (0.20, 50.0, 0.24), col, mats["slate"], bevel=0.02)
    make_box(f"Pod_SideTrench_RailBot_{side}", (x_out_wall + sgn * 0.04, -7.5, pz - 1.75), (0.20, 50.0, 0.24), col, mats["slate"], bevel=0.02)
    for ry in (17.2, 11.2, 5.0, -3.5, -12.0, -15.2, -23.0, -32.0):
        make_box(f"Pod_SideTrench_Rib_{side}_{ry:+.1f}", (x_out_wall + sgn * 0.03, ry, pz - 0.65), (0.22, 0.48, 2.20), col, mats["slate"], bevel=0.02)
    make_rod(f"Pod_SideTrench_Pipe_{side}", (x_out_wall + sgn * 0.04, -31.8, pz - 1.25), (x_out_wall + sgn * 0.04, 16.8, pz - 1.25), 0.13, 0.13, col, mats["warm_grey"], sides=6)
    for yl, wl in ((14.2, 2.0), (-3.5, 3.8), (-23.0, 2.8)):
        make_box(f"Pod_SideLampFrame_{side}_{yl:+.0f}", (x_out_wall + sgn * 0.05, yl, pz - 0.35), (0.20, wl + 0.30, 0.50), col, mats["slate"], bevel=0.02)
        make_box(f"Pod_SideLamp_{side}_{yl:+.0f}", (x_out_wall + sgn * 0.12, yl, pz - 0.35), (0.14, wl, 0.28), col, mats["amber"], bevel=0.02)

    # Inboard flank utility channels facing the central hull
    x_in_wall = px - sgn * hw
    make_box(f"Pod_InboardBay_{side}", (x_in_wall + sgn * 0.06, -3.5, pz - 0.5), (0.26, 26.0, 1.7), col, mats["graphite"], bevel=0.04)
    for iy in (-10.0, 3.0):
        make_box(f"Pod_InboardLamp_{side}_{iy:+.0f}", (x_in_wall - sgn * 0.08, iy, pz - 0.5), (0.14, 2.4, 0.26), col, mats["amber"], bevel=0.02)

    # Dorsal hatches (3 differentiated hatches + conduit spine) & Ventral hatches (2 flush hatches: fwd & aft only, matching ventral-study.png!)
    hz_top = pz + hh - 0.06
    for hy, hw_h, hl_h in ((14.2, 2.0, 3.4), (-2.5, 2.4, 4.4), (-23.5, 2.6, 4.6)):
        make_box(f"Pod_HatchFrame_Top_{side}_{hy:+.0f}", (px, hy, hz_top), (hw_h + 0.45, hl_h + 0.45, 0.28), col, mats["slate"], bevel=0.04)
        make_box(f"Pod_Hatch_Top_{side}_{hy:+.0f}", (px, hy, hz_top + 0.10), (hw_h, hl_h, 0.26), col, mats["warm_grey"], bevel=0.04)
        make_box(f"Pod_HatchInner_Top_{side}_{hy:+.0f}", (px, hy, hz_top + 0.20), (hw_h * 0.56, hl_h * 0.58, 0.14), col, mats["chalk"], bevel=0.02)
    make_box(f"Pod_DorsalSpine_{side}", (px, -12.8, hz_top + 0.06), (0.50, 16.5, 0.22), col, mats["slate"], bevel=0.03)

    hz_bot = pz - hh + 0.04
    for hy, hw_h, hl_h in ((14.2, 2.0, 3.4), (-23.5, 2.6, 4.8)):
        make_box(f"Pod_HatchFrame_Bot_{side}_{hy:+.0f}", (px, hy, hz_bot), (hw_h + 0.55, hl_h + 0.55, 0.24), col, mats["slate"], bevel=0.04)
        make_box(f"Pod_Hatch_Bot_{side}_{hy:+.0f}", (px, hy, hz_bot - 0.05), (hw_h, hl_h, 0.20), col, mats["warm_grey"], bevel=0.04)

    # 5. Aft pod thruster: chamfered white octagonal collar (-34.8..-36.8) + projecting dark ribbed nozzle (-36.6..-40.2) + recessed cyan louvers!
    bm_sh = bmesh.new()
    sh_o0 = [bm_sh.verts.new(p) for p in oct_ring(px, -34.8, pz, hw * 0.99, hh * 0.99, ch * 0.99)]
    sh_o1 = [bm_sh.verts.new(p) for p in oct_ring(px, -36.8, pz, hw * 0.93, hh * 0.93, ch * 0.93)]
    sh_i0 = [bm_sh.verts.new(p) for p in oct_ring(px, -34.8, pz, hw * 0.79, hh * 0.79, ch * 0.79)]
    sh_i1 = [bm_sh.verts.new(p) for p in oct_ring(px, -36.8, pz, hw * 0.77, hh * 0.77, ch * 0.77)]
    for i in range(8):
        j = (i + 1) % 8
        bm_sh.faces.new((sh_o0[i], sh_o0[j], sh_o1[j], sh_o1[i]))
        bm_sh.faces.new((sh_o1[i], sh_o1[j], sh_i1[j], sh_i1[i]))
        bm_sh.faces.new((sh_i1[i], sh_i1[j], sh_i0[j], sh_i0[i]))
        bm_sh.faces.new((sh_i0[i], sh_i0[j], sh_o0[j], sh_o0[i]))
    shroud = create_mesh_obj(f"Pod_AftShroud_{side}", bm_sh, col, mats["chalk"])
    add_bevel(shroud, width=0.10, segments=1)

    # Projecting dark stepped octagonal nozzle body (capped at Y=-39.4, FORWARD of the louvers!)
    noz_rings = [
        oct_ring(px, -36.4, pz, 3.60, 3.45, 1.05),
        oct_ring(px, -38.6, pz, 3.40, 3.25, 1.00),
        oct_ring(px, -39.4, pz, 3.15, 3.00, 0.92),
    ]
    make_loft(f"Pod_Nozzle_{side}", noz_rings, col, mats["graphite"], bevel=0.10)
    # Hollow recessed nozzle lip ring (-39.3..-40.25) framing the glowing cyan louvers cleanly!
    bm_lip = bmesh.new()
    lp_o0 = [bm_lip.verts.new(p) for p in oct_ring(px, -39.25, pz, 3.20, 3.05, 0.92)]
    lp_o1 = [bm_lip.verts.new(p) for p in oct_ring(px, -40.25, pz, 2.95, 2.80, 0.85)]
    lp_i0 = [bm_lip.verts.new(p) for p in oct_ring(px, -39.25, pz, 2.20, 2.10, 0.55)]
    lp_i1 = [bm_lip.verts.new(p) for p in oct_ring(px, -40.25, pz, 2.20, 2.10, 0.55)]
    for i in range(8):
        j = (i + 1) % 8
        bm_lip.faces.new((lp_o0[i], lp_o0[j], lp_o1[j], lp_o1[i]))
        bm_lip.faces.new((lp_o1[i], lp_o1[j], lp_i1[j], lp_i1[i]))
        bm_lip.faces.new((lp_i1[i], lp_i1[j], lp_i0[j], lp_i0[i]))
        bm_lip.faces.new((lp_i0[i], lp_i0[j], lp_o0[j], lp_o0[i]))
    lip = create_mesh_obj(f"Pod_NozzleLip_{side}", bm_lip, col, mats["graphite"])
    add_bevel(lip, width=0.06, segments=1)

    # External longitudinal nozzle ribs (visible in port & dorsal views!) + clamping brackets + visible cyan louvers
    make_box(f"Pod_NozRib_Top_{side}", (px, -38.4, pz + 3.25), (1.05, 3.4, 0.45), col, mats["slate"], bevel=0.04)
    make_box(f"Pod_NozRib_Bot_{side}", (px, -38.4, pz - 3.25), (1.05, 3.4, 0.45), col, mats["slate"], bevel=0.04)
    make_box(f"Pod_NozRib_Out_{side}", (px + sgn * 3.35, -38.4, pz), (0.45, 3.4, 1.05), col, mats["slate"], bevel=0.04)
    make_box(f"Pod_NozRib_In_{side}",  (px - sgn * 3.35, -38.4, pz), (0.45, 3.4, 1.05), col, mats["slate"], bevel=0.04)
    make_box(f"Pod_Exhaust_Throat_{side}", (px, -39.55, pz), (3.60, 0.35, 3.40), col, mats["slate"], bevel=0.05)
    for isgn in (-1.0, 1.0):
        make_box(f"Pod_NozLamp_{side}_{isgn:+.0f}", (px + isgn * 2.52, -40.18, pz), (0.26, 0.22, 0.72), col, mats["amber"], bevel=0.02)
    for i in range(-2, 3):
        make_box(
            f"Pod_Exhaust_Louver_{side}_{i+2}",
            (px, -39.85, pz + i * 0.64),
            (3.05, 0.30, 0.34),
            col,
            mats["cyan"],
            bevel=0.03,
        )


# ---------------------------------------------------------------------------
# 4. Raised central aft drive pod (clean cantilevered stern, NO grey box below!)
# ---------------------------------------------------------------------------

def build_central_drive(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Raised sloped dorsal spine fairing stepping up cleanly from aft central hull to equalized central engine pod
    rise_secs = [
        oct_ring(0.0, -18.5, 10.6, 3.6, 2.5, 0.85),
        oct_ring(0.0, -25.5, 13.5, 4.05, 3.45, 1.10),
    ]
    make_loft("Central_Drive_Riser", rise_secs, col, mats["chalk"], bevel=0.16)

    # Pinched aft engineering neck manifolds flanking the riser (dorsal-study / ventral-study detail)
    for sgn in (-1.0, 1.0):
        make_box(f"Aft_Neck_Manifold_{sgn:+.0f}", (sgn * 4.15, -23.0, 11.4), (1.1, 6.2, 2.2), col, mats["slate"], bevel=0.08)
        make_box(f"Aft_Neck_ManifoldCore_{sgn:+.0f}", (sgn * 4.55, -23.0, 11.4), (0.45, 4.6, 1.3), col, mats["graphite"], bevel=0.04)

    # Segmented beveled ivory central drive cowling (equalized with pod engine scale!)
    for tag, y0, y1 in (("Fwd", -25.6, -31.2), ("Aft", -31.32, -37.2)):
        rings = [oct_ring(0.0, y0, 13.7, 4.15, 3.60, 1.25), oct_ring(0.0, y1, 13.7, 4.15, 3.60, 1.25)]
        make_loft(f"Central_Drive_Cowl_{tag}", rings, col, mats["chalk"], bevel=0.16)

    # Top & bottom hatch blocks + side mechanical channels on central drive pod (clean ivory underside!)
    make_box("Central_Drive_TopHatchFrame", (0.0, -28.5, 17.28), (3.6, 4.0, 0.34), col, mats["slate"], bevel=0.05)
    make_box("Central_Drive_TopHatch", (0.0, -28.5, 17.42), (2.9, 3.2, 0.38), col, mats["warm_grey"], bevel=0.05)
    make_box("Central_Drive_BotHatch", (0.0, -29.5, 10.12), (3.2, 4.0, 0.34), col, mats["warm_grey"], bevel=0.05)
    for sgn in (-1.0, 1.0):
        make_box(f"Central_Drive_SideChannel_{sgn:+.0f}", (sgn * 4.05, -30.0, 12.6), (0.36, 9.2, 1.25), col, mats["graphite"], bevel=0.04)
        make_box(f"Central_Drive_SideLamp_{sgn:+.0f}", (sgn * 4.24, -29.0, 12.6), (0.16, 2.0, 0.26), col, mats["amber"], bevel=0.02)

    # Thick chamfered white octagonal outer collar (-37.1..-38.6) + projecting dark ribbed nozzle (-38.4..-42.5) + recessed cyan louvers!
    bm_cs = bmesh.new()
    cs_o0 = [bm_cs.verts.new(p) for p in oct_ring(0.0, -37.1, 13.7, 4.12, 3.58, 1.25)]
    cs_o1 = [bm_cs.verts.new(p) for p in oct_ring(0.0, -38.6, 13.7, 3.92, 3.42, 1.20)]
    cs_i0 = [bm_cs.verts.new(p) for p in oct_ring(0.0, -37.1, 13.7, 3.35, 2.90, 0.95)]
    cs_i1 = [bm_cs.verts.new(p) for p in oct_ring(0.0, -38.6, 13.7, 3.25, 2.82, 0.92)]
    for i in range(8):
        j = (i + 1) % 8
        bm_cs.faces.new((cs_o0[i], cs_o0[j], cs_o1[j], cs_o1[i]))
        bm_cs.faces.new((cs_o1[i], cs_o1[j], cs_i1[j], cs_i1[i]))
        bm_cs.faces.new((cs_i1[i], cs_i1[j], cs_i0[j], cs_i0[i]))
        bm_cs.faces.new((cs_i0[i], cs_i0[j], cs_o0[j], cs_o0[i]))
    cshroud = create_mesh_obj("Central_Drive_Shroud", bm_cs, col, mats["chalk"])
    add_bevel(cshroud, width=0.10, segments=1)

    noz_rings = [
        oct_ring(0.0, -38.4, 13.7, 3.50, 3.05, 1.00),
        oct_ring(0.0, -40.8, 13.7, 3.30, 2.90, 0.95),
        oct_ring(0.0, -41.6, 13.7, 3.08, 2.70, 0.88),
    ]
    make_loft("Central_Drive_Nozzle", noz_rings, col, mats["graphite"], bevel=0.10)
    # Hollow recessed nozzle lip ring (-41.5..-42.55) framing the glowing cyan louvers cleanly!
    bm_clip = bmesh.new()
    cl_o0 = [bm_clip.verts.new(p) for p in oct_ring(0.0, -41.45, 13.7, 3.12, 2.75, 0.88)]
    cl_o1 = [bm_clip.verts.new(p) for p in oct_ring(0.0, -42.55, 13.7, 2.88, 2.55, 0.80)]
    cl_i0 = [bm_clip.verts.new(p) for p in oct_ring(0.0, -41.45, 13.7, 2.15, 2.00, 0.52)]
    cl_i1 = [bm_clip.verts.new(p) for p in oct_ring(0.0, -42.55, 13.7, 2.15, 2.00, 0.52)]
    for i in range(8):
        j = (i + 1) % 8
        bm_clip.faces.new((cl_o0[i], cl_o0[j], cl_o1[j], cl_o1[i]))
        bm_clip.faces.new((cl_o1[i], cl_o1[j], cl_i1[j], cl_i1[i]))
        bm_clip.faces.new((cl_i1[i], cl_i1[j], cl_i0[j], cl_i0[i]))
        bm_clip.faces.new((cl_i0[i], cl_i0[j], cl_o0[j], cl_o0[i]))
    clip_obj = create_mesh_obj("Central_Drive_NozzleLip", bm_clip, col, mats["graphite"])
    add_bevel(clip_obj, width=0.06, segments=1)

    make_box("Central_NozRib_Top", (0.0, -40.5, 16.65), (1.05, 3.6, 0.45), col, mats["slate"], bevel=0.04)
    make_box("Central_NozRib_Bot", (0.0, -40.5, 10.75), (1.05, 3.6, 0.45), col, mats["slate"], bevel=0.04)
    for sgn in (-1.0, 1.0):
        make_box(f"Central_NozRib_Side_{sgn:+.0f}", (sgn * 3.25, -40.5, 13.7), (0.45, 3.6, 1.05), col, mats["slate"], bevel=0.04)
        make_box(f"Central_NozLamp_{sgn:+.0f}", (sgn * 2.46, -42.48, 13.7), (0.26, 0.22, 0.72), col, mats["amber"], bevel=0.02)

    # Deeply recessed central exhaust throat & 5 visible glowing cyan louvers
    make_box("Central_Exhaust_Throat", (0.0, -41.75, 13.7), (3.55, 0.35, 3.25), col, mats["slate"], bevel=0.05)
    for i in range(-2, 3):
        make_box(
            f"Central_Exhaust_Louver_{i+2}",
            (0.0, -42.08, 13.7 + i * 0.62),
            (3.00, 0.30, 0.33),
            col,
            mats["cyan"],
            bevel=0.03,
        )

    # Recessed stern transom bulkhead framed by a continuous chamfered white surround with symmetrical routed pipe bundles
    bm_st = bmesh.new()
    st_o0 = [bm_st.verts.new(p) for p in oct_ring(0.0, -21.8, 7.9, 4.35, 2.75, 1.05)]
    st_o1 = [bm_st.verts.new(p) for p in oct_ring(0.0, -23.1, 7.9, 4.25, 2.65, 1.00)]
    st_i0 = [bm_st.verts.new(p) for p in oct_ring(0.0, -21.8, 7.9, 3.35, 2.05, 0.75)]
    st_i1 = [bm_st.verts.new(p) for p in oct_ring(0.0, -23.1, 7.9, 3.35, 2.05, 0.75)]
    for i in range(8):
        j = (i + 1) % 8
        bm_st.faces.new((st_o0[i], st_o0[j], st_o1[j], st_o1[i]))
        bm_st.faces.new((st_o1[i], st_o1[j], st_i1[j], st_i1[i]))
        bm_st.faces.new((st_i1[i], st_i1[j], st_i0[j], st_i0[i]))
        bm_st.faces.new((st_i0[i], st_i0[j], st_o0[j], st_o0[i]))
    sframe = create_mesh_obj("Central_Stern_Frame", bm_st, col, mats["chalk"])
    add_bevel(sframe, width=0.08, segments=1)

    make_box("Central_Hull_SternPlate", (0.0, -22.25, 7.9), (6.6, 1.0, 4.4), col, mats["graphite"], bevel=0.08)
    for i in range(5):
        make_box(f"Central_Stern_Rung_{i}", (0.0, -22.82, 7.7 + i * 0.44), (1.35, 0.20, 0.18), col, mats["warm_grey"], bevel=0.02)
    make_box("Central_Stern_Hatch", (0.0, -22.84, 6.75), (1.85, 0.36, 1.15), col, mats["chalk"], bevel=0.05)
    make_box("Central_Stern_LowGrille", (0.0, -22.82, 5.75), (1.55, 0.30, 0.55), col, mats["slate"], bevel=0.03)
    for sgn in (-1.0, 1.0):
        # Symmetrical routed pipe bundles curving from upper engine collar down to lower stern
        p_in = [(sgn * 1.45, -22.75, 10.2), (sgn * 1.45, -22.75, 8.2), (sgn * 1.75, -22.75, 5.8)]
        p_out = [(sgn * 2.25, -22.75, 10.1), (sgn * 2.85, -22.75, 8.5), (sgn * 2.55, -22.75, 6.0)]
        for k in range(2):
            make_rod(f"Central_Stern_PipeIn_{sgn:+.0f}_{k}", p_in[k], p_in[k + 1], 0.26, 0.26, col, mats["warm_grey"], sides=8)
            make_rod(f"Central_Stern_PipeOut_{sgn:+.0f}_{k}", p_out[k], p_out[k + 1], 0.22, 0.22, col, mats["slate"], sides=8)
        make_box(f"Central_Stern_Clamp_{sgn:+.0f}", (sgn * 2.05, -22.75, 8.3), (1.55, 0.55, 0.38), col, mats["slate"], bevel=0.04)

    # Dorsal aft radiator bay between bridge and central drive riser (Y = -14..-19)
    make_box("Central_Aft_Radiator_Well", (0.0, -16.2, 11.6), (4.6, 4.8, 0.8), col, mats["graphite"], bevel=0.06)
    for i in range(-3, 4):
        make_box(f"Central_Aft_RadFin_{i+3}", (0.0, -16.2 + i * 0.58, 12.0), (3.9, 0.25, 0.38), col, mats["warm_grey"], bevel=0.02)


# ---------------------------------------------------------------------------
# 5. Bridge & masts
# ---------------------------------------------------------------------------

def build_bridge_and_masts(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    make_box("Bridge_Base", (0.0, -4.8, 12.2), (7.6, 13.0, 1.4), col, mats["slate"], bevel=0.14)
    for sgn in (-1.0, 1.0):
        make_box(f"Bridge_Base_Vent_{sgn:+.0f}", (sgn * 3.85, -6.2, 12.35), (0.35, 4.2, 0.65), col, mats["graphite"], bevel=0.03)

    bridge_rings = []
    for z, hw, yf, ya, ch in (
        (12.7, 3.6, 1.2, -9.8, 1.1),
        (13.8, 3.3, 0.7, -9.4, 1.0),
        (14.8, 2.7, -0.2, -8.8, 0.8),
    ):
        bridge_rings.append([
            (-hw + ch, yf, z), (hw - ch, yf, z), (hw, yf - ch, z), (hw, ya + ch, z),
            (hw - ch, ya, z), (-hw + ch, ya, z), (-hw, ya + ch, z), (-hw, yf - ch, z),
        ])
    make_loft("Bridge_Tower", bridge_rings, col, mats["chalk"], bevel=0.12)

    # Compressed, recessed armored bridge window slits under cantilevered overhanging brow visor
    win_rings = []
    for z, hw, yf, ya, ch in (
        (13.10, 3.46, 1.02, -3.5, 1.02),
        (13.52, 3.38, 0.88, -3.5, 0.98),
    ):
        win_rings.append([
            (-hw + ch, yf, z), (hw - ch, yf, z), (hw, yf - ch, z),
            (hw, ya, z), (-hw, ya, z), (-hw, yf - ch, z),
        ])
    make_loft("Bridge_Windows", win_rings, col, mats["amber"], bevel=0.02)

    for tag, z_bar, hw, yf, ch, bh in (
        ("Sill",  13.02, 3.66, 1.22, 1.06, 0.10),
        ("Visor", 13.66, 3.68, 1.28, 1.08, 0.15),
    ):
        v_rings = [
            [(-hw + ch, yf, z_bar - bh), (hw - ch, yf, z_bar - bh), (hw, yf - ch, z_bar - bh),
             (hw, -3.7, z_bar - bh), (-hw, -3.7, z_bar - bh), (-hw, yf - ch, z_bar - bh)],
            [(-hw + ch, yf, z_bar + bh), (hw - ch, yf, z_bar + bh), (hw, yf - ch, z_bar + bh),
             (hw, -3.7, z_bar + bh), (-hw, -3.7, z_bar + bh), (-hw, yf - ch, z_bar + bh)],
        ]
        make_loft(f"Bridge_Window_{tag}", v_rings, col, mats["slate"], bevel=0.03)

    for mx in (-1.8, -0.9, 0.0, 0.9, 1.8):
        make_box(f"Bridge_Mullion_Front_{mx:+.1f}", (mx, 1.02, 13.32), (0.24, 0.28, 0.56), col, mats["graphite"], bevel=0.02)
    for sgn in (-1.0, 1.0):
        for my in (-0.4, -1.6, -2.8):
            make_box(f"Bridge_Mullion_Side_{sgn:+.0f}_{my:.1f}", (sgn * 3.48, my, 13.32), (0.28, 0.24, 0.56), col, mats["graphite"], bevel=0.02)

    # Roof sensor cupola, secondary forward mast & shortened twin aft whip antennas (matching bow/stern study height!)
    make_box("Bridge_Cupola_Base", (0.0, -2.8, 15.15), (2.0, 2.4, 0.80), col, mats["slate"], bevel=0.08)
    make_box("Bridge_Cupola_Cap", (0.0, -2.8, 15.72), (1.5, 1.7, 0.60), col, mats["chalk"], bevel=0.06)
    make_box("Bridge_Cupola_Lens", (0.0, -1.90, 15.72), (0.75, 0.22, 0.26), col, mats["amber"], bevel=0.02)

    make_box("Mast_Pedestal", (0.0, -7.8, 14.95), (3.4, 3.6, 1.7), col, mats["slate"], bevel=0.10)
    make_box("Mast_AuxHousing", (0.0, -6.4, 15.95), (1.6, 1.3, 0.70), col, mats["graphite"], bevel=0.05)
    make_rod("Antenna_Aux", (0.0, -6.4, 16.0), (0.0, -8.4, 18.4), 0.13, 0.06, col, mats["graphite"], sides=8)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        ax = sgn * 1.45
        make_box(f"Antenna_Collar_{side}", (ax, -8.4, 15.6), (0.65, 0.80, 0.70), col, mats["graphite"], bevel=0.04)
        make_rod(f"Antenna_{side}", (ax, -8.4, 15.3), (ax, -12.6, 19.8), 0.18, 0.08, col, mats["graphite"], sides=8)
        make_box(f"Antenna_Tip_{side}", (ax, -12.7, 19.9), (0.28, 0.28, 0.28), col, mats["amber"], bevel=0.04)


# ---------------------------------------------------------------------------
# 6. Markings (Paired diagonal Oxide stripes + flush-flattened 3 gold Insignia stars on bow)
# ---------------------------------------------------------------------------

def build_markings(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        for idx, dy in enumerate((0.0, -1.55)):
            n_pts = 6
            z0, z1 = 7.2, 10.7
            y_start, y_end = 27.0 + dy, 23.2 + dy
            w_stripe = 0.90
            sections = []
            for k in range(n_pts):
                t = k / (n_pts - 1)
                z = z0 + t * (z1 - z0)
                y0 = y_start + t * (y_end - y_start)
                y1 = y0 - w_stripe
                x0 = _central_x_at(y0, z)
                x1 = _central_x_at(y1, z)
                ring = [
                    (sgn * (x0 - 0.14), y0, z),
                    (sgn * (x0 + 0.06), y0, z),
                    (sgn * (x1 + 0.06), y1, z),
                    (sgn * (x1 - 0.14), y1, z),
                ]
                if sgn < 0:
                    ring = list(reversed(ring))
                sections.append(ring)
            make_loft(f"Stripe_{side}_{idx+1}", sections, col, mats["oxide"], bevel=0.01)

        for idx, sy in enumerate((31.2, 29.5, 27.8)):
            sz = 9.05
            sx = _central_x_at(sy, sz) + 0.05
            star = make_star_mesh(f"Star_{side}_{idx+1}", 0.62, 0.27, 0.05, col, mats["insignia"])
            star.location = (sgn * sx, sy, sz)
            star.rotation_euler = (0.0, sgn * math.radians(-19.0), sgn * math.radians(9.0))


# ---------------------------------------------------------------------------
# 7. Cameras, lighting & compositor (matching Hotaru & Kagerō studio setup)
# ---------------------------------------------------------------------------

def aim_at(obj: bpy.types.Object, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_cameras_and_lighting(col: bpy.types.Collection) -> dict[str, tuple[bpy.types.Object, int, int]]:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True

    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.20, 0.26, 0.36, 1.0)
    bg.inputs["Strength"].default_value = 0.75
    scene.world = world

    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    ao = tree.nodes.new("CompositorNodeAlphaOver")
    ao.inputs[1].default_value = (0.022, 0.036, 0.056, 1.0)
    glow = tree.nodes.new("CompositorNodeGlare")
    glow.glare_type = "FOG_GLOW"
    glow.quality = "HIGH"
    glow.threshold = 1.8
    glow.size = 6
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], ao.inputs[2])
    tree.links.new(ao.outputs[0], glow.inputs[0])
    tree.links.new(glow.outputs[0], comp.inputs[0])

    light_specs = [
        ("Key_Light",    (-80.0, 75.0, 95.0),  210000.0, 50.0, (1.0, 0.95, 0.88)),
        ("Fill_Light",   (95.0, 45.0, 40.0),   90000.0,  55.0, (0.68, 0.82, 1.0)),
        ("Rim_Aft",      (45.0, -100.0, 60.0), 100000.0, 45.0, (0.78, 0.88, 1.0)),
        ("Under_Bounce", (-35.0, 20.0, -65.0), 50000.0,  55.0, (0.65, 0.72, 0.85)),
    ]
    for name, pos, energy, size, color in light_specs:
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = pos
        aim_at(lobj, (0.0, 0.0, 9.0))
        link_obj(lobj, col)

    cam_specs = {
        "Overview":  ((-105.0, 118.0, 72.0), (0.0, 0.0, 8.0),    88.0, 1600, 1080, None),
        "PodDetail": ((-58.0, 74.0, 28.0),   (-8.0, 18.0, 8.2),  36.0, 1600, 980,  None),
        "Port":      ((-155.0, 0.0, 11.0),   (0.0, 0.0, 11.0),   96.0, 1774, 887,  "port-study.png"),
        "Plan":      ((0.0, 0.0, 155.0),     (0.0, 0.0, 0.0),    96.0, 1774, 887,  "dorsal-study.png"),
        "Ventral":   ((0.0, 0.0, -155.0),    (0.0, 0.0, 0.0),    96.0, 1774, 887,  "ventral-study.png"),
        "Bow":       ((0.0, 155.0, 11.0),    (0.0, 0.0, 11.0),   50.0, 1600, 900,  "bow-study.png"),
        "Stern":     ((0.0, -155.0, 11.0),   (0.0, 0.0, 11.0),   50.0, 1600, 900,  "stern-study.png"),
        "Drives":    ((-96.0, -112.0, 68.0), (0.0, -4.0, 8.5),   88.0, 1600, 1080, None),
    }
    cameras = {}
    for name, (loc, target, ortho_scale, w, h, bg_file) in cam_specs.items():
        cdata = bpy.data.cameras.new(name)
        cdata.type = "ORTHO"
        cdata.ortho_scale = ortho_scale
        cdata.clip_end = 500.0
        cobj = bpy.data.objects.new(name, cdata)
        cobj.location = loc
        if name == "Plan":
            cobj.rotation_euler = (0.0, 0.0, -math.pi / 2.0)
        elif name == "Ventral":
            cobj.rotation_euler = (math.pi, 0.0, -math.pi / 2.0)
        else:
            aim_at(cobj, target)
        if bg_file:
            img_path = DOCS_OUT / bg_file
            if img_path.exists():
                img = bpy.data.images.load(str(img_path), check_existing=True)
                cdata.show_background_images = True
                bg_img = cdata.background_images.new()
                bg_img.image = img
                bg_img.alpha = 0.35
                bg_img.display_depth = "FRONT"
        link_obj(cobj, col)
        cameras[name] = (cobj, w, h)

    scene.camera = cameras["Overview"][0]
    return cameras


def measure_ship_bounds() -> tuple[Vector, Vector]:
    bmin = Vector((1e9, 1e9, 1e9))
    bmax = Vector((-1e9, -1e9, -1e9))
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            continue
        eval_obj = obj.evaluated_get(depsgraph)
        for corner in eval_obj.bound_box:
            w = eval_obj.matrix_world @ Vector(corner)
            bmin.x, bmin.y, bmin.z = min(bmin.x, w.x), min(bmin.y, w.y), min(bmin.z, w.z)
            bmax.x, bmax.y, bmax.z = max(bmax.x, w.x), max(bmax.y, w.y), max(bmax.z, w.z)
    return bmin, bmax


def main() -> None:
    clear_scene()
    mats = create_materials()

    c_hull = make_collection("01   Central hull and keel")
    c_pyl_p = make_collection("02   Cross pylons  /  Port")
    c_pyl_s = make_collection("02   Cross pylons  /  Starboard")
    c_pod_p = make_collection("03   Missile pod  /  Port")
    c_pod_s = make_collection("03   Missile pod  /  Starboard")
    c_prop = make_collection("04   Propulsion")
    c_bridge = make_collection("05   Bridge and masts")
    c_marks = make_collection("06   Markings")
    c_cams = make_collection("07   Review cameras and lighting")

    build_central_hull(c_hull, mats)
    build_pylons_side("Port", -1.0, c_pyl_p, mats)
    build_pylons_side("Starboard", 1.0, c_pyl_s, mats)
    build_missile_pod_side("Port", -1.0, c_pod_p, mats)
    build_missile_pod_side("Starboard", 1.0, c_pod_s, mats)
    build_central_drive(c_prop, mats)
    build_bridge_and_masts(c_bridge, mats)
    build_markings(c_marks, mats)

    cameras = setup_cameras_and_lighting(c_cams)

    bmin, bmax = measure_ship_bounds()
    dims = bmax - bmin
    print(f"Inazuma bounds: X=[{bmin.x:.2f}, {bmax.x:.2f}] Y=[{bmin.y:.2f}, {bmax.y:.2f}] Z=[{bmin.z:.2f}, {bmax.z:.2f}]")
    print(f"Dimensions: Length={dims.y:.2f} m, Beam={dims.x:.2f} m, Height={dims.z:.2f} m")

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"Saved (with packed references): {BLEND_OUT}")

    if "--no-render" in sys.argv:
        return

    render_map = {
        "Overview":  "blockout-overview.png",
        "PodDetail": "assembly-pod.png",
        "Port":      "blockout-port.png",
        "Plan":      "blockout-plan.png",
        "Ventral":   "blockout-ventral.png",
        "Bow":       "blockout-bow.png",
        "Stern":     "blockout-stern.png",
        "Drives":    "blockout-drives.png",
    }
    only = None
    for arg in sys.argv:
        if arg.startswith("--only="):
            only = {x.strip() for x in arg.split("=", 1)[1].split(",") if x.strip()}
    scene = bpy.context.scene
    for cam_name, filename in render_map.items():
        if only is not None and cam_name not in only:
            continue
        cobj, w, h = cameras[cam_name]
        scene.camera = cobj
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.render.filepath = str(DOCS_OUT / filename)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {DOCS_OUT / filename}")


if __name__ == "__main__":
    main()

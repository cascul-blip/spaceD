"""Build the SC-01 Suzume (12 m scout) Phase 2 blockout in Blender.

Run from the repository root:
    blender -b --python-exit-code 1 -P art_source/scripts/build_suzume.py

Produces:
    - art_source/suzume.blend (with packed Phase 1 orthographic references)
    - docs/models/suzume/blockout-{overview,port,starboard,plan,ventral,bow,stern,drives}.png
    - docs/models/suzume/sil-{port,plan}.png (transparent silhouettes for overlay checks)
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT / "art_source" / "suzume.blend"
DOCS_OUT = ROOT / "docs" / "models" / "suzume"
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


def set_smooth(obj: bpy.types.Object, smooth: bool = True) -> None:
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = smooth


def add_bevel(obj: bpy.types.Object, width: float = 0.012, segments: int = 1, angle_deg: float = 22.0) -> None:
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    mod.use_clamp_overlap = True


def create_mesh_obj(
    name: str,
    bm: bmesh.types.BMesh,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    smooth: bool = False,
) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    set_smooth(obj, smooth)
    return obj


def make_loft(
    name: str,
    sections: list[list[tuple[float, float, float]]],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel: float = 0.0,
    cap_start: bool = True,
    cap_end: bool = True,
    smooth: bool = False,
) -> bpy.types.Object:
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in ring] for ring in sections]
    n = len(rings[0])
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n):
            k = (j + 1) % n
            bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])
    obj = create_mesh_obj(name, bm, col, mat, smooth=smooth)
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=1)
    return obj


def make_armor_plate(
    name: str,
    pts: list[tuple[float, float, float]],
    outward_hint: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    gap: float = 0.022,
    thickness: float = 0.060,
    proud: float = 0.016,
    bevel: float = 0.008,
) -> bpy.types.Object:
    """Build a crisp flat physical armor plate from a 4-vertex quad with uniform seam gap and verified outward normal."""
    vs = [Vector(p) for p in pts]
    c = sum(vs, Vector((0.0, 0.0, 0.0))) / len(vs)
    n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
    if n.length < 1e-6:
        n = Vector(outward_hint)
    n.normalize()
    if n.dot(Vector(outward_hint)) < 0.0:
        vs.reverse()
        n = -n
    # Inset edges cleanly so neighboring plates reveal a uniform dark chassis seam gap
    inset_vs = []
    for v in vs:
        d = v - c
        scale = max(0.72, 1.0 - gap / max(1e-4, d.length))
        inset_vs.append(c + d * scale)
    front = [v + n * proud for v in inset_vs]
    back = [v - n * thickness for v in inset_vs]
    bm = bmesh.new()
    fverts = [bm.verts.new(p) for p in front]
    bverts = [bm.verts.new(p) for p in back]
    bm.faces.new(fverts)
    bm.faces.new(list(reversed(bverts)))
    k = len(fverts)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((bverts[i], bverts[j], fverts[j], fverts[i]))
    obj = create_mesh_obj(name, bm, col, mat, smooth=False)
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=1, angle_deg=22.0)
    return obj


def make_box(
    name: str,
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel: float = 0.02,
    rot: tuple[float, float, float] = (0.0, 0.0, 0.0),
) -> bpy.types.Object:
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        v.co.x *= sx
        v.co.y *= sy
        v.co.z *= sz
    obj = create_mesh_obj(name, bm, col, mat)
    obj.location = center
    obj.rotation_euler = rot
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=1)
    return obj


def make_cyl_y(
    name: str,
    x: float,
    z: float,
    profile_yr: list[tuple[float, float]],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    segments: int = 24,
    cap_start: bool = True,
    cap_end: bool = True,
    smooth: bool = True,
) -> bpy.types.Object:
    sections = []
    for y, r in profile_yr:
        ring = [
            (x + r * math.cos(2.0 * math.pi * i / segments), y, z + r * math.sin(2.0 * math.pi * i / segments))
            for i in range(segments)
        ]
        sections.append(ring)
    return make_loft(name, sections, col, mat, cap_start=cap_start, cap_end=cap_end, smooth=smooth)


def make_ring_y(
    name: str,
    y0: float,
    y1: float,
    r_inner: float,
    r_outer: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    segments: int = 32,
    x: float = 0.0,
    z: float = 0.0,
    smooth: bool = True,
) -> bpy.types.Object:
    bm = bmesh.new()
    a0, a1, b0, b1 = [], [], [], []
    for i in range(segments):
        ang = 2.0 * math.pi * i / segments
        ca, sa = math.cos(ang), math.sin(ang)
        a0.append(bm.verts.new((x + r_outer * ca, y0, z + r_outer * sa)))
        a1.append(bm.verts.new((x + r_outer * ca, y1, z + r_outer * sa)))
        b0.append(bm.verts.new((x + r_inner * ca, y0, z + r_inner * sa)))
        b1.append(bm.verts.new((x + r_inner * ca, y1, z + r_inner * sa)))
    for i in range(segments):
        k = (i + 1) % segments
        bm.faces.new((a0[i], a0[k], a1[k], a1[i]))
        bm.faces.new((b0[k], b0[i], b1[i], b1[k]))
        bm.faces.new((a0[k], a0[i], b0[i], b0[k]))
        bm.faces.new((a1[i], a1[k], b1[k], b1[i]))
    return create_mesh_obj(name, bm, col, mat, smooth=smooth)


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
        ang = math.pi / 2.0 + i * math.pi / 5.0
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((r * math.cos(ang), r * math.sin(ang)))
    hx = thickness * 0.5
    front = [bm.verts.new((hx, py, pz)) for py, pz in pts]
    back = [bm.verts.new((-hx, py, pz)) for py, pz in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    for i in range(10):
        k = (i + 1) % 10
        bm.faces.new((back[i], back[k], front[k], front[i]))
    return create_mesh_obj(name, bm, col, mat)


# ---------------------------------------------------------------------------
# Materials (Hoshi no Tami palette matching Hotaru / Kagerō)
# ---------------------------------------------------------------------------

def make_material(
    name: str,
    color: tuple[float, float, float],
    roughness: float = 0.55,
    metallic: float = 0.05,
    emission: tuple[float, float, float] | None = None,
    emission_strength: float = 0.0,
    alpha: float = 1.0,
    transmission: float = 0.0,
) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    if transmission > 0.0 and "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def create_materials() -> dict[str, bpy.types.Material]:
    return {
        "chalk": make_material("Chalk", (0.78, 0.72, 0.63), roughness=0.52, metallic=0.05),
        "warm_grey": make_material("Warm grey", (0.55, 0.50, 0.43), roughness=0.55, metallic=0.12),
        "slate": make_material("Slate", (0.14, 0.17, 0.21), roughness=0.50, metallic=0.28),
        "graphite": make_material("Graphite", (0.08, 0.095, 0.12), roughness=0.40, metallic=0.55),
        "brass": make_material("Brass", (0.52, 0.39, 0.20), roughness=0.38, metallic=0.72),
        "oxide": make_material("Oxide", (0.54, 0.10, 0.07), roughness=0.52, metallic=0.06),
        "insignia": make_material("Insignia", (0.88, 0.64, 0.12), roughness=0.32, metallic=0.52),
        "canopy": make_material(
            "Canopy glass",
            (0.68, 0.48, 0.14),
            roughness=0.14,
            metallic=0.18,
            alpha=0.52,
            transmission=0.48,
        ),
        "cockpit_seat": make_material("Cockpit interior", (0.34, 0.27, 0.12), roughness=0.65, metallic=0.08),
        "lens": make_material(
            "Optical lens",
            (0.18, 0.68, 0.52),
            roughness=0.12,
            metallic=0.25,
            emission=(0.20, 0.78, 0.58),
            emission_strength=1.8,
        ),
        "amber": make_material(
            "Work lamp",
            (0.95, 0.58, 0.10),
            roughness=0.24,
            metallic=0.0,
            emission=(1.0, 0.62, 0.12),
            emission_strength=3.6,
        ),
        "cyan": make_material(
            "Ion core",
            (0.18, 0.85, 1.0),
            roughness=0.20,
            metallic=0.0,
            emission=(0.22, 0.90, 1.0),
            emission_strength=5.2,
        ),
    }


# ---------------------------------------------------------------------------
# Hull cross-section interpolation (aligned to Port + Dorsal Phase 1 studies)
# ---------------------------------------------------------------------------

def _hull_ring(y: float, w: float, z_bot: float, z_top: float, belly_f: float = 0.44, deck_f: float = 0.46, waist_z: float = -0.32) -> list[tuple[float, float, float]]:
    """Crisp flat-faceted 8-vertex polygonal armor cross-section (flat belly, lower chine slope, upper flank plane, flat deck)."""
    sh_z = waist_z + (z_top - waist_z) * 0.62
    return [
        (-w * belly_f, y, z_bot),
        ( w * belly_f, y, z_bot),
        ( w,           y, waist_z),
        ( w * 0.86,    y, sh_z),
        ( w * deck_f,  y, z_top),
        (-w * deck_f,  y, z_top),
        (-w * 0.86,    y, sh_z),
        (-w,           y, waist_z),
    ]


# Main hull stations: crisp straight-edged armor breaks (NO rounded intermediate interpolation curves).
# (Y, half-width, z_bot, z_top, waist_z, belly_f, deck_f)
# Y = 6.0 - station (m). Nominal span: whisker tips Y=+6.0, exhaust rim Y=-6.0.
HULL_STATIONS = [
    ( 2.15, 0.68, -0.78, -0.14, -0.46, 0.56, 0.60),  # st 3.85  recessed behind forked nose prongs
    ( 1.50, 0.99, -0.94,  0.22, -0.38, 0.48, 0.54),  # st 4.50  forward cheek armor break
    ( 0.00, 1.28, -1.06,  0.42, -0.32, 0.44, 0.50),  # st 6.00  mid-canopy chine break
    (-1.05, 1.44, -1.25,  1.06, -0.22, 0.42, 0.45),  # st 7.05  rear canopy armor break
    (-1.65, 1.48, -1.16,  1.15, -0.18, 0.44, 0.46),  # st 7.65  widest shoulder corner
    (-3.10, 1.24, -1.02,  0.96, -0.08, 0.46, 0.44),  # st 9.10  flat aft marking plate end
    (-3.82, 0.98, -0.84,  0.78,  0.00, 0.50, 0.46),  # st 9.82  clean aft armor termination
]


def _interp_station(y: float) -> tuple[float, float, float, float, float, float]:
    """Interpolate (w, z_bot, z_top, waist_z, belly_f, deck_f) at longitudinal coordinate y."""
    for i in range(len(HULL_STATIONS) - 1):
        y0, *p0 = HULL_STATIONS[i]
        y1, *p1 = HULL_STATIONS[i + 1]
        if y1 <= y <= y0:
            t = (y0 - y) / max(1e-6, (y0 - y1))
            return tuple(a + (b - a) * t for a, b in zip(p0, p1))
    if y > HULL_STATIONS[0][0]:
        return tuple(HULL_STATIONS[0][1:])
    return tuple(HULL_STATIONS[-1][1:])


def _flank_x(y: float, z: float) -> float:
    """Exact lateral surface coordinate X (positive) of the crisp 8-gon Hull_Carapace at (y, z)."""
    w, zb, zt, wz, bf, df = _interp_station(y)
    sh_z = wz + (zt - wz) * 0.62
    if z >= sh_z:
        t = (z - sh_z) / max(1e-4, (zt - sh_z))
        return w * (0.86 + (df - 0.86) * t)
    if z >= wz:
        t = (z - wz) / max(1e-4, (sh_z - wz))
        return w * (1.00 - 0.14 * t)
    t = (z - zb) / max(1e-4, (wz - zb))
    return w * (bf + (1.00 - bf) * t)


# ---------------------------------------------------------------------------
# Sub-assemblies
# ---------------------------------------------------------------------------

def build_main_hull(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # 1. Inset dark graphite structural core — visible through every seam gap between armor plates!
    core_sections = [
        _hull_ring(y, w * 0.965, zb + 0.032, zt - 0.030, bf, df, wz)
        for (y, w, zb, zt, wz, bf, df) in HULL_STATIONS
    ]
    make_loft("Hull_Core", core_sections, col, mats["graphite"], bevel=0.012, smooth=False)

    # 2. Separate, flat, beveled ivory ceramic armor plates wrapping the entire body and tail!
    # Cross-section ring order: 0=(-bf,zb), 1=(+bf,zb), 2=(+w,wz), 3=(+0.86w,sh_z),
    # 4=(+df,zt), 5=(-df,zt), 6=(-0.86w,sh_z), 7=(-w,wz).
    # Face index -> (vertex a, vertex b, label, outward normal hint direction)
    ring_pts = [_hull_ring(y, w, zb, zt, bf, df, wz) for (y, w, zb, zt, wz, bf, df) in HULL_STATIONS]
    bay_names = ("Fwd", "Cheek", "Mid", "Shoulder", "Aft", "Tail")
    for bi in range(len(HULL_STATIONS) - 1):
        r0, r1 = ring_pts[bi], ring_pts[bi + 1]
        bname = bay_names[bi] if bi < len(bay_names) else f"Bay{bi+1}"
        # Skip the extreme nose deck quad directly under Canopy_Glass
        face_defs = [
            (1, 2, "BellyChine_Starboard", ( 0.65, 0.0, -0.75)),
            (2, 3, "Flank_Starboard",      ( 0.96, 0.0,  0.22)),
            (3, 4, "Shoulder_Starboard",   ( 0.62, 0.0,  0.78)),
            (5, 6, "Shoulder_Port",        (-0.62, 0.0,  0.78)),
            (6, 7, "Flank_Port",           (-0.96, 0.0,  0.22)),
            (7, 0, "BellyChine_Port",      (-0.65, 0.0, -0.75)),
        ]
        for a, b, flabel, nhint in face_defs:
            # Slightly wider horizontal gap on major aft bays so seams read crisply at RTS & 3/4 scale
            pgap = 0.024 if bname in ("Mid", "Shoulder", "Aft", "Tail") else 0.018
            make_armor_plate(
                f"Armor_{bname}_{flabel}",
                [r0[a], r0[b], r1[b], r1[a]],
                nhint,
                col,
                mats["chalk"],
                gap=pgap,
                thickness=0.055,
                proud=0.014,
                bevel=0.008,
            )

        # Flat dorsal deck plate on aft hull bays behind the canopy
        if bi >= 3:
            make_armor_plate(
                f"Armor_{bname}_Deck",
                [r0[4], r0[5], r1[5], r1[4]],
                (0.0, 0.0, 1.0),
                col,
                mats["chalk"],
                gap=0.022,
                thickness=0.055,
                proud=0.014,
                bevel=0.008,
            )

        # Split longitudinal armor panel latch pins along key mid/aft flank & shoulder seams
        if bi in (2, 3, 4, 5):
            for side, sgn, idx_pair in (("Port", -1.0, (6, 7)), ("Starboard", 1.0, (2, 3))):
                p_top = Vector(r0[idx_pair[0] if sgn > 0 else idx_pair[1]])
                p_sh = Vector(r0[idx_pair[1] if sgn > 0 else idx_pair[0]])
                mid = (p_top + p_sh) * 0.5
                make_box(
                    f"Hull_Latch_{bname}_{side}",
                    (mid.x + sgn * 0.016, mid.y, mid.z),
                    (0.022, 0.085, 0.030),
                    col,
                    mats["warm_grey"],
                    bevel=0.004,
                )

    # Raised aft-deck dark structural spine & segmented ivory turtleback armor plates
    spine_sections = [
        _hull_ring( 1.86, 0.56,  0.00, 0.24, 0.72, 0.64, 0.12),
        _hull_ring( 1.15, 0.72,  0.14, 0.44, 0.70, 0.60, 0.28),
        _hull_ring(-0.95, 0.80,  0.35, 1.10, 0.68, 0.54, 0.74),
        _hull_ring(-1.55, 0.70,  0.55, 1.11, 0.68, 0.52, 0.88),
        _hull_ring(-3.05, 0.42,  0.56, 0.92, 0.72, 0.46, 0.78),
        _hull_ring(-3.78, 0.28,  0.54, 0.76, 0.72, 0.44, 0.68),
    ]
    make_loft("Hull_DorsalSpine", spine_sections, col, mats["slate"], bevel=0.009, smooth=False)

    # Subtle dorsal service access hatch plates behind canopy (left/right of centerline before fin)
    for y0, y1, w0, w1, z0, z1, nm in (
        (-1.26, -1.86, 0.42, 0.36, 1.16, 1.12, "Turtleback_Fwd"),
        (-2.05, -2.90, 0.32, 0.25, 1.10, 1.01, "Turtleback_Mid"),
    ):
        make_armor_plate(
            nm,
            [(w0, y0, z0), (-w0, y0, z0), (-w1, y1, z1), (w1, y1, z1)],
            (0.0, 0.0, 1.0),
            col,
            mats["chalk"],
            gap=0.018,
            thickness=0.050,
            proud=0.024,
            bevel=0.007,
        )

    # Forked nose prongs — Phase 3 First Assembly: crisp straight 2-station flat planar armor plates
    # (no curved intermediate stations!) over an inset dark subframe.
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        def _prong_x_out(yv: float) -> float:
            t = (2.88 - yv) / (2.88 - 1.65)
            return 0.71 + (0.93 - 0.71) * t

        # 1. Dark internal structural subframe (cleanly inset behind flat armor wedges)
        sub_pts = (
            (2.83, 0.515, 0.655, -0.60, -0.43),
            (1.64, 0.320, 0.850, -0.81, -0.04),
        )
        sub_secs = []
        for y, x_in, x_out, zb, zt in sub_pts:
            r = [
                (sgn * x_in,  y, zb),
                (sgn * x_out, y, zb + 0.03),
                (sgn * x_out, y, zt - 0.03),
                (sgn * x_in,  y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            sub_secs.append(r)
        make_loft(f"Nose_Subframe_{side}", sub_secs, col, mats["graphite"], bevel=0.008, smooth=False)

        # 2. Upper flat ivory wedge armor plate (strictly 2 straight stations = zero curvature)
        upper_pts = (
            (2.88, 0.48, 0.71, -0.485, -0.39),
            (1.65, 0.29, 0.93, -0.400,  0.06),
        )
        up_secs = []
        for y, x_in, x_out, zb, zt in upper_pts:
            r = [
                (sgn * x_in,  y, zb),
                (sgn * x_out, y, zb + 0.012),
                (sgn * (x_out - 0.03), y, zt - 0.02),
                (sgn * (x_in + 0.02),  y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            up_secs.append(r)
        make_loft(f"Nose_Armor_Upper_{side}", up_secs, col, mats["chalk"], bevel=0.009, smooth=False)

        # 3. Aft-blended flat shoulder fillet plate (straight planar facet into hull)
        fillet_pts = (
            (1.63, 0.29, 0.93, -0.39,  0.06),
            (1.18, 0.36, 1.01, -0.30,  0.19),
        )
        fl_secs = []
        for y, x_in, x_out, zb, zt in fillet_pts:
            r = [
                (sgn * x_in,  y, zb),
                (sgn * x_out, y, zb + 0.012),
                (sgn * (x_out - 0.03), y, zt - 0.018),
                (sgn * (x_in + 0.02),  y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            fl_secs.append(r)
        make_loft(f"Nose_Armor_Fillet_{side}", fl_secs, col, mats["chalk"], bevel=0.009, smooth=False)

        # 4. Lower outer flat ivory chin plate (straight 2-station wedge, crisp ~3 cm dark seam gap)
        lower_pts = (
            (2.85, 0.48, 0.71, -0.65, -0.520),
            (1.65, 0.29, 0.94, -0.86, -0.435),
        )
        lo_secs = []
        for y, x_in, x_out, zb, zt in lower_pts:
            r = [
                (sgn * x_in,  y, zb),
                (sgn * (x_out - 0.02), y, zb + 0.025),
                (sgn * x_out, y, zt - 0.010),
                (sgn * x_in,  y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            lo_secs.append(r)
        make_loft(f"Nose_Armor_Lower_{side}", lo_secs, col, mats["chalk"], bevel=0.009, smooth=False)

        # 5. Subtle slate bevel collar framing the front whisker socket recess
        make_box(
            f"Nose_SocketFrame_{side}",
            (sgn * 0.60, 2.86, -0.52),
            (0.22, 0.08, 0.20),
            col,
            mats["slate"],
            bevel=0.008,
        )
        # Small forward amber corner indicator tucked cleanly into outer tip seam (per sensor-ref.png)
        make_box(
            f"Nose_TipLamp_{side}",
            (sgn * 0.715, 2.75, -0.525),
            (0.024, 0.08, 0.034),
            col,
            mats["amber"],
            bevel=0.004,
            rot=(0.0, 0.0, sgn * math.radians(-10.0)),
        )

        # 6. Recessed dark cheek service housing & framed amber nav lamp mounted cleanly on prong outer wall
        ch_secs = []
        for y in (2.08, 1.66):
            px_out = _prong_x_out(y)
            ch_zs = (-0.72, -0.63, -0.54)
            outer_pts = [(sgn * (px_out + 0.026), y, z) for z in ch_zs]
            inner_pts = [(sgn * (px_out - 0.045), y, z) for z in reversed(ch_zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            ch_secs.append(r)
        make_loft(f"Cheek_Recess_{side}", ch_secs, col, mats["slate"], bevel=0.008)

        # Top & bottom horizontal framing rails around the recessed amber cheek lamp
        lamp_y = 1.86
        lx = _prong_x_out(lamp_y) + 0.034
        for tag, dz in (("Upper", 0.038), ("Lower", -0.038)):
            make_box(
                f"Cheek_Rail_{tag}_{side}",
                (sgn * (lx - 0.002), lamp_y, -0.63 + dz),
                (0.036, 0.24, 0.018),
                col,
                mats["graphite"],
                bevel=0.003,
                rot=(0.0, 0.0, sgn * math.radians(-12.0)),
            )
        make_box(
            f"Cheek_Lamp_{side}",
            (sgn * (lx + 0.004), lamp_y, -0.63),
            (0.028, 0.16, 0.044),
            col,
            mats["amber"],
            bevel=0.005,
            rot=(0.0, 0.0, sgn * math.radians(-12.0)),
        )

        # 7. Fastener latch pins along the upper prong armor seam
        for idx, (fy, fz) in enumerate(((2.68, -0.45), (2.36, -0.41), (1.98, -0.37), (1.72, -0.34))):
            fx = _prong_x_out(fy) if fy <= 2.12 else 0.71 + (2.88 - fy) / (2.88 - 2.12) * (0.84 - 0.71)
            make_box(
                f"Nose_Latch_{side}_{idx+1}",
                (sgn * (fx + 0.008), fy, fz + 0.08),
                (0.024, 0.055, 0.022),
                col,
                mats["warm_grey"],
                bevel=0.003,
                rot=(0.0, 0.0, sgn * math.radians(-10.0)),
            )

        # 8. Provisional flush recessed emitter port tucked under outer nose prong (hinting at SC-01 cheek guns)
        make_ring_y(
            f"Nose_PortBezel_{side}",
            2.54,
            2.68,
            0.030,
            0.052,
            col,
            mats["graphite"],
            segments=14,
            x=sgn * 0.62,
            z=-0.68,
        )

        # 9. Framed lower mid-flank intake pocket with horizontal louver slats & amber service light
        # Cleanly proud of Armor_Mid_* (+0.014 m) including the non-planar chine diagonal bow.
        fp_secs = []
        for y in (0.35, 0.00, -1.05, -1.25):
            w_s, zb_s, zt_s, wz_s, _, _ = _interp_station(y)
            fp_zs = (-0.78, wz_s, -0.48) if -0.78 < wz_s < -0.48 else (-0.78, -0.63, -0.48)
            outer_pts = [(sgn * (_flank_x(y, z) + 0.072), y, z) for z in fp_zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.030), y, z) for z in reversed(fp_zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            fp_secs.append(r)
        make_loft(f"Flank_Pocket_{side}", fp_secs, col, mats["graphite"], bevel=0.007, smooth=False)

        for l_idx, ly in enumerate((0.12, -0.22, -0.56, -0.90)):
            lz = -0.64
            lx_p = _flank_x(ly, lz) + 0.082
            make_box(f"Flank_Louver_{side}_{l_idx+1}", (sgn * lx_p, ly, lz), (0.026, 0.16, 0.16), col, mats["slate"], bevel=0.003)
        make_box(f"Flank_Lamp_{side}", (sgn * (_flank_x(-0.38, -0.56) + 0.086), -0.38, -0.56), (0.028, 0.14, 0.038), col, mats["amber"], bevel=0.004)

        # 10. Upper angled shoulder vent frame with 3 louver bars
        sv_secs = []
        for y in (-0.90, -1.42):
            sv_zs = (0.08, 0.34)
            outer_pts = [(sgn * (_flank_x(y, z) + 0.044), y, z) for z in sv_zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.035), y, z) for z in reversed(sv_zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            sv_secs.append(r)
        make_loft(f"Shoulder_Vent_{side}", sv_secs, col, mats["slate"], bevel=0.006, smooth=False)
        for j, vz in enumerate((0.14, 0.21, 0.28)):
            vx = _flank_x(-1.16, vz) + 0.052
            make_box(f"Shoulder_Louver_{side}_{j+1}", (sgn * vx, -1.16, vz), (0.022, 0.44, 0.026), col, mats["graphite"], bevel=0.003)

    # 11. Segmented dark ventral keel bay underside with 3 inspection hatches & belly radiator louvers
    keel_pts = [
        ( 2.08, 0.44, -0.85, -0.56, 0.72, 0.72, -0.70),
        (-1.05, 0.65, -1.27, -0.84, 0.72, 0.72, -1.06),
        (-3.05, 0.54, -1.11, -0.72, 0.74, 0.74, -0.90),
        (-3.76, 0.48, -0.91, -0.58, 0.74, 0.74, -0.74),
    ]
    keel_secs = [_hull_ring(*kp) for kp in keel_pts]
    make_loft("Hull_VentralKeel", keel_secs, col, mats["slate"], bevel=0.010, smooth=False)

    def _keel_z_bot(yv: float) -> float:
        for i in range(len(keel_pts) - 1):
            y0, y1 = keel_pts[i][0], keel_pts[i + 1][0]
            if y1 <= yv <= y0:
                t = (y0 - yv) / max(1e-6, (y0 - y1))
                return keel_pts[i][2] + (keel_pts[i + 1][2] - keel_pts[i][2]) * t
        return keel_pts[0][2] if yv > keel_pts[0][0] else keel_pts[-1][2]

    for idx, (hy, hw, hl) in enumerate(((1.10, 0.42, 0.58), (-0.15, 0.54, 0.72), (-1.90, 0.52, 0.74))):
        kzb = _keel_z_bot(hy)
        pitch = math.atan2(_keel_z_bot(hy - 0.1) - _keel_z_bot(hy + 0.1), 0.2)
        make_box(f"Keel_Hatch_{idx+1}", (0.0, hy, kzb - 0.016), (hw, hl, 0.032), col, mats["graphite"], bevel=0.006, rot=(-pitch, 0.0, 0.0))
        make_box(f"Keel_Latch_{idx+1}", (0.0, hy + hl * 0.34, kzb - 0.032), (0.14, 0.065, 0.020), col, mats["warm_grey"], bevel=0.003, rot=(-pitch, 0.0, 0.0))
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(f"Keel_Dot_{side}", (sgn * 0.24, -1.22, _keel_z_bot(-1.22) - 0.014), (0.05, 0.12, 0.024), col, mats["amber"], bevel=0.004)

    # Aft ventral radiator grille box sloped along the keel underside with 6 cleanly exposed louver slats
    rad_pitch = math.atan2(_keel_z_bot(-3.65) - _keel_z_bot(-3.00), 0.65)
    rad_zc = _keel_z_bot(-3.36) + 0.05
    make_box("Ventral_Radiator", (0.0, -3.36, rad_zc), (0.68, 0.80, 0.16), col, mats["graphite"], bevel=0.009, rot=(-rad_pitch, 0.0, 0.0))
    for r_idx in range(6):
        ry = -3.04 - r_idx * 0.125
        rz = _keel_z_bot(ry) - 0.026
        make_box(f"Radiator_Slat_{r_idx+1}", (0.0, ry, rz), (0.58, 0.048, 0.028), col, mats["warm_grey"], bevel=0.004, rot=(-rad_pitch, 0.0, 0.0))

    # 12. Aft dark mechanical collar seated cleanly behind Hull_Carapace aft plane (Y=-3.82..-4.24)
    make_cyl_y(
        "Aft_EngineCollar",
        0.0,
        0.0,
        [(-3.74, 0.80), (-3.86, 0.86), (-4.06, 0.90), (-4.24, 0.91)],
        col,
        mats["slate"],
        segments=16,
        smooth=False,
    )
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0) + math.pi / 8.0
        cx, cz = 0.88 * math.cos(ang), 0.88 * math.sin(ang)
        make_box(f"Aft_CollarLug_{i+1}", (cx, -3.98, cz), (0.06, 0.16, 0.06), col, mats["brass"], bevel=0.005, rot=(0.0, -ang, 0.0))


def build_sensors_and_canopy(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Central recessed optical camera turret (station ~3.20 m -> Y=+2.80 m per Port proposal)
    # Phase 3 First Assembly: built inside-out with octagonal bay collar, gimbal yoke, brass pivot pins,
    # 8 perimeter bezel bolts, brass aperture ring, recessed lens barrel, and dorsal bay service hatch.
    sensor_z = -0.36

    # 1. Recessed dark bulkhead & chamfered octagonal frame cradling the turret between the prongs
    make_box("Sensor_Bay_Bulkhead", (0.0, 2.08, -0.38), (0.86, 0.24, 0.56), col, mats["graphite"], bevel=0.02)
    make_ring_y("Sensor_Bay_OctFrame", 2.18, 2.38, 0.24, 0.34, col, mats["slate"], segments=8, x=0.0, z=sensor_z, smooth=False)

    # 2. Lateral gimbal yoke arms & brass pivot pins linking bay inner walls to turret drum
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(
            f"Sensor_YokeArm_{side}",
            (sgn * 0.31, 2.48, sensor_z),
            (0.14, 0.26, 0.14),
            col,
            mats["slate"],
            bevel=0.015,
        )
        make_box(
            f"Sensor_PivotPin_{side}",
            (sgn * 0.24, 2.52, sensor_z),
            (0.06, 0.075, 0.075),
            col,
            mats["brass"],
            bevel=0.008,
        )

    # 3. Upper sensor brow deck & raised recessed service hatch with two latches (per sensor-ref.png)
    make_box("Sensor_BrowDeck", (0.0, 2.26, -0.11), (0.64, 0.54, 0.10), col, mats["graphite"], bevel=0.016, rot=(math.radians(-16.0), 0.0, 0.0))
    make_box("Sensor_Hatch", (0.0, 2.24, -0.025), (0.38, 0.30, 0.048), col, mats["slate"], bevel=0.008, rot=(math.radians(-16.0), 0.0, 0.0))
    make_box("Sensor_HatchLight", (-0.18, 2.38, -0.065), (0.048, 0.042, 0.028), col, mats["amber"], bevel=0.004, rot=(math.radians(-16.0), 0.0, 0.0))
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(f"Sensor_HatchLatch_{side}", (sgn * 0.13, 2.13, 0.025), (0.036, 0.055, 0.024), col, mats["warm_grey"], bevel=0.003, rot=(math.radians(-16.0), 0.0, 0.0))

    # 4. Lower chin cradle brace under optical turret
    make_box("Sensor_ChinBrace", (0.0, 2.34, -0.66), (0.50, 0.44, 0.12), col, mats["slate"], bevel=0.014)

    # 5. Stepped optical turret drum, recessed barrel, brass aperture ring & 8 bezel fastener lugs
    make_cyl_y(
        "Sensor_Bay_Housing",
        0.0,
        sensor_z,
        [(2.05, 0.29), (2.36, 0.26), (2.54, 0.24), (2.74, 0.21)],
        col,
        mats["graphite"],
        segments=24,
    )
    make_ring_y("Sensor_ShroudBand", 2.52, 2.60, 0.20, 0.252, col, mats["slate"], segments=24, x=0.0, z=sensor_z)
    make_ring_y("Sensor_Lens_Bezel", 2.68, 2.81, 0.135, 0.205, col, mats["slate"], segments=24, x=0.0, z=sensor_z)
    make_ring_y("Sensor_Aperture_Brass", 2.71, 2.79, 0.118, 0.140, col, mats["brass"], segments=24, x=0.0, z=sensor_z)
    make_cyl_y("Sensor_Lens_Glass", 0.0, sensor_z, [(2.66, 0.125), (2.74, 0.118), (2.78, 0.088), (2.795, 0.032)], col, mats["lens"], segments=24)

    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0) + math.pi / 8.0
        bx = 0.174 * math.cos(ang)
        bz = sensor_z + 0.174 * math.sin(ang)
        make_box(f"Sensor_Bolt_{i+1}", (bx, 2.805, bz), (0.022, 0.022, 0.022), col, mats["warm_grey"], bevel=0.003, rot=(0.0, -ang, 0.0))

    # 6. Twin forward sensor whiskers at X = ±0.60 m (dorsal spacing 1.20 m), Z = -0.52 m (port datum)
    # Detailed stepped collars with brass retention ring, fluted dark drum, mid-boom ring & exact Y=+6.000 tip.
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        wx = sgn * 0.60
        wz = -0.52
        # Base mounting flange seated inside Nose_SocketFrame
        make_cyl_y(
            f"Whisker_Flange_{side}",
            wx,
            wz,
            [(2.76, 0.118), (2.94, 0.106), (2.98, 0.095)],
            col,
            mats["graphite"],
            segments=20,
        )
        # Brass retention ring collar
        make_ring_y(f"Whisker_BrassBand_{side}", 2.94, 3.03, 0.072, 0.098, col, mats["brass"], segments=20, x=wx, z=wz)
        # Fluted/stepped dark graphite housing + tapered conical root sleeve
        make_cyl_y(
            f"Whisker_Collar_{side}",
            wx,
            wz,
            [(3.03, 0.088), (3.16, 0.082), (3.22, 0.070), (3.44, 0.048), (3.56, 0.039)],
            col,
            mats["slate"],
            segments=18,
        )
        for j in range(4):
            ang = j * (math.pi * 0.5)
            fx = wx + 0.082 * math.cos(ang)
            fz = wz + 0.082 * math.sin(ang)
            make_box(f"Whisker_Flute_{side}_{j+1}", (fx, 3.10, fz), (0.018, 0.12, 0.018), col, mats["graphite"], bevel=0.002, rot=(0.0, -ang, 0.0))

        # Tapered probe boom shaft (Y=+3.56..+5.66) + subtle mid-boom telemetry collar
        make_cyl_y(
            f"Whisker_Shaft_{side}",
            wx,
            wz,
            [(3.56, 0.035), (4.55, 0.030), (5.66, 0.025)],
            col,
            mats["warm_grey"],
            segments=14,
        )
        make_ring_y(f"Whisker_MidRing_{side}", 4.50, 4.58, 0.024, 0.037, col, mats["graphite"], segments=14, x=wx, z=wz)
        # Dark tip ferrule (Y=+5.64..+5.74)
        make_cyl_y(
            f"Whisker_Ferrule_{side}",
            wx,
            wz,
            [(5.64, 0.033), (5.74, 0.035)],
            col,
            mats["graphite"],
            segments=14,
        )
        # Yellow/gold sensor tip cap ending strictly at Y = +6.000 m
        make_cyl_y(
            f"Whisker_Tip_{side}",
            wx,
            wz,
            [(5.74, 0.034), (5.92, 0.032), (6.00, 0.011)],
            col,
            mats["insignia"],
            segments=14,
        )

    # Large teardrop amber-gold bubble canopy (glass Y=+1.72..-0.98, fuller rear crown Z=+1.30 per Port)
    canopy_stations = [
        ( 1.72, 0.00, 0.25, 0.25),
        ( 1.50, 0.28, 0.24, 0.54),
        ( 1.15, 0.48, 0.25, 0.84),
        ( 0.65, 0.62, 0.27, 1.09),
        ( 0.10, 0.68, 0.30, 1.25),
        (-0.45, 0.64, 0.36, 1.30),
        (-0.88, 0.50, 0.48, 1.22),
        (-1.10, 0.32, 0.64, 1.02),
    ]
    can_secs = []
    n_arc = 16
    for y, hw, z_base, z_top in canopy_stations:
        ring = []
        if hw < 1e-3:
            ring = [(0.0, y, z_base)] * (n_arc + 1)
        else:
            for i in range(n_arc + 1):
                ang = math.pi * i / n_arc  # 0 (+X) .. pi (-X)
                x = hw * math.cos(ang)
                z = z_base + (z_top - z_base) * (math.sin(ang) ** 0.82)
                ring.append((x, y, z))
        can_secs.append(ring)
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in r] for r in can_secs]
    for i in range(len(rings) - 1):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n_arc):
            bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
        bm.faces.new((r0[-1], r0[0], r1[0], r1[-1]))
    create_mesh_obj("Canopy_Glass", bm, col, mats["canopy"], smooth=True)

    # Tapered canopy rear collar arch — crisp faceted bevels
    make_loft(
        "Canopy_Frame_Aft",
        [
            [(-0.56, -0.92, 0.48), (0.56, -0.92, 0.48), (0.44, -0.92, 1.18), (-0.44, -0.92, 1.18)],
            [(-0.50, -1.16, 0.54), (0.50, -1.16, 0.54), (0.36, -1.16, 1.12), (-0.36, -1.16, 1.12)],
        ],
        col,
        mats["graphite"],
        bevel=0.012,
        smooth=False,
    )

    # Multi-segment dark graphite sill rails framing the curved Canopy_Glass bubble
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        rail_secs = []
        for y, hw, z_base, _ in canopy_stations[1:]:
            rail_secs.append([
                (sgn * (hw - 0.03), y, z_base - 0.05),
                (sgn * (hw + 0.05), y, z_base - 0.03),
                (sgn * (hw + 0.05), y, z_base + 0.045),
                (sgn * (hw - 0.03), y, z_base + 0.035),
            ])
            if sgn < 0:
                rail_secs[-1] = list(reversed(rail_secs[-1]))
        make_loft(f"Canopy_Sill_{side}", rail_secs, col, mats["graphite"], bevel=0.006, smooth=False)

        # Canopy sill locking latch pins
        for idx, (ly, lhw, lzb) in enumerate(((1.15, 0.48, 0.25), (0.10, 0.68, 0.30), (-0.45, 0.64, 0.36))):
            make_box(
                f"Canopy_Latch_{side}_{idx+1}",
                (sgn * (lhw + 0.052), ly, lzb + 0.01),
                (0.022, 0.065, 0.022),
                col,
                mats["warm_grey"],
                bevel=0.003,
            )

    # Low-profile brow collar bar across front windshield sill
    make_loft(
        "Canopy_FrontBrow",
        [
            [(-0.28, 1.56, 0.22), (0.28, 1.56, 0.22), (0.22, 1.56, 0.32), (-0.22, 1.56, 0.32)],
            [(-0.46, 1.24, 0.25), (0.46, 1.24, 0.25), (0.38, 1.24, 0.35), (-0.38, 1.24, 0.35)],
        ],
        col,
        mats["graphite"],
        bevel=0.007,
        smooth=False,
    )

    # Tandem two-seat cockpit interior with bolsters, headrests & subtle console indicator dots
    make_box("Cockpit_Floor", (0.0, 0.22, 0.26), (0.94, 2.00, 0.12), col, mats["graphite"], bevel=0.012)
    make_box("Cockpit_Console", (0.0, 0.96, 0.42), (0.52, 0.32, 0.22), col, mats["graphite"], bevel=0.012)
    for idx, dx in enumerate((-0.14, 0.0, 0.14)):
        make_box(f"Cockpit_ConsoleDot_{idx+1}", (dx, 0.80, 0.48), (0.045, 0.022, 0.024), col, mats["amber"], bevel=0.002)

    for nm, by, bz, bh, seat_w in (("Pilot", 0.46, 0.40, 0.52, 0.44), ("Sensor", -0.30, 0.49, 0.58, 0.46)):
        make_box(f"Seat_{nm}_Base", (0.0, by, bz), (seat_w, 0.40, 0.16), col, mats["cockpit_seat"], bevel=0.014)
        make_box(f"Seat_{nm}_Back", (0.0, by - 0.20, bz + bh * 0.50), (seat_w, 0.14, bh), col, mats["cockpit_seat"], bevel=0.014, rot=(math.radians(-16.0), 0.0, 0.0))
        make_box(f"Seat_{nm}_Headrest", (0.0, by - 0.27, bz + bh + 0.05), (seat_w * 0.56, 0.12, 0.14), col, mats["graphite"], bevel=0.010, rot=(math.radians(-12.0), 0.0, 0.0))
        for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
            make_box(f"Seat_{nm}_Bolster_{side}", (sgn * (seat_w * 0.46), by - 0.12, bz + 0.18), (0.075, 0.26, 0.22), col, mats["graphite"], bevel=0.009)


def build_wings_and_fin(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Twin stubby swept-back anhedral wings — dark graphite core clad in separate flat beveled ivory armor plates
    # Root extends inward to X=0.94 m so wings seat solidly into the flat lower chine with zero gap.
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        root_x = 0.94
        tip_x = 3.14
        outer_x = tip_x - 0.12

        def _wing_sec(t: float) -> tuple[float, float, float, float, float, float]:
            xa = root_x + (outer_x - root_x) * t
            y_le = -1.08 + (-2.84 - (-1.08)) * t
            y_te = -3.08 + (-3.52 - (-3.08)) * t
            z_m = -0.44 + (-1.61 - (-0.44)) * t
            ht = 0.17 + (0.068 - 0.17) * t
            y_mid = y_le * 0.28 + y_te * 0.72
            return xa, y_le, y_mid, y_te, z_m, ht

        # 1. Inset dark graphite wing spar core (peeks through every plate seam gap)
        core_secs = []
        for t in (0.0, 1.0):
            xa, y_le, y_mid, y_te, z_m, ht = _wing_sec(t)
            ring = [
                (sgn * xa, y_le - 0.025, z_m),
                (sgn * xa, y_mid,        z_m + ht * 0.78),
                (sgn * xa, y_te + 0.020, z_m + ht * 0.36),
                (sgn * xa, y_te + 0.020, z_m - ht * 0.36),
                (sgn * xa, y_mid,        z_m - ht * 0.78),
            ]
            if sgn < 0:
                ring = list(reversed(ring))
            core_secs.append(ring)
        make_loft(f"Wing_Core_{side}", core_secs, col, mats["graphite"], bevel=0.006, smooth=False)

        # 2. Separate chordwise × spanwise flat ivory armor plates (top & bottom, inner/outer panels)
        span_bays = ((0.0, 0.48, "Inner"), (0.48, 1.0, "Outer"))
        for t0, t1, blabel in span_bays:
            x0, le0, md0, te0, z0, h0 = _wing_sec(t0)
            x1, le1, md1, te1, z1, h1 = _wing_sec(t1)
            # Top forward wedge plate
            make_armor_plate(
                f"Wing_Plate_TopFwd_{blabel}_{side}",
                [(sgn * x0, le0, z0), (sgn * x1, le1, z1), (sgn * x1, md1, z1 + h1), (sgn * x0, md0, z0 + h0)],
                (sgn * 0.45, 0.22, 0.86),
                col,
                mats["chalk"],
                gap=0.020,
                thickness=0.044,
                proud=0.012,
                bevel=0.007,
            )
            # Top aft plate
            make_armor_plate(
                f"Wing_Plate_TopAft_{blabel}_{side}",
                [(sgn * x0, md0, z0 + h0), (sgn * x1, md1, z1 + h1), (sgn * x1, te1, z1 + h1 * 0.45), (sgn * x0, te0, z0 + h0 * 0.45)],
                (sgn * 0.48, -0.25, 0.84),
                col,
                mats["chalk"],
                gap=0.020,
                thickness=0.044,
                proud=0.012,
                bevel=0.007,
            )
            # Bottom forward wedge plate
            make_armor_plate(
                f"Wing_Plate_BotFwd_{blabel}_{side}",
                [(sgn * x0, le0, z0), (sgn * x1, le1, z1), (sgn * x1, md1, z1 - h1), (sgn * x0, md0, z0 - h0)],
                (sgn * -0.45, 0.22, -0.86),
                col,
                mats["chalk"],
                gap=0.020,
                thickness=0.044,
                proud=0.012,
                bevel=0.007,
            )
            # Bottom aft plate
            make_armor_plate(
                f"Wing_Plate_BotAft_{blabel}_{side}",
                [(sgn * x0, md0, z0 - h0), (sgn * x1, md1, z1 - h1), (sgn * x1, te1, z1 - h1 * 0.45), (sgn * x0, te0, z0 - h0 * 0.45)],
                (sgn * -0.48, -0.25, -0.84),
                col,
                mats["chalk"],
                gap=0.020,
                thickness=0.044,
                proud=0.012,
                bevel=0.007,
            )

        # Seam latch pins along mid-span wing joint
        xs, les, mds, tes, zs, hs = _wing_sec(0.48)
        anhedral_rot = sgn * math.atan2(1.17, outer_x - root_x)
        for idx, (ly, lz_off) in enumerate(((les * 0.45 + mds * 0.55, hs * 0.72), (mds * 0.45 + tes * 0.55, hs * 0.80))):
            make_box(
                f"Wing_Latch_{side}_{idx+1}",
                (sgn * xs, ly, zs + lz_off + 0.012),
                (0.065, 0.036, 0.020),
                col,
                mats["warm_grey"],
                bevel=0.003,
                rot=(0.0, anhedral_rot, 0.0),
            )

        # Dark charcoal trailing-edge flap strip & actuator hinge blocks
        flap_secs = []
        for x_abs, y_f, y_b, z_m, ht in (
            (root_x + 0.08, -2.80, -3.22, -0.46, 0.10),
            (outer_x,       -3.36, -3.58, -1.61, 0.050),
        ):
            ring = [
                (sgn * x_abs, y_f, z_m + ht),
                (sgn * x_abs, y_b, z_m + ht * 0.65),
                (sgn * x_abs, y_b, z_m - ht * 0.65),
                (sgn * x_abs, y_f, z_m - ht),
            ]
            if sgn < 0:
                ring = list(reversed(ring))
            flap_secs.append(ring)
        make_loft(f"Wing_Flap_{side}", flap_secs, col, mats["slate"], bevel=0.007, smooth=False)

        for idx, ht_pos in enumerate((0.28, 0.72)):
            xh, _, _, teh, zh, hh = _wing_sec(ht_pos)
            make_box(
                f"Wing_Hinge_{side}_{idx+1}",
                (sgn * xh, teh + 0.04, zh),
                (0.055, 0.14, hh * 1.15),
                col,
                mats["graphite"],
                bevel=0.005,
                rot=(0.0, anhedral_rot, 0.0),
            )

        # Wingtip cap with amber nav light cleanly proud of outer edge
        tip_secs = []
        for x_abs, y_f, y_b, z_m, ht in (
            (outer_x,      -2.84, -3.52, -1.61, 0.068),
            (tip_x - 0.02, -2.90, -3.50, -1.64, 0.048),
        ):
            ring = [
                (sgn * x_abs, y_f, z_m + ht),
                (sgn * x_abs, y_b, z_m + ht),
                (sgn * x_abs, y_b, z_m - ht),
                (sgn * x_abs, y_f, z_m - ht),
            ]
            if sgn < 0:
                ring = list(reversed(ring))
            tip_secs.append(ring)
        make_loft(f"Wing_Tip_{side}", tip_secs, col, mats["graphite"], bevel=0.006, smooth=False)

        make_box(
            f"Wing_Light_{side}",
            (sgn * (tip_x - 0.03), -3.38, -1.64),
            (0.06, 0.20, 0.058),
            col,
            mats["amber"],
            bevel=0.006,
        )

    # Single centerline swept-back dorsal vertical tail fin — dark core + segmented flat beveled ivory armor plates
    def _fin_sec(t: float) -> tuple[float, float, float, float, float]:
        z = 0.88 + (2.25 - 0.88) * t
        y_le = -1.96 + (-4.02 - (-1.96)) * t
        y_te = -3.56 + (-4.17 - (-3.56)) * t
        hw = 0.28 + (0.055 - 0.28) * t
        y_mid = y_le * 0.35 + y_te * 0.65
        return z, y_le, y_mid, y_te, hw

    fin_core_secs = []
    for t in (0.0, 1.0):
        z, y_le, y_mid, y_te, hw = _fin_sec(t)
        hwc = hw * 0.72
        fin_core_secs.append([
            (0.0, y_le - 0.02, z),
            (hwc, y_mid, z),
            (hwc * 0.55, y_te + 0.015, z),
            (-hwc * 0.55, y_te + 0.015, z),
            (-hwc, y_mid, z),
        ])
    make_loft("Dorsal_Fin_Core", fin_core_secs, col, mats["graphite"], bevel=0.006, smooth=False)

    # Segmented ivory armor plates on both Port and Starboard flanks of the dorsal fin
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        for t0, t1, flabel in ((0.0, 0.38, "Root"), (0.38, 0.72, "Mid")):
            z0, le0, md0, te0, hw0 = _fin_sec(t0)
            z1, le1, md1, te1, hw1 = _fin_sec(t1)
            make_armor_plate(
                f"Fin_Plate_Fwd_{flabel}_{side}",
                [(0.0, le0, z0), (0.0, le1, z1), (sgn * hw1, md1, z1), (sgn * hw0, md0, z0)],
                (sgn * 0.94, 0.32, 0.14),
                col,
                mats["chalk"],
                gap=0.018,
                thickness=0.040,
                proud=0.012,
                bevel=0.007,
            )
            make_armor_plate(
                f"Fin_Plate_Aft_{flabel}_{side}",
                [(sgn * hw0, md0, z0), (sgn * hw1, md1, z1), (sgn * hw1 * 0.55, te1, z1), (sgn * hw0 * 0.55, te0, z0)],
                (sgn * 0.90, -0.40, 0.12),
                col,
                mats["chalk"],
                gap=0.018,
                thickness=0.040,
                proud=0.012,
                bevel=0.007,
            )
        # Upper peak unified flat plate (t=0.72..1.00) so peak has clean silhouette without sliver gaps
        z0, le0, md0, te0, hw0 = _fin_sec(0.72)
        z1, le1, md1, te1, hw1 = _fin_sec(1.00)
        make_armor_plate(
            f"Fin_Plate_Upper_{side}",
            [(0.0, le0, z0), (0.0, le1, z1), (sgn * hw1 * 0.8, md1, z1), (sgn * hw0, md0, z0)],
            (sgn * 0.94, 0.32, 0.14),
            col,
            mats["chalk"],
            gap=0.014,
            thickness=0.036,
            proud=0.011,
            bevel=0.006,
        )
        # Seam latch pins along horizontal fin plate breaks
        for idx, tl in enumerate((0.38, 0.72)):
            zl, lel, mdl, _, hwl = _fin_sec(tl)
            make_box(
                f"Fin_Latch_{side}_{idx+1}",
                (sgn * (hwl * 0.62 + 0.010), lel * 0.42 + mdl * 0.58, zl),
                (0.020, 0.075, 0.024),
                col,
                mats["warm_grey"],
                bevel=0.003,
            )

    # Dark charcoal trailing edge vent spine — flat 2-station wedge with 3 louver bars
    fin_te_secs = []
    for z, y_f, y_b, hw in (
        (0.90, -3.30, -3.64, 0.19),
        (2.14, -4.00, -4.15, 0.058),
    ):
        fin_te_secs.append([
            (-hw, y_f, z),
            ( hw, y_f, z),
            ( hw * 0.72, y_b, z),
            (-hw * 0.72, y_b, z),
        ])
    make_loft("Dorsal_Fin_Trail", fin_te_secs, col, mats["slate"], bevel=0.007, smooth=False)

    for idx, tz in enumerate((0.20, 0.44, 0.68)):
        zl = 0.90 + (2.14 - 0.90) * tz
        yb = -3.64 + (-4.15 - (-3.64)) * tz
        hwl = 0.19 + (0.058 - 0.19) * tz
        make_box(f"Fin_Louver_{idx+1}", (0.0, yb - 0.008, zl), (hwl * 1.45, 0.026, 0.045), col, mats["graphite"], bevel=0.003)

    # Crisp planar leading root fairing
    make_loft(
        "Dorsal_Fin_Root",
        [
            [(-0.14, -1.88, 0.96), (0.14, -1.88, 0.96), (0.09, -1.88, 1.11), (-0.09, -1.88, 1.11)],
            [(-0.22, -2.68, 0.88), (0.22, -2.68, 0.88), (0.12, -2.68, 1.18), (-0.12, -2.68, 1.18)],
        ],
        col,
        mats["graphite"],
        bevel=0.009,
        smooth=False,
    )

    # Amber tip marker light at rear peak of dorsal fin
    make_box("Dorsal_Fin_Light", (0.0, -4.08, 2.21), (0.095, 0.18, 0.072), col, mats["amber"], bevel=0.006)


def build_propulsion(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Single large cylindrical rear main engine: Y=-4.05..-6.00 (exhaust rim exact Y=-6.00, Z=0)
    # Tapered shroud profile measured directly from Port/Dorsal reference radii.
    def _shroud_r(y: float) -> float:
        pts = [
            (-4.05, 0.88),
            (-4.26, 0.94),
            (-4.52, 0.95),
            (-4.95, 0.90),
            (-5.40, 0.80),
            (-5.74, 0.68),
            (-5.92, 0.61),
            (-6.00, 0.56),
        ]
        for i in range(len(pts) - 1):
            y0, r0 = pts[i]
            y1, r1 = pts[i + 1]
            if y1 <= y <= y0:
                t = (y0 - y) / (y0 - y1)
                return r0 + (r1 - r0) * t
        return pts[-1][1]

    make_cyl_y(
        "Engine_Shroud_Outer",
        0.0,
        0.0,
        [
            (-4.24, _shroud_r(-4.24)),
            (-4.26, _shroud_r(-4.26)),
            (-4.52, _shroud_r(-4.52)),
            (-4.95, _shroud_r(-4.95)),
            (-5.40, _shroud_r(-5.40)),
            (-5.74, _shroud_r(-5.74)),
            (-5.92, _shroud_r(-5.92)),
            (-6.00, _shroud_r(-6.00)),
        ],
        col,
        mats["graphite"],
        segments=32,
        cap_end=False,
        smooth=True,
    )

    # Subtle brass/gold retaining band collar near front of shroud (st ~10.22..10.42 m) with 16 retaining notches
    make_ring_y("Engine_Brass_Collar", -4.22, -4.44, 0.88, 0.97, col, mats["brass"], segments=32)
    for i in range(16):
        ang = i * (2.0 * math.pi / 16.0) + math.pi / 16.0
        nx, nz = 0.968 * math.cos(ang), 0.968 * math.sin(ang)
        make_box(f"Engine_CollarNotch_{i+1}", (nx, -4.33, nz), (0.026, 0.14, 0.038), col, mats["graphite"], bevel=0.004, rot=(0.0, -ang, 0.0))

    # 8 tapered axial armor ribs lofted tightly along the converging shroud slope + brass fastener studs
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0)
        ca, sa = math.cos(ang), math.sin(ang)
        tx, tz = -sa, ca
        rib_secs = []
        for y, hw, protrude in (
            (-4.48, 0.085, 0.035),
            (-4.95, 0.078, 0.042),
            (-5.36, 0.068, 0.030),
        ):
            r_in = _shroud_r(y) - 0.04
            r_out = _shroud_r(y) + protrude
            rib_secs.append([
                (r_in * ca - hw * tx, y, r_in * sa - hw * tz),
                (r_in * ca + hw * tx, y, r_in * sa + hw * tz),
                (r_out * ca + hw * 0.72 * tx, y, r_out * sa + hw * 0.72 * tz),
                (r_out * ca - hw * 0.72 * tx, y, r_out * sa - hw * 0.72 * tz),
            ])
        make_loft(f"Engine_Rib_{i+1}", rib_secs, col, mats["slate"], bevel=0.008, smooth=False)
        r_stud = _shroud_r(-4.56) + 0.038
        make_box(f"Engine_RibStud_{i+1}", (r_stud * ca, -4.56, r_stud * sa), (0.024, 0.045, 0.032), col, mats["brass"], bevel=0.003, rot=(0.0, -ang, 0.0))

    # Tapered nozzle rim housing ending flush at Y = -6.00 m
    make_ring_y("Engine_Nozzle_Lip", -5.78, -6.00, 0.45, 0.59, col, mats["slate"], segments=32)

    # Recessed glowing cyan exhaust ring (flush behind rim, NO exhaust plume)
    make_ring_y("Engine_Cyan_Ring", -5.66, -5.94, 0.36, 0.49, col, mats["cyan"], segments=32)

    # 24 radial heat-shield vanes/louvers inside the cyan exhaust ring (per stern-study.png)
    for i in range(24):
        ang = i * (2.0 * math.pi / 24.0)
        rv = 0.405
        vx, vz = rv * math.cos(ang), rv * math.sin(ang)
        make_box(
            f"Engine_Vane_{i+1}",
            (vx, -5.88, vz),
            (0.145, 0.14, 0.016),
            col,
            mats["graphite"],
            bevel=0.002,
            rot=(0.0, -ang, 0.0),
        )

    # Dark inner turbine core recess
    make_cyl_y(
        "Engine_Inner_Core",
        0.0,
        0.0,
        [(-5.42, 0.38), (-5.80, 0.25)],
        col,
        mats["graphite"],
        segments=24,
    )
    make_cyl_y(
        "Engine_Core_Hub",
        0.0,
        0.0,
        [(-5.68, 0.13), (-5.84, 0.10)],
        col,
        mats["slate"],
        segments=16,
    )


def build_markings(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Paired diagonal vermilion stripes (st 7.87..9.12 m -> Y=-1.87..-3.12 m, forward-down / aft-up)
    # Kept cleanly below the sh_z shoulder break (~0.59 m) with proud offset clearing the +0.014 m armor plates.
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        for idx, y_off in enumerate((0.0, -0.34)):
            sections = []
            w_stripe = 0.23
            z_samples = (-0.42, -0.28, -0.18, -0.14, -0.09, 0.10, 0.34, 0.54)
            for z in z_samples:
                t = (z + 0.42) / (0.54 + 0.42)
                y_lead = -1.86 + y_off - 0.84 * t
                y_trail = y_lead - w_stripe
                x0 = _flank_x(y_lead, z)
                x1 = _flank_x(y_trail, z)
                proud_out = 0.058 if z < -0.10 else 0.046
                ring = [
                    (sgn * (x0 - 0.025), y_lead, z),
                    (sgn * (x0 + proud_out), y_lead, z),
                    (sgn * (x1 + proud_out), y_trail, z),
                    (sgn * (x1 - 0.025), y_trail, z),
                ]
                if sgn < 0:
                    ring = list(reversed(ring))
                sections.append(ring)
            make_loft(f"Stripe_{side}_{idx+1}", sections, col, mats["oxide"], bevel=0.003, smooth=False)

        # Three gold 5-pointed stars centered cleanly proud of the flat Armor_Aft_Shoulder_* plates
        for idx, sy in enumerate((-2.06, -2.49, -2.92)):
            sz = 0.74
            sx_lo = _flank_x(sy, sz - 0.05)
            sx_hi = _flank_x(sy, sz + 0.05)
            tilt = math.atan2(sx_lo - sx_hi, 0.10)
            sx = _flank_x(sy, sz) + 0.032
            star = make_star_mesh(f"Star_{side}_{idx+1}", 0.155, 0.064, 0.030, col, mats["insignia"])
            star.location = (sgn * sx, sy, sz)
            star.rotation_euler = (0.0, sgn * (-tilt), 0.0)


# ---------------------------------------------------------------------------
# Cameras, lighting & compositor (matching Hotaru / Kagerō registrations)
# ---------------------------------------------------------------------------

def aim_at(obj: bpy.types.Object, target: tuple[float, float, float]) -> None:
    direction = Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def setup_cameras_and_lighting(col: bpy.types.Collection) -> dict[str, tuple[bpy.types.Object, int, int]]:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 28
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = True

    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.22, 0.28, 0.38, 1.0)
    bg.inputs["Strength"].default_value = 0.85
    scene.world = world

    # Compositor: dark slate-navy studio backdrop + subtle fog glow
    scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    rl = tree.nodes.new("CompositorNodeRLayers")
    ao = tree.nodes.new("CompositorNodeAlphaOver")
    ao.inputs[1].default_value = (0.025, 0.040, 0.062, 1.0)
    glow = tree.nodes.new("CompositorNodeGlare")
    glow.glare_type = "FOG_GLOW"
    glow.quality = "HIGH"
    glow.threshold = 1.8
    glow.size = 6
    comp = tree.nodes.new("CompositorNodeComposite")
    tree.links.new(rl.outputs["Image"], ao.inputs[2])
    tree.links.new(ao.outputs[0], glow.inputs[0])
    tree.links.new(glow.outputs[0], comp.inputs[0])

    # 4-point studio area lights scaled for a 12 m scout
    light_specs = [
        ("Key_Light",    (-14.0,  14.0,  16.0), 4200.0, 9.0,  (1.0, 0.96, 0.90)),
        ("Fill_Light",   ( 16.0,   8.0,   7.0), 2000.0, 10.0, (0.72, 0.84, 1.0)),
        ("Rim_Aft",      (  8.0, -18.0,  11.0), 2600.0, 8.0,  (0.80, 0.90, 1.0)),
        ("Under_Bounce", ( -5.0,   4.0, -14.0), 1800.0, 10.0, (0.70, 0.78, 0.90)),
    ]
    for name, pos, energy, size, color in light_specs:
        ldata = bpy.data.lights.new(name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = pos
        aim_at(lobj, (0.0, -0.5, 0.0))
        link_obj(lobj, col)

    # Exact registered cameras from docs/models/suzume/README.md + Phase 3 detail close-ups
    cam_specs = {
        "Overview":     ((-15.0,  15.0,  9.5), (0.0, -0.2, 0.0),   13.0,   1600, 1000, None),
        "SensorDetail": (( -8.5,   9.6,  3.8), (-0.1, 2.75,-0.32),  4.6,   1600, 1000, None),
        "FlankDetail":  ((-11.5,  -2.0,  2.4), (0.0, -2.05,-0.02),  5.4,   1600, 1000, None),
        "SternDetail":  (( -6.8, -11.5,  2.8), (0.0, -5.00, 0.05),  4.0,   1600, 1000, None),
        "Drives":       ((-14.0, -14.5,  8.5), (0.0, -0.4, 0.0),   13.0,   1600, 1000, None),
        "Port":         ((-30.0,   0.000, 0.213), (0.0, 0.000, 0.213), 13.006, 1344, 756, "port-study.png"),
        "Starboard":    (( 30.0,   0.010, 0.213), (0.0, 0.010, 0.213), 13.006, 1344, 756, "starboard-study.png"),
        "Plan":         ((  0.000, 0.030, 30.0),  (0.0, 0.030, 0.0),   13.351, 1344, 756, "dorsal-study.png"),
        "Ventral":      ((  0.000, 0.035,-30.0),  (0.0, 0.035, 0.0),   13.340, 1344, 756, "ventral-study.png"),
        "Bow":          ((  0.000, 30.0,  0.687), (0.0, 0.0,   0.687),  7.070, 1152, 864, "bow-study.png"),
        "Stern":        ((  0.000,-30.0,  0.687), (0.0, 0.0,   0.687),  7.070, 1152, 864, "stern-study.png"),
    }
    cameras = {}
    for name, (loc, target, ortho_scale, w, h, bg_file) in cam_specs.items():
        cdata = bpy.data.cameras.new(name)
        cdata.type = "ORTHO"
        cdata.sensor_fit = "HORIZONTAL"
        cdata.ortho_scale = ortho_scale
        cdata.clip_end = 150.0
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
                bg_img.alpha = 0.40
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


def render_silhouettes(cameras: dict[str, tuple[bpy.types.Object, int, int]]) -> None:
    """Render solid opaque alpha silhouettes for Port and Plan to build clean outline overlays."""
    scene = bpy.context.scene
    orig_use_nodes = scene.use_nodes
    orig_samples = scene.cycles.samples
    canopy = bpy.data.objects.get("Canopy_Glass")
    orig_mat = canopy.data.materials[0] if (canopy and canopy.data.materials) else None
    opaque_mat = bpy.data.materials.get("Chalk")
    if canopy and opaque_mat:
        canopy.data.materials[0] = opaque_mat

    scene.use_nodes = False
    scene.cycles.samples = 1
    scene.render.film_transparent = True
    for cam_name, filename in (("Port", "sil-port.png"), ("Plan", "sil-plan.png")):
        cobj, w, h = cameras[cam_name]
        scene.camera = cobj
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.render.filepath = str(DOCS_OUT / filename)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered silhouette: {DOCS_OUT / filename}")

    if canopy and orig_mat:
        canopy.data.materials[0] = orig_mat
    scene.use_nodes = orig_use_nodes
    scene.cycles.samples = orig_samples


def main() -> None:
    clear_scene()
    mats = create_materials()

    c_hull = make_collection("01   Main hull")
    c_sens = make_collection("02   Sensors and canopy")
    c_aero = make_collection("03   Wings and dorsal fin")
    c_prop = make_collection("04   Propulsion")
    c_marks = make_collection("05   Markings")
    c_cams = make_collection("06   Review cameras and lighting")

    build_main_hull(c_hull, mats)
    build_sensors_and_canopy(c_sens, mats)
    build_wings_and_fin(c_aero, mats)
    build_propulsion(c_prop, mats)
    build_markings(c_marks, mats)

    cameras = setup_cameras_and_lighting(c_cams)

    bmin, bmax = measure_ship_bounds()
    dims = bmax - bmin
    print(f"Suzume blockout bounds: X=[{bmin.x:.3f}, {bmax.x:.3f}] Y=[{bmin.y:.3f}, {bmax.y:.3f}] Z=[{bmin.z:.3f}, {bmax.z:.3f}]")
    print(f"Dimensions: Length={dims.y:.3f} m, Beam={dims.x:.3f} m, Height={dims.z:.3f} m")

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"Saved (with packed references): {BLEND_OUT}")

    if "--no-render" in sys.argv:
        return

    stage = "assembly"
    only = None
    for arg in sys.argv:
        if arg.startswith("--stage="):
            stage = arg.split("=", 1)[1].strip() or "assembly"
        elif arg.startswith("--only="):
            only = {x.strip() for x in arg.split("=", 1)[1].split(",") if x.strip()}

    render_map = {
        "Overview": f"{stage}-overview.png",
        "SensorDetail": "assembly-sensor.png",
        "FlankDetail": "assembly-flank.png",
        "SternDetail": "assembly-stern-detail.png",
        "Port": f"{stage}-port.png",
        "Starboard": f"{stage}-starboard.png",
        "Plan": f"{stage}-plan.png",
        "Ventral": f"{stage}-ventral.png",
        "Bow": f"{stage}-bow.png",
        "Stern": f"{stage}-stern.png",
        "Drives": f"{stage}-drives.png",
    }
    scene = bpy.context.scene
    for cam_name, filename in render_map.items():
        if only is not None and cam_name not in only:
            continue
        if stage == "blockout" and cam_name in ("SensorDetail", "FlankDetail", "SternDetail") and only is None:
            continue
        cobj, w, h = cameras[cam_name]
        scene.camera = cobj
        scene.render.resolution_x = w
        scene.render.resolution_y = h
        scene.render.filepath = str(DOCS_OUT / filename)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered: {DOCS_OUT / filename}")

    if stage == "blockout" and (only is None or "Sil" in only):
        render_silhouettes(cameras)


if __name__ == "__main__":
    main()

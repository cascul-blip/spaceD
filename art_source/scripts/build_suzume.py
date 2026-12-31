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


def make_poly_mesh(
    name: str,
    points: list[Vector | tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    col: bpy.types.Collection,
    mats_list: list[bpy.types.Material],
    face_mat_indices: list[int] | None = None,
    bevel: float = 0.0,
    segments: int = 1,
    smooth: bool = False,
) -> bpy.types.Object:
    """Create a crisp faceted mesh with optional per-face material indices."""
    bm = bmesh.new()
    verts = [bm.verts.new(Vector(p)) for p in points]
    created_faces = []
    for f in faces:
        created_faces.append(bm.faces.new([verts[i] for i in f]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for m in mats_list:
        mesh.materials.append(m)
    if face_mat_indices is not None:
        for poly, midx in zip(mesh.polygons, face_mat_indices):
            poly.material_index = midx
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj, col)
    set_smooth(obj, smooth)
    if bevel > 0.0:
        add_bevel(obj, width=bevel, segments=segments, angle_deg=22.0)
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


def _chamfer_polygon(pts: list[Vector], cut: float) -> list[Vector]:
    """Cut every sharp corner of a polygon into a crisp flat 45-degree stealth facet (no rounding)."""
    if cut <= 0.0 or len(pts) < 3:
        return pts
    out: list[Vector] = []
    n = len(pts)
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_curr = pts[i]
        p_next = pts[(i + 1) % n]
        e_in = p_prev - p_curr
        e_out = p_next - p_curr
        l_in, l_out = e_in.length, e_out.length
        if l_in < 1e-4 or l_out < 1e-4:
            out.append(p_curr)
            continue
        # Only cut corners that are noticeably angled (< 155 deg)
        cos_a = max(-1.0, min(1.0, e_in.dot(e_out) / (l_in * l_out)))
        if cos_a < -0.90:
            out.append(p_curr)
            continue
        c_in = min(cut, l_in * 0.28)
        c_out = min(cut, l_out * 0.28)
        out.append(p_curr + e_in.normalized() * c_in)
        out.append(p_curr + e_out.normalized() * c_out)
    return out


def make_extruded_plate(
    name: str,
    pts: list[tuple[float, float, float]],
    outward_hint: tuple[float, float, float],
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    thickness: float = 0.065,
    proud: float = 0.025,
    inset: float = 0.0,
    bevel: float = 0.008,
    corner_cut: float = 0.0,
    edge_chamfer: float = 0.032,
) -> bpy.types.Object:
    """Build a solid, flat-faceted stealth armor plate with optional 45-deg corner cuts and sloped perimeter walls."""
    vs = [Vector(p) for p in pts]
    c = sum(vs, Vector((0.0, 0.0, 0.0))) / len(vs)
    # Newell normal for general N-gon
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(vs)):
        v0 = vs[i]
        v1 = vs[(i + 1) % len(vs)]
        n.x += (v0.y - v1.y) * (v0.z + v1.z)
        n.y += (v0.z - v1.z) * (v0.x + v1.x)
        n.z += (v0.x - v1.x) * (v0.y + v1.y)
    if n.length < 1e-6:
        n = Vector(outward_hint)
    n.normalize()
    if n.dot(Vector(outward_hint)) < 0.0:
        vs.reverse()
        n = -n

    # Project all vertices onto best-fit plane through centroid so the outer face is 100% razor-flat
    flat_vs = [v - n * (v - c).dot(n) for v in vs]
    if corner_cut > 0.0:
        flat_vs = _chamfer_polygon(flat_vs, corner_cut)
        c = sum(flat_vs, Vector((0.0, 0.0, 0.0))) / len(flat_vs)

    if inset > 0.0:
        adj_vs = []
        for v in flat_vs:
            d = v - c
            scale = max(0.75, 1.0 - inset / max(1e-4, d.length))
            adj_vs.append(c + d * scale)
        flat_vs = adj_vs

    # Inset the raised outer face inward by edge_chamfer so plate edges slope down ~45 deg into the hull
    if edge_chamfer > 0.0:
        front = []
        for v in flat_vs:
            d = v - c
            scale = max(0.68, 1.0 - edge_chamfer / max(1e-4, d.length))
            front.append(c + d * scale + n * proud)
    else:
        front = [v + n * proud for v in flat_vs]

    back = [v - n * thickness for v in flat_vs]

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


def make_faceted_star(
    name: str,
    center: Vector,
    normal: Vector,
    up_hint: Vector,
    radius: float,
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
) -> bpy.types.Object:
    """Akizuki-style 10-facet raised gold/bronze star crest with dark inlay border."""
    n = normal.normalized()
    # Project up_hint onto plane perpendicular to n
    up = (up_hint - n * up_hint.dot(n)).normalized()
    across = up.cross(n).normalized()
    verts: list[Vector] = []
    # 3 concentric rings: embedded base, outer dark rim, inner gold edge
    for scale, depth in ((1.02, -0.015), (1.00, 0.008), (0.84, 0.014)):
        for i in range(10):
            a = i * math.pi / 5.0
            r = radius * scale * (0.44 if i % 2 else 1.0)
            v = math.sin(a) * across + math.cos(a) * up
            verts.append(center + r * v + depth * n)
    # Raised faceted apex
    verts.append(center + 0.026 * n)

    faces: list[tuple[int, ...]] = [tuple(range(10))]
    mat_idx: list[int] = [0]  # 0=inlay_rim, 1=fleet_gold, 2=fleet_bronze
    for i in range(10):
        j = (i + 1) % 10
        faces.extend([
            (i, j, j + 10, i + 10),
            (10 + i, 10 + j, 20 + j, 20 + i),
            (20 + i, 20 + j, 30),
        ])
        mat_idx.extend([0, 0, 2 if i % 2 else 1])

    return make_poly_mesh(
        name,
        verts,
        faces,
        col,
        [mats["inlay_rim"], mats["fleet_gold"], mats["fleet_bronze"]],
        face_mat_indices=mat_idx,
        bevel=0.0,
        smooth=False,
    )


# ---------------------------------------------------------------------------
# Materials (Hoshi no Tami palette matching Akizuki / Hotaru)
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
        "chalk": make_material("Chalk", (0.78, 0.72, 0.63), roughness=0.50, metallic=0.05),
        "chalk_alt": make_material("Chalk secondary", (0.68, 0.63, 0.55), roughness=0.52, metallic=0.08),
        "warm_grey": make_material("Warm grey", (0.46, 0.42, 0.37), roughness=0.54, metallic=0.14),
        "slate": make_material("Slate", (0.14, 0.17, 0.21), roughness=0.48, metallic=0.28),
        "graphite": make_material("Graphite", (0.065, 0.080, 0.105), roughness=0.40, metallic=0.52),
        "dark_recess": make_material("Deep recess", (0.025, 0.032, 0.045), roughness=0.55, metallic=0.35),
        "brass": make_material("Brass", (0.52, 0.39, 0.20), roughness=0.36, metallic=0.72),
        "oxide": make_material("Oxide", (0.62, 0.075, 0.042), roughness=0.46, metallic=0.12),
        "inlay_rim": make_material("Inlay border", (0.074, 0.035, 0.020), roughness=0.44, metallic=0.22),
        "fleet_gold": make_material("Fleet gold", (0.96, 0.58, 0.05), roughness=0.30, metallic=0.34),
        "fleet_bronze": make_material("Fleet gold shadow", (0.58, 0.26, 0.018), roughness=0.36, metallic=0.40),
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
            (0.98, 0.56, 0.08),
            roughness=0.22,
            metallic=0.0,
            emission=(1.0, 0.58, 0.10),
            emission_strength=3.8,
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
# Hull cross-section interpolation (crisp stealth-fighter envelope)
# ---------------------------------------------------------------------------

def _hull_ring(y: float, w: float, z_bot: float, z_top: float, belly_f: float = 0.44, deck_f: float = 0.46, waist_z: float = -0.32) -> list[tuple[float, float, float]]:
    """Crisp flat-faceted 8-vertex polygonal armor cross-section (flat belly, lower chine, upper flank, flat deck)."""
    sh_z = waist_z + (z_top - waist_z) * 0.60
    return [
        (-w * belly_f, y, z_bot),
        ( w * belly_f, y, z_bot),
        ( w,           y, waist_z),
        ( w * 0.85,    y, sh_z),
        ( w * deck_f,  y, z_top),
        (-w * deck_f,  y, z_top),
        (-w * 0.85,    y, sh_z),
        (-w,           y, waist_z),
    ]


# Main hull reference envelope: bold straight stealth-fighter segments (NO curved interpolation).
# (Y, half-width, z_bot, z_top, waist_z, belly_f, deck_f)
# Y = 6.0 - station (m). Nominal span: whisker tips Y=+6.0, exhaust rim Y=-6.0.
HULL_STATIONS = [
    ( 2.15, 0.68, -0.78, -0.14, -0.46, 0.56, 0.60),  # st 3.85  recessed behind forked nose prongs
    ( 1.25, 1.05, -0.96,  0.26, -0.38, 0.46, 0.52),  # st 4.75  forward cheek break
    (-0.20, 1.32, -1.12,  0.54, -0.30, 0.44, 0.48),  # st 6.20  mid-canopy chine break
    (-1.35, 1.48, -1.24,  1.12, -0.20, 0.44, 0.46),  # st 7.35  widest stealth shoulder corner
    (-3.15, 1.24, -1.00,  0.96, -0.06, 0.46, 0.44),  # st 9.15  aft broadside facet break
    (-3.82, 0.96, -0.84,  0.76,  0.00, 0.50, 0.46),  # st 9.82  clean aft armor termination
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
    """Exact lateral surface coordinate X (positive) of the crisp 8-gon envelope at (y, z)."""
    w, zb, zt, wz, bf, df = _interp_station(y)
    sh_z = wz + (zt - wz) * 0.60
    if z >= sh_z:
        t = (z - sh_z) / max(1e-4, (zt - sh_z))
        return w * (0.85 + (df - 0.85) * t)
    if z >= wz:
        t = (z - wz) / max(1e-4, (sh_z - wz))
        return w * (1.00 - 0.15 * t)
    t = (z - zb) / max(1e-4, (wz - zb))
    return w * (bf + (1.00 - bf) * t)


# ---------------------------------------------------------------------------
# Sub-assemblies
# ---------------------------------------------------------------------------

def _plane_from_pts(pts: list[tuple[float, float, float]], outward_hint: tuple[float, float, float]) -> tuple[Vector, Vector]:
    """Compute centroid and verified outward unit normal for a planar polygon."""
    vs = [Vector(p) for p in pts]
    c = sum(vs, Vector((0.0, 0.0, 0.0))) / len(vs)
    n = Vector((0.0, 0.0, 0.0))
    for i in range(len(vs)):
        v0, v1 = vs[i], vs[(i + 1) % len(vs)]
        n.x += (v0.y - v1.y) * (v0.z + v1.z)
        n.y += (v0.z - v1.z) * (v0.x + v1.x)
        n.z += (v0.x - v1.x) * (v0.y + v1.y)
    if n.length < 1e-6:
        n = Vector(outward_hint)
    n.normalize()
    if n.dot(Vector(outward_hint)) < 0.0:
        n = -n
    return c, n


def _project_to_plane(pt: Vector, origin: Vector, normal: Vector) -> Vector:
    """Project point onto the plane (origin, normal) along the normal."""
    return pt - normal * (pt - origin).dot(normal)


def _ray_plane_x(y: float, z: float, origin: Vector, normal: Vector) -> float:
    """Solve for X on plane (origin, normal) at given (y, z)."""
    if abs(normal.x) < 1e-5:
        return origin.x
    return origin.x - ((y - origin.y) * normal.y + (z - origin.z) * normal.z) / normal.x


def build_main_hull(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> dict[str, tuple[Vector, Vector]]:
    """Build Suzume's dark structural inner chassis clad in bold overlapping stealth-fighter armor plates
    with recessed 3D carve-outs (cheek lamp bays, shoulder intakes, waist machinery pockets, aft recesses,
    and ventral keel/radiator bays). Returns exact outer plane equations for flush markings."""
    hull_planes: dict[str, tuple[Vector, Vector]] = {}

    # ------------------------------------------------------------------
    # 1. Inset dark structural inner chassis (recessed cleanly inside outer armor)
    # ------------------------------------------------------------------
    core_sections = []
    for (y, w, zb, zt, wz, bf, df) in HULL_STATIONS:
        # Extra inset at mid-canopy station (Y=-0.20) so the flat Armor_CanopyCheek clears cleanly
        w_scale = 0.81 if -0.50 < y < 0.20 else 0.88
        core_sections.append(_hull_ring(y, w * w_scale, zb + 0.055, zt - 0.050, bf, df, wz))
    make_loft("Hull_Chassis", core_sections, col, mats["graphite"], bevel=0.014, smooth=False)

    # Dark structural dorsal spine core under canopy & aft deck
    spine_sections = [
        _hull_ring( 1.86, 0.54,  0.00, 0.24, 0.72, 0.64, 0.12),
        _hull_ring( 1.15, 0.66,  0.14, 0.44, 0.70, 0.60, 0.28),
        _hull_ring(-0.95, 0.64,  0.35, 1.04, 0.68, 0.54, 0.74),
        _hull_ring(-1.45, 0.62,  0.55, 1.06, 0.68, 0.52, 0.88),
        _hull_ring(-3.10, 0.42,  0.56, 0.92, 0.72, 0.46, 0.78),
        _hull_ring(-3.78, 0.30,  0.54, 0.75, 0.72, 0.44, 0.68),
    ]
    make_loft("Hull_DorsalSpine", spine_sections, col, mats["slate"], bevel=0.009, smooth=False)

    # ------------------------------------------------------------------
    # 2. Bilateral stealth armor carapace & recessed mechanical carve-outs
    # ------------------------------------------------------------------
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        def _prong_x_out(yv: float) -> float:
            t = (2.88 - yv) / (2.88 - 1.25)
            return 0.71 + (1.03 - 0.71) * max(0.0, min(1.0, t))

        # --- A. Forward Nose Prongs (crisp stealth wedges over dark subframe) ---
        sub_secs = []
        for y, x_in, x_bot_out, x_top_out, zb, zt in (
            (2.83, 0.50, 0.66, 0.60, -0.61, -0.42),
            (1.25, 0.36, 0.90, 0.54, -0.88,  0.04),
        ):
            r = [
                (sgn * x_in,      y, zb),
                (sgn * x_bot_out, y, zb + 0.03),
                (sgn * x_top_out, y, zt - 0.03),
                (sgn * x_in,      y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            sub_secs.append(r)
        make_loft(f"Nose_Subframe_{side}", sub_secs, col, mats["graphite"], bevel=0.008, smooth=False)

        # Bold overhanging upper stealth prong cowl — tapers its top-outer edge inward across
        # two crisp stealth angles (Y=2.00 -> 1.56 -> 1.14) to merge seamlessly into Armor_CanopyCheek!
        up_secs = []
        for y, x_in, x_bot_out, x_top_out, zb, zt in (
            (2.88, 0.47, 0.71, 0.66, -0.485, -0.37),
            (2.00, 0.37, 0.88, 0.80, -0.410, -0.08),
            (1.56, 0.38, 0.98, 0.72, -0.370,  0.10),
            (1.14, 0.50, 1.04, 0.58, -0.335,  0.22),
        ):
            r = [
                (sgn * x_in,          y, zb),
                (sgn * x_bot_out,     y, zb + 0.015),
                (sgn * x_top_out,     y, zt - 0.018),
                (sgn * (x_in + 0.02), y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            up_secs.append(r)
        make_loft(f"Nose_Cowl_Upper_{side}", up_secs, col, mats["chalk"], bevel=0.009, smooth=False)

        # Lower chin prong wedge — tapers aft cleanly into the lower belly chine
        lo_secs = []
        for y, x_in, x_out, zb, zt in (
            (2.85, 0.48, 0.70, -0.65, -0.530),
            (1.52, 0.36, 0.92, -0.87, -0.680),
            (1.18, 0.42, 0.95, -0.92, -0.740),
        ):
            r = [
                (sgn * x_in,           y, zb),
                (sgn * (x_out - 0.03), y, zb + 0.025),
                (sgn * x_out,          y, zt - 0.010),
                (sgn * x_in,           y, zt),
            ]
            if sgn < 0:
                r = list(reversed(r))
            lo_secs.append(r)
        make_loft(f"Nose_Cowl_Lower_{side}", lo_secs, col, mats["chalk"], bevel=0.009, smooth=False)

        # Whisker socket frame & forward amber tip indicator
        make_box(
            f"Nose_SocketFrame_{side}",
            (sgn * 0.60, 2.86, -0.52),
            (0.22, 0.08, 0.20),
            col,
            mats["slate"],
            bevel=0.008,
        )
        make_box(
            f"Nose_TipLamp_{side}",
            (sgn * 0.715, 2.75, -0.520),
            (0.026, 0.085, 0.034),
            col,
            mats["amber"],
            bevel=0.004,
            rot=(0.0, 0.0, sgn * math.radians(-11.0)),
        )

        # --- Carve-Out 1: Deep Recessed Cheek Lamp & Sensor Bay ---
        ch_secs = []
        for y in (2.22, 1.32):
            px_out = _prong_x_out(y)
            ch_zs = (-0.76, -0.58, -0.42)
            outer_pts = [(sgn * (px_out - 0.015), y, z) for z in ch_zs]
            inner_pts = [(sgn * (px_out - 0.115), y, z) for z in reversed(ch_zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            ch_secs.append(r)
        make_loft(f"Cheek_Well_{side}", ch_secs, col, mats["dark_recess"], bevel=0.006, smooth=False)

        # Framed cheek housing, top/bottom rails & glowing recessed amber cheek lamp (flush inside bay)
        lamp_y = 1.84
        lx = _prong_x_out(lamp_y) - 0.018
        make_box(
            f"Cheek_Housing_{side}",
            (sgn * (lx - 0.028), 1.76, -0.60),
            (0.044, 0.68, 0.21),
            col,
            mats["slate"],
            bevel=0.006,
            rot=(0.0, 0.0, sgn * math.radians(-11.0)),
        )
        for tag, dz in (("Upper", 0.042), ("Lower", -0.042)):
            make_box(
                f"Cheek_Rail_{tag}_{side}",
                (sgn * (lx + 0.002), lamp_y, -0.61 + dz),
                (0.032, 0.28, 0.018),
                col,
                mats["graphite"],
                bevel=0.003,
                rot=(0.0, 0.0, sgn * math.radians(-11.0)),
            )
        make_box(
            f"Cheek_Lamp_{side}",
            (sgn * (lx + 0.008), lamp_y, -0.61),
            (0.028, 0.19, 0.046),
            col,
            mats["amber"],
            bevel=0.004,
            rot=(0.0, 0.0, sgn * math.radians(-11.0)),
        )
        for l_idx, ly in enumerate((1.58, 1.48, 1.38)):
            make_box(
                f"Cheek_Louver_{side}_{l_idx+1}",
                (sgn * (_prong_x_out(ly) - 0.014), ly, -0.58),
                (0.026, 0.042, 0.14),
                col,
                mats["graphite"],
                bevel=0.003,
                rot=(0.0, 0.0, sgn * math.radians(-11.0)),
            )
        # Flush recessed emitter port under forward nose prong (SC-01 cheek autocannon hint)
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

        # --- B. Forward-to-Mid Canopy Cheek Stealth Armor (chamfered corners + sloped 45° edges) ---
        cheek_top_pts = [
            (sgn * 0.56,  1.22,  0.24),
            (sgn * 1.05,  1.22, -0.34),
            (sgn * 1.41, -0.78, -0.24),
            (sgn * 0.76, -0.82,  0.64),
        ]
        make_extruded_plate(
            f"Armor_CanopyCheek_{side}",
            cheek_top_pts,
            (sgn * 0.72, 0.18, 0.67),
            col,
            mats["chalk"],
            thickness=0.105,
            proud=0.034,
            bevel=0.009,
            corner_cut=0.14,
            edge_chamfer=0.042,
        )

        # Forward lower flank strake tucked cleanly inside the CanopyCheek chine
        fwd_chine_pts = [
            (sgn * 1.00,  1.18, -0.36),
            (sgn * 0.94,  1.18, -0.76),
            (sgn * 1.11,  0.56, -0.80),
            (sgn * 1.17,  0.56, -0.34),
        ]
        make_extruded_plate(
            f"Armor_FwdFlank_{side}",
            fwd_chine_pts,
            (sgn * 0.92, 0.20, -0.32),
            col,
            mats["chalk"],
            thickness=0.075,
            proud=0.018,
            bevel=0.008,
            corner_cut=0.08,
            edge_chamfer=0.030,
        )

        # --- Carve-Out 2: Upper Trapezoidal Shoulder Intake Bay (cleanly behind CanopyCheek) ---
        sh_well_secs = []
        for y in (-0.84, -1.50):
            zs = (0.04, 0.50)
            outer_pts = [(sgn * (_flank_x(y, z) - 0.055), y, z) for z in zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.150), y, z) for z in reversed(zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            sh_well_secs.append(r)
        make_loft(f"Shoulder_Well_{side}", sh_well_secs, col, mats["dark_recess"], bevel=0.005, smooth=False)

        # Angled chamfered slate surround frame recessed inside the shoulder bay
        sh_frame_secs = []
        for y in (-0.86, -1.42):
            zs = (0.10, 0.44)
            outer_pts = [(sgn * (_flank_x(y, z) + 0.004), y, z) for z in zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.060), y, z) for z in reversed(zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            sh_frame_secs.append(r)
        make_loft(f"Shoulder_Frame_{side}", sh_frame_secs, col, mats["slate"], bevel=0.006, smooth=False)

        for j, vz in enumerate((0.15, 0.22, 0.29, 0.36)):
            vx = _flank_x(-1.14, vz) + 0.008
            make_box(
                f"Shoulder_Louver_{side}_{j+1}",
                (sgn * vx, -1.14, vz),
                (0.028, 0.48, 0.028),
                col,
                mats["graphite"],
                bevel=0.003,
                rot=(0.0, sgn * math.radians(18.0), 0.0),
            )

        # Stepped ceramic brow above the shoulder intake (chamfered corners merging into UpperShoulder)
        brow_pts = [
            (sgn * 0.76, -0.82, 0.64),
            (sgn * 1.18, -0.82, 0.42),
            (sgn * 1.25, -1.44, 0.54),
            (sgn * 0.68, -1.44, 1.11),
        ]
        make_extruded_plate(
            f"Armor_ShoulderBrow_{side}",
            brow_pts,
            (sgn * 0.62, 0.12, 0.78),
            col,
            mats["chalk"],
            thickness=0.085,
            proud=0.024,
            bevel=0.009,
            corner_cut=0.10,
            edge_chamfer=0.036,
        )

        # --- Carve-Out 3: Deep Mid-Hull Waist Machinery Bay (Y=+0.58..-1.24, Z=-0.94..-0.32) ---
        waist_well_secs = []
        for y in (0.60, -1.24):
            w_s, zb_s, _, wz_s, _, _ = _interp_station(y)
            zs = (zb_s + 0.16, wz_s - 0.06)
            outer_pts = [(sgn * (_flank_x(y, z) - 0.040), y, z) for z in zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.160), y, z) for z in reversed(zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            waist_well_secs.append(r)
        make_loft(f"Waist_Well_{side}", waist_well_secs, col, mats["dark_recess"], bevel=0.005, smooth=False)

        # Akizuki-style recessed waist machinery cassette, conduit rails & framed amber strip
        conduit_secs = []
        for y in (0.48, -1.10):
            zs = (-0.82, -0.48)
            outer_pts = [(sgn * (_flank_x(y, z) + 0.018), y, z) for z in zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.065), y, z) for z in reversed(zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            conduit_secs.append(r)
        make_loft(f"Waist_Conduit_{side}", conduit_secs, col, mats["slate"], bevel=0.007, smooth=False)

        # Horizontal dark rails framing the waist service light & louvered vents
        for tag, rz in (("Upper", -0.50), ("Lower", -0.79)):
            rx0 = _flank_x(0.45, rz) + 0.024
            rx1 = _flank_x(-1.05, rz) + 0.024
            r_mid_x = 0.5 * (rx0 + rx1)
            r_yaw = math.atan2(rx1 - rx0, 1.50)
            make_box(
                f"Waist_Rail_{tag}_{side}",
                (sgn * r_mid_x, -0.30, rz),
                (0.032, 1.52, 0.036),
                col,
                mats["graphite"],
                bevel=0.004,
                rot=(0.0, 0.0, sgn * (-r_yaw)),
            )

        # Segmented amber waist service lamps + dark radiator clasps (unobstructed between rails)
        for idx, ly in enumerate((0.18, -0.14)):
            lz = -0.64
            lx_p = _flank_x(ly, lz) + 0.036
            make_box(
                f"Waist_Lamp_{side}_{idx+1}",
                (sgn * lx_p, ly, lz),
                (0.026, 0.22, 0.044),
                col,
                mats["amber"],
                bevel=0.004,
                rot=(0.0, 0.0, sgn * math.radians(-8.0)),
            )
        for idx, ly in enumerate((-0.48, -0.68, -0.88)):
            lz = -0.65
            lx_p = _flank_x(ly, lz) + 0.032
            make_box(
                f"Waist_Vent_{side}_{idx+1}",
                (sgn * lx_p, ly, lz),
                (0.032, 0.13, 0.17),
                col,
                mats["graphite"],
                bevel=0.004,
                rot=(0.0, 0.0, sgn * math.radians(-8.0)),
            )

        # --- C. HERO UPPER SHOULDER CARAPACE (45° corner cuts + sloped perimeter bevels) ---
        sh_pts = [
            (sgn * 0.68, -1.38,  1.12),
            (sgn * 1.26, -1.38,  0.54),
            (sgn * 1.05, -3.15,  0.52),
            (sgn * 0.80, -3.70,  0.44),
            (sgn * 0.44, -3.70,  0.76),
            (sgn * 0.54, -3.15,  0.96),
        ]
        sh_proud = 0.026
        make_extruded_plate(
            f"Armor_UpperShoulder_{side}",
            sh_pts,
            (sgn * 0.60, -0.10, 0.80),
            col,
            mats["chalk"],
            thickness=0.090,
            proud=sh_proud,
            bevel=0.009,
            corner_cut=0.14,
            edge_chamfer=0.040,
        )
        sh_c, sh_n = _plane_from_pts(sh_pts, (sgn * 0.60, -0.10, 0.80))
        hull_planes[f"shoulder_{side}"] = (sh_c + sh_n * sh_proud, sh_n)

        # --- D. HERO BROADSIDE FLANK CARAPACE (45° corner cuts + sloped perimeter bevels) ---
        flank_pts = [
            (sgn * 1.27, -1.35,  0.53),
            (sgn * 1.48, -1.35, -0.20),
            (sgn * 1.24, -3.15, -0.08),
            (sgn * 0.96, -3.68,  0.02),
            (sgn * 0.81, -3.68,  0.43),
            (sgn * 1.06, -3.15,  0.51),
        ]
        fl_proud = 0.028
        make_extruded_plate(
            f"Armor_Broadside_{side}",
            flank_pts,
            (sgn * 0.95, -0.18, 0.22),
            col,
            mats["chalk"],
            thickness=0.095,
            proud=fl_proud,
            bevel=0.009,
            corner_cut=0.14,
            edge_chamfer=0.042,
        )
        fl_c, fl_n = _plane_from_pts(flank_pts, (sgn * 0.95, -0.18, 0.22))
        hull_planes[f"flank_{side}"] = (fl_c + fl_n * fl_proud, fl_n)

        # Akizuki-style restrained seam shoe & porcelain latch key at the aft edge (well clear of stripes!)
        shoe_y, shoe_z = -3.38, 0.22
        shoe_x = _ray_plane_x(shoe_y, shoe_z, fl_c + fl_n * fl_proud, fl_n)
        make_box(
            f"Broadside_Shoe_{side}",
            (shoe_x + sgn * 0.004, shoe_y, shoe_z),
            (0.024, 0.16, 0.055),
            col,
            mats["warm_grey"],
            bevel=0.004,
            rot=(0.0, 0.0, sgn * math.radians(14.0)),
        )
        make_box(
            f"Broadside_Key_{side}",
            (shoe_x + sgn * 0.014, shoe_y, shoe_z),
            (0.014, 0.11, 0.028),
            col,
            mats["chalk"],
            bevel=0.002,
            rot=(0.0, 0.0, sgn * math.radians(14.0)),
        )

        # --- E. Lower Aft Chine / Wing-Root Skirt Armor (chamfered 45° corners & sloped walls) ---
        skirt_pts = [
            (sgn * 1.47, -1.35, -0.22),
            (sgn * 0.65, -1.35, -1.20),
            (sgn * 0.56, -3.15, -0.98),
            (sgn * 0.48, -3.66, -0.82),
            (sgn * 0.95, -3.66, -0.02),
            (sgn * 1.23, -3.15, -0.10),
        ]
        sk_proud = 0.022
        make_extruded_plate(
            f"Armor_LowerSkirt_{side}",
            skirt_pts,
            (sgn * 0.65, -0.12, -0.75),
            col,
            mats["chalk"],
            thickness=0.085,
            proud=sk_proud,
            bevel=0.009,
            corner_cut=0.12,
            edge_chamfer=0.036,
        )
        sk_c, sk_n = _plane_from_pts(skirt_pts, (sgn * 0.65, -0.12, -0.75))
        hull_planes[f"skirt_{side}"] = (sk_c + sk_n * sk_proud, sk_n)

        # Forward ventral belly chine strake framing the recessed central keel bay (ventral-study.png)
        belly_fwd_pts = [
            (sgn * 0.94,  1.20, -0.78),
            (sgn * 0.48,  1.20, -0.95),
            (sgn * 0.62, -1.30, -1.20),
            (sgn * 1.14, -1.30, -0.84),
        ]
        make_extruded_plate(
            f"Armor_BellyStrake_Fwd_{side}",
            belly_fwd_pts,
            (sgn * 0.35, 0.05, -0.93),
            col,
            mats["chalk"],
            thickness=0.075,
            proud=0.018,
            bevel=0.008,
            corner_cut=0.12,
            edge_chamfer=0.034,
        )

        # --- Carve-Out 4: Aft Engine-Root Recessed Mechanical Flank Bay ---
        aft_bay_secs = []
        for y in (-3.50, -4.02):
            zs = (-0.52, 0.46)
            outer_pts = [(sgn * (_flank_x(y, z) - 0.020), y, z) for z in zs]
            inner_pts = [(sgn * (_flank_x(y, z) - 0.140), y, z) for z in reversed(zs)]
            r = outer_pts + inner_pts
            if sgn < 0:
                r = list(reversed(r))
            aft_bay_secs.append(r)
        make_loft(f"Aft_FlankBay_{side}", aft_bay_secs, col, mats["graphite"], bevel=0.008, smooth=False)

        # Recessed aft status lamp & stepped mechanical rib on the dark engine root
        make_box(
            f"Aft_StatusLamp_{side}",
            (sgn * 0.90, -3.86, 0.28),
            (0.032, 0.14, 0.036),
            col,
            mats["amber"],
            bevel=0.004,
            rot=(0.0, 0.0, sgn * math.radians(16.0)),
        )

    # ------------------------------------------------------------------
    # 3. Dorsal Deck Armor & Stepped Turtleback Service Hatches
    # ------------------------------------------------------------------
    dorsal_pts = [
        ( 0.66, -1.35, 1.12),
        (-0.66, -1.35, 1.12),
        (-0.44, -3.72, 0.76),
        ( 0.44, -3.72, 0.76),
    ]
    make_extruded_plate(
        "Armor_DorsalDeck",
        dorsal_pts,
        (0.0, -0.15, 0.98),
        col,
        mats["chalk"],
        thickness=0.080,
        proud=0.022,
        bevel=0.009,
        corner_cut=0.10,
        edge_chamfer=0.034,
    )

    # Stepped turtleback dorsal access hatch behind canopy (octagonal 45° corner cuts + sloped sides)
    tb_pts = [
        ( 0.44, -1.16, 1.14),
        (-0.44, -1.16, 1.14),
        (-0.34, -1.88, 1.12),
        ( 0.34, -1.88, 1.12),
    ]
    make_extruded_plate(
        "Turtleback_Hatch",
        tb_pts,
        (0.0, 0.0, 1.0),
        col,
        mats["chalk_alt"],
        thickness=0.055,
        proud=0.026,
        bevel=0.007,
        corner_cut=0.12,
        edge_chamfer=0.036,
    )
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(
            f"Turtleback_Latch_{side}",
            (sgn * 0.22, -1.52, 1.162),
            (0.042, 0.13, 0.022),
            col,
            mats["warm_grey"],
            bevel=0.003,
        )

    # ------------------------------------------------------------------
    # 4. Ventral Underside: Forward Chin Shield, Recessed Keel Bay, Cross-Bridge & Aft Radiator
    # ------------------------------------------------------------------
    keel_pts = [
        ( 2.08, 0.44, -0.84, -0.56, 0.72, 0.72, -0.70),
        (-1.20, 0.64, -1.25, -0.84, 0.72, 0.72, -1.04),
        (-3.10, 0.54, -1.09, -0.72, 0.74, 0.74, -0.90),
        (-3.76, 0.48, -0.90, -0.58, 0.74, 0.74, -0.74),
    ]
    make_loft("Hull_VentralKeel", [_hull_ring(*kp) for kp in keel_pts], col, mats["slate"], bevel=0.010, smooth=False)

    def _keel_z_bot(yv: float) -> float:
        for i in range(len(keel_pts) - 1):
            y0, y1 = keel_pts[i][0], keel_pts[i + 1][0]
            if y1 <= yv <= y0:
                t = (y0 - yv) / max(1e-6, (y0 - y1))
                return keel_pts[i][2] + (keel_pts[i + 1][2] - keel_pts[i][2]) * t
        return keel_pts[0][2] if yv > keel_pts[0][0] else keel_pts[-1][2]

    # Forward hexagonal ivory chin armor shield under nose/sensor bay (ventral-study.png)
    chin_pts = [
        ( 0.28,  2.26, _keel_z_bot(2.26) - 0.01),
        (-0.28,  2.26, _keel_z_bot(2.26) - 0.01),
        (-0.46,  1.25, _keel_z_bot(1.25) - 0.01),
        (-0.36,  0.58, _keel_z_bot(0.58) - 0.01),
        ( 0.36,  0.58, _keel_z_bot(0.58) - 0.01),
        ( 0.46,  1.25, _keel_z_bot(1.25) - 0.01),
    ]
    make_extruded_plate(
        "Ventral_ChinShield",
        chin_pts,
        (0.0, 0.12, -0.99),
        col,
        mats["chalk"],
        thickness=0.065,
        proud=0.024,
        bevel=0.008,
        corner_cut=0.08,
        edge_chamfer=0.032,
    )

    # Recessed dark structural keel conduits flanking the central keel bay (ventral-study.png)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_cyl_y(
            f"Keel_Conduit_{side}",
            sgn * 0.46,
            -1.08,
            [(0.55, 0.055), (-1.52, 0.062)],
            col,
            mats["graphite"],
            segments=10,
            smooth=False,
        )
        make_box(f"Keel_Dot_{side}", (sgn * 0.24, -1.42, _keel_z_bot(-1.42) - 0.016), (0.055, 0.12, 0.024), col, mats["amber"], bevel=0.004)

    # Stepped inspection hatches inside the recessed central keel bay
    for idx, (hy, hw, hl) in enumerate(((0.02, 0.50, 0.66), (-0.90, 0.54, 0.68))):
        kzb = _keel_z_bot(hy)
        pitch = math.atan2(_keel_z_bot(hy - 0.1) - _keel_z_bot(hy + 0.1), 0.2)
        make_box(f"Keel_Hatch_{idx+1}", (0.0, hy, kzb - 0.016), (hw, hl, 0.034), col, mats["graphite"], bevel=0.006, rot=(-pitch, 0.0, 0.0))
        make_box(f"Keel_Latch_{idx+1}", (0.0, hy + hl * 0.34, kzb - 0.034), (0.15, 0.065, 0.020), col, mats["warm_grey"], bevel=0.003, rot=(-pitch, 0.0, 0.0))

    # Mid-aft ivory ventral cross-bridge armor plate (ventral-study.png)
    bridge_pts = [
        ( 0.64, -1.62, _keel_z_bot(-1.62) - 0.01),
        (-0.64, -1.62, _keel_z_bot(-1.62) - 0.01),
        (-0.56, -2.62, _keel_z_bot(-2.62) - 0.01),
        ( 0.56, -2.62, _keel_z_bot(-2.62) - 0.01),
    ]
    make_extruded_plate(
        "Ventral_BridgePlate",
        bridge_pts,
        (0.0, -0.08, -0.99),
        col,
        mats["chalk"],
        thickness=0.065,
        proud=0.024,
        bevel=0.008,
        corner_cut=0.10,
        edge_chamfer=0.032,
    )
    br_pitch = math.atan2(_keel_z_bot(-2.50) - _keel_z_bot(-1.75), 0.75)
    make_box("Ventral_BridgeHatch", (0.0, -2.12, _keel_z_bot(-2.12) - 0.036), (0.42, 0.52, 0.024), col, mats["chalk_alt"], bevel=0.006, rot=(-br_pitch, 0.0, 0.0))

    # Aft framed ventral radiator bay with 6 cleanly exposed louver slats
    rad_pitch = math.atan2(_keel_z_bot(-3.65) - _keel_z_bot(-2.95), 0.70)
    rad_zc = _keel_z_bot(-3.32) + 0.072
    make_box("Ventral_Radiator", (0.0, -3.32, rad_zc), (0.72, 0.86, 0.14), col, mats["dark_recess"], bevel=0.009, rot=(-rad_pitch, 0.0, 0.0))
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(f"Ventral_RadRail_{side}", (sgn * 0.34, -3.32, _keel_z_bot(-3.32) - 0.016), (0.06, 0.84, 0.044), col, mats["slate"], bevel=0.005, rot=(-rad_pitch, 0.0, 0.0))
    for r_idx in range(6):
        ry = -2.98 - r_idx * 0.130
        rz = _keel_z_bot(ry) - 0.028
        make_box(f"Radiator_Slat_{r_idx+1}", (0.0, ry, rz), (0.58, 0.052, 0.028), col, mats["warm_grey"], bevel=0.004, rot=(-rad_pitch, 0.0, 0.0))

    # ------------------------------------------------------------------
    # 5. Aft dark mechanical collar (Y=-3.68..-4.24) meeting Engine_Shroud_Outer cleanly
    # ------------------------------------------------------------------
    make_cyl_y(
        "Aft_EngineCollar",
        0.0,
        0.0,
        [(-3.68, 0.82), (-3.86, 0.88), (-4.06, 0.90), (-4.24, 0.91)],
        col,
        mats["slate"],
        segments=16,
        smooth=False,
    )
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0) + math.pi / 8.0
        cx, cz = 0.89 * math.cos(ang), 0.89 * math.sin(ang)
        make_box(f"Aft_CollarLug_{i+1}", (cx, -3.98, cz), (0.065, 0.18, 0.065), col, mats["brass"], bevel=0.005, rot=(0.0, -ang, 0.0))

    return hull_planes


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
    # Twin stubby swept-back anhedral stealth wings — crisp faceted ceramic wedge with overlapping
    # leading-edge armor cuff, stepped root fairing collar, recessed dark flap & amber tip light.
    # Root extends inward to X=0.92 m so wings seat solidly into the lower skirt with zero gap.
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        root_x = 0.92
        tip_x = 3.14
        outer_x = tip_x - 0.12
        anhedral_rot = sgn * math.atan2(1.17, outer_x - root_x)

        def _wing_sec(t: float) -> tuple[float, float, float, float, float, float]:
            xa = root_x + (outer_x - root_x) * t
            y_le = -1.08 + (-2.84 - (-1.08)) * t
            y_te = -3.08 + (-3.52 - (-3.08)) * t
            z_m = -0.44 + (-1.61 - (-0.44)) * t
            ht = 0.17 + (0.068 - 0.17) * t
            y_mid = y_le * 0.34 + y_te * 0.66
            return xa, y_le, y_mid, y_te, z_m, ht

        # 1. Crisp stealth-faceted main ceramic wing wedge (single uninterrupted plane, NO tile grid!)
        wing_secs = []
        for t in (0.0, 1.0):
            xa, y_le, y_mid, y_te, z_m, ht = _wing_sec(t)
            ring = [
                (sgn * xa, y_le, z_m),
                (sgn * xa, y_mid, z_m + ht),
                (sgn * xa, y_te, z_m + ht * 0.45),
                (sgn * xa, y_te, z_m - ht * 0.45),
                (sgn * xa, y_mid, z_m - ht),
            ]
            if sgn < 0:
                ring = list(reversed(ring))
            wing_secs.append(ring)
        make_loft(f"Wing_Main_{side}", wing_secs, col, mats["chalk"], bevel=0.010, smooth=False)

        # 2. Overlapping raised leading-edge stealth armor cuff (gives crisp 3D stepped relief)
        le_secs = []
        for t in (0.04, 0.96):
            xa, y_le, y_mid, _, z_m, ht = _wing_sec(t)
            y_cuff = y_le * 0.48 + y_mid * 0.52
            ring = [
                (sgn * xa, y_le + 0.012, z_m),
                (sgn * xa, y_cuff, z_m + ht * 0.72),
                (sgn * xa, y_cuff - 0.06, z_m + ht * 0.50),
                (sgn * xa, y_cuff - 0.06, z_m - ht * 0.50),
                (sgn * xa, y_cuff, z_m - ht * 0.72),
            ]
            if sgn < 0:
                ring = list(reversed(ring))
            le_secs.append(ring)
        make_loft(f"Wing_LE_Cuff_{side}", le_secs, col, mats["chalk"], bevel=0.008, smooth=False)

        # 3. Stepped dark structural wing-root collar & actuator fairing (seats wing into hull skirt)
        root_secs = []
        for t, pad_y, pad_z in ((0.0, 0.08, 0.032), (0.14, 0.01, 0.016)):
            xa, y_le, y_mid, y_te, z_m, ht = _wing_sec(t)
            ring = [
                (sgn * xa, y_le + pad_y, z_m),
                (sgn * xa, y_mid, z_m + ht + pad_z),
                (sgn * xa, y_te - 0.05, z_m + ht * 0.55 + pad_z * 0.5),
                (sgn * xa, y_te - 0.05, z_m - ht * 0.55 - pad_z * 0.5),
                (sgn * xa, y_mid, z_m - ht - pad_z),
            ]
            if sgn < 0:
                ring = list(reversed(ring))
            root_secs.append(ring)
        make_loft(f"Wing_RootCollar_{side}", root_secs, col, mats["slate"], bevel=0.009, smooth=False)

        # Restrained Akizuki-style mid-span service latch shoe (top & bottom)
        xs, les, mds, tes, zs, hs = _wing_sec(0.54)
        for tag, z_sgn in (("Top", 1.0), ("Bot", -1.0)):
            make_box(
                f"Wing_Latch_{tag}_{side}",
                (sgn * xs, mds - 0.10, zs + z_sgn * (hs * 0.90)),
                (0.085, 0.042, 0.024),
                col,
                mats["warm_grey"],
                bevel=0.003,
                rot=(0.0, anhedral_rot, 0.0),
            )

        # 4. Dark charcoal trailing-edge flap strip & actuator hinge blocks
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

        for idx, ht_pos in enumerate((0.30, 0.72)):
            xh, _, _, teh, zh, hh = _wing_sec(ht_pos)
            make_box(
                f"Wing_Hinge_{side}_{idx+1}",
                (sgn * xh, teh + 0.04, zh),
                (0.060, 0.15, hh * 1.18),
                col,
                mats["graphite"],
                bevel=0.005,
                rot=(0.0, anhedral_rot, 0.0),
            )

        # 5. Wingtip cap with glowing amber nav light cleanly proud of outer edge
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

    # Single centerline swept-back dorsal vertical tail fin — clean stealth wedge with one stepped
    # upper armor break, dark structural root scoop, recessed trailing louvers & amber tip beacon.
    def _fin_sec(t: float) -> tuple[float, float, float, float, float]:
        z = 0.88 + (2.25 - 0.88) * t
        y_le = -1.96 + (-4.02 - (-1.96)) * t
        y_te = -3.56 + (-4.17 - (-3.56)) * t
        hw = 0.28 + (0.055 - 0.28) * t
        y_mid = y_le * 0.36 + y_te * 0.64
        return z, y_le, y_mid, y_te, hw

    # Lower main stealth fin carapace (t=0.0..0.64) + upper stepped peak cap (t=0.65..1.00)
    for nm, t0, t1, hw_scale in (
        ("Dorsal_Fin_Lower", 0.00, 0.635, 1.00),
        ("Dorsal_Fin_Upper", 0.655, 1.00, 0.94),
    ):
        secs = []
        for t in (t0, t1):
            z, y_le, y_mid, y_te, hw = _fin_sec(t)
            hws = hw * hw_scale
            secs.append([
                (0.0, y_le, z),
                (hws, y_mid, z),
                (hws * 0.58, y_te + 0.04, z),
                (-hws * 0.58, y_te + 0.04, z),
                (-hws, y_mid, z),
            ])
        make_loft(nm, secs, col, mats["chalk"], bevel=0.009, smooth=False)

    # Dark internal core visible in the crisp stepped architectural joint at t=0.64
    fin_core_secs = []
    for t in (0.05, 0.96):
        z, y_le, y_mid, y_te, hw = _fin_sec(t)
        hwc = hw * 0.78
        fin_core_secs.append([
            (0.0, y_le - 0.02, z),
            (hwc, y_mid, z),
            (hwc * 0.55, y_te + 0.02, z),
            (-hwc * 0.55, y_te + 0.02, z),
            (-hwc, y_mid, z),
        ])
    make_loft("Dorsal_Fin_Core", fin_core_secs, col, mats["graphite"], bevel=0.006, smooth=False)

    # Subtle side armor cheek relief plates on lower fin & latch pin at upper break
    z_br, le_br, md_br, _, hw_br = _fin_sec(0.645)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(
            f"Fin_Latch_{side}",
            (sgn * (hw_br * 0.72), le_br * 0.40 + md_br * 0.60, z_br),
            (0.026, 0.09, 0.028),
            col,
            mats["warm_grey"],
            bevel=0.003,
        )

    # Dark charcoal trailing edge vent spine — flat 2-station wedge with 5 crisp louver bars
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

    for idx, tz in enumerate((0.14, 0.30, 0.46, 0.62, 0.78)):
        zl = 0.90 + (2.14 - 0.90) * tz
        yb = -3.64 + (-4.15 - (-3.64)) * tz
        hwl = 0.19 + (0.058 - 0.19) * tz
        make_box(f"Fin_Louver_{idx+1}", (0.0, yb - 0.008, zl), (hwl * 1.45, 0.026, 0.036), col, mats["graphite"], bevel=0.003)

    # Crisp planar leading root intake fairing & dark scoop recess (port-study.png / dorsal-study.png)
    make_loft(
        "Dorsal_Fin_Root",
        [
            [(-0.15, -1.86, 0.96), (0.15, -1.86, 0.96), (0.10, -1.86, 1.14), (-0.10, -1.86, 1.14)],
            [(-0.24, -2.72, 0.88), (0.24, -2.72, 0.88), (0.13, -2.72, 1.22), (-0.13, -2.72, 1.22)],
        ],
        col,
        mats["graphite"],
        bevel=0.009,
        smooth=False,
    )
    make_box("Dorsal_Fin_Scoop", (0.0, -1.87, 1.07), (0.15, 0.05, 0.08), col, mats["dark_recess"], bevel=0.004)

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


def build_markings(
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
    hull_planes: dict[str, tuple[Vector, Vector]],
) -> None:
    """Place Akizuki-style dark-bordered vermilion recognition stripes and 10-facet gold/bronze
    stars mathematically flush on the uninterrupted planar broadside and upper shoulder armor."""
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        fl_o, fl_n = hull_planes[f"flank_{side}"]
        sk_o, sk_n = hull_planes[f"skirt_{side}"]
        sh_o, sh_n = hull_planes[f"shoulder_{side}"]

        # 1. Paired diagonal vermilion stripes with dark inlay borders (st 7.87..9.12 m -> Y=-1.87..-3.12 m)
        w_stripe = 0.22
        rim_w = 0.016
        for idx, y_off in enumerate((0.0, -0.34)):
            pts: list[Vector] = []
            faces: list[tuple[int, ...]] = []
            f_mats: list[int] = []  # 0=inlay_rim, 1=oxide
            # Sample across lower skirt -> waist crease -> broadside flank cleanly
            samples = [
                (-0.36, sk_o, sk_n),
                (-0.18, fl_o, fl_n),
                ( 0.14, fl_o, fl_n),
                ( 0.45, fl_o, fl_n),
            ]
            for z, po, pn in samples:
                t = (z + 0.36) / (0.45 + 0.36)
                y_lead = -1.94 + y_off - 0.72 * t
                # 6-point ribbon cross-section matching Akizuki's main_hull.py ribbon()
                for dy, depth in (
                    (0.0, -0.012),
                    (0.0,  0.009),
                    (-rim_w, 0.009),
                    (-(w_stripe - rim_w), 0.009),
                    (-w_stripe, 0.009),
                    (-w_stripe, -0.012),
                ):
                    yv = y_lead + dy
                    xv = _ray_plane_x(yv, z, po, pn)
                    p_surf = Vector((xv, yv, z)) + pn * depth
                    pts.append(p_surf)

            faces.append(tuple(range(6)))
            f_mats.append(0)
            for a in range(0, len(pts) - 6, 6):
                for j in range(6):
                    i = a + j
                    k = a + (j + 1) % 6
                    if sgn > 0:
                        faces.append((i, k, k + 6, i + 6))
                    else:
                        faces.append((k, i, i + 6, k + 6))
                    f_mats.append(1 if j == 2 else 0)
            faces.append(tuple(range(len(pts) - 6, len(pts))))
            f_mats.append(0)

            make_poly_mesh(
                f"Stripe_{side}_{idx+1}",
                pts,
                faces,
                col,
                [mats["inlay_rim"], mats["oxide"]],
                face_mat_indices=f_mats,
                bevel=0.0,
                smooth=False,
            )

        # 2. Three Akizuki-style 10-facet gold/bronze stars with dark inlay borders on Armor_UpperShoulder
        for idx, sy in enumerate((-2.02, -2.47, -2.92)):
            sz = 0.77 - idx * 0.03
            sx = _ray_plane_x(sy, sz, sh_o, sh_n)
            center = Vector((sx, sy, sz))
            make_faceted_star(
                f"Star_{side}_{idx+1}",
                center,
                sh_n,
                Vector((0.0, 0.0, 1.0)),
                0.155,
                col,
                mats,
            )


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

    hull_planes = build_main_hull(c_hull, mats)
    build_sensors_and_canopy(c_sens, mats)
    build_wings_and_fin(c_aero, mats)
    build_propulsion(c_prop, mats)
    build_markings(c_marks, mats, hull_planes)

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

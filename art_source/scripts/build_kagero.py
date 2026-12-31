"""Build the CV-01 Kagerō (75 m assault corvette) Phase 2 blockout in Blender.

Run from the repository root:
    blender -b --python-exit-code 1 -P art_source/scripts/build_kagero.py

Produces:
    - art_source/kagero.blend
    - docs/models/kagero/blockout-{overview,port,plan,bow,stern,drives}.png
"""

from __future__ import annotations

import math
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
BLEND_OUT = ROOT / "art_source" / "kagero.blend"
DOCS_OUT = ROOT / "docs" / "models" / "kagero"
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


def set_flat_or_smooth(obj: bpy.types.Object, smooth: bool = False) -> None:
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = smooth


def add_bevel(obj: bpy.types.Object, width: float = 0.25, segments: int = 1, angle_deg: float = 30.0) -> None:
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(angle_deg)
    mod.use_clamp_overlap = True


# ---------------------------------------------------------------------------
# Materials (Hoshi no Tami palette matching Hotaru)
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
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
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
    bevel: float = 0.2,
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
    bevel: float = 0.2,
    cap_ends: bool = True,
) -> bpy.types.Object:
    """Create a closed lofted solid from ordered 3D ring sections of equal vertex count."""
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


def make_extruded_poly_x(
    name: str,
    yz_points: list[tuple[float, float]],
    x0: float,
    x1: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
    bevel: float = 0.2,
) -> bpy.types.Object:
    """Extrude a 2D (Y, Z) polygon from x0 to x1."""
    r0 = [(x0, y, z) for y, z in yz_points]
    r1 = [(x1, y, z) for y, z in yz_points]
    return make_loft(name, [r0, r1], col, mat, bevel=bevel)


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
    """Create a cylinder/frustum aligned along Y (from y0 to y1)."""
    bm = bmesh.new()
    ring0 = []
    ring1 = []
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
        # Hollow bore at y1 (front muzzle)
        inner1 = []
        inner_back = []
        bore_depth = min(3.5, abs(y1 - y0) * 0.4)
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
    obj = create_mesh_obj(name, bm, col, mat)
    return obj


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
    length = axis.length
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=sides,
        radius1=r0,
        radius2=r1,
        depth=length,
    )
    rot = axis.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    mid = (v0 + v1) * 0.5
    bmesh.ops.transform(bm, matrix=Matrix.Translation(mid) @ rot, verts=bm.verts)
    return create_mesh_obj(name, bm, col, mat)


def make_star_mesh(
    name: str,
    outer_r: float,
    inner_r: float,
    thickness: float,
    col: bpy.types.Collection,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    """Create a 5-pointed star in the Y-Z plane, extruded slightly along X."""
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


# ---------------------------------------------------------------------------
# Ship assembly builders (75.0 m length, Y in [-37.5, +37.5], Z keel = 0)
# ---------------------------------------------------------------------------

def build_keel_and_machinery(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # 1. Central structural inner hull core (recessed dark Slate core)
    # Recessed upward on the underside (z0 = 2.4) so the lower armor skirts and keel braces create real 3D depth!
    core_sections = []
    stations = [
        (-24.0, 7.6,  2.8, 14.6, 2.0),
        (-16.0, 9.6,  2.4, 15.2, 2.2),
        (16.0,  10.4, 2.4, 15.4, 2.4),
        (24.0,  8.8,  2.8, 14.6, 2.0),
    ]
    for y, hw, z0, z1, ch in stations:
        ring = [
            (-hw + ch, y, z0),
            (hw - ch, y, z0),
            (hw, y, z0 + ch),
            (hw, y, z1 - ch),
            (hw - ch, y, z1),
            (-hw + ch, y, z1),
            (-hw, y, z1 - ch),
            (-hw, y, z0 + ch),
        ]
        core_sections.append(ring)
    make_loft("Hull_Core", core_sections, col, mats["slate"], bevel=0.18)

    # 2. SCULPTED VENTRAL (BOTTOM) KEEL TRENCH — height variation, stepped spine, diagonal braces, hatches
    # Tapered recessed keel trench floor (sits higher at Z=2.15 so outer armor skirts frame it cleanly)
    trench_secs = [
        [(-5.4, -18.5, 2.0), (5.4, -18.5, 2.0), (6.2, -18.5, 3.0), (-6.2, -18.5, 3.0)],
        [(-6.6, -8.0,  2.0), (6.6, -8.0,  2.0), (7.4, -8.0,  3.0), (-7.4, -8.0,  3.0)],
        [(-6.6, 12.0,  2.0), (6.6, 12.0,  2.0), (7.4, 12.0,  3.0), (-7.4, 12.0,  3.0)],
        [(-5.0, 21.0,  2.1), (5.0, 21.0,  2.1), (5.8, 21.0,  3.0), (-5.8, 21.0,  3.0)],
    ]
    make_loft("Ventral_Trench_Floor", trench_secs, col, mats["graphite"], bevel=0.10)

    # Raised central longitudinal armored keel spine (steps down to Z=1.35)
    make_box("Ventral_Central_Spine", (0.0, 1.5, 1.75), (4.6, 36.0, 0.9), col, mats["slate"], bevel=0.12)
    # Segmented armored ventral service hatches along the central spine (proud at Z=1.15)
    for idx, (yc, yl) in enumerate(((13.5, 6.2), (4.5, 7.6), (-4.5, 7.2), (-12.5, 5.2))):
        make_box(f"Ventral_Hatch_{idx+1}", (0.0, yc, 1.40), (3.4, yl, 0.55), col, mats["warm_grey"], bevel=0.08)

    # Transverse structural bulkhead ribs across the keel trench
    for yb in (-16.5, -8.5, 9.5, 18.0):
        make_box(f"Ventral_Bulkhead_{yb:+.0f}", (0.0, yb, 1.65), (12.8, 1.35, 0.95), col, mats["slate"], bevel=0.08)

    # Heavy diagonal structural cross-braces angling from central spine to outer lower skirts (from ventral-study.png)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        # Forward & aft V-braces
        make_rod(
            f"Ventral_DiagBrace_Fwd_{side}",
            (sgn * 2.2, 5.5, 1.55),
            (sgn * 7.2, 9.5, 1.55),
            0.55, 0.55, col, mats["warm_grey"], sides=6,
        )
        make_rod(
            f"Ventral_DiagBrace_Aft_{side}",
            (sgn * 2.2, -4.5, 1.55),
            (sgn * 7.2, -8.5, 1.55),
            0.55, 0.55, col, mats["warm_grey"], sides=6,
        )
        # Longitudinal side stringers inside the keel trench
        make_box(f"Ventral_Stringer_{side}", (sgn * 5.2, 1.0, 1.75), (1.1, 32.0, 0.7), col, mats["slate"], bevel=0.06)
        # Recessed mechanical radiator vent grilles & maintenance boxes in the outer pockets
        for yv in (13.8, 0.5, -12.5):
            make_box(f"Ventral_VentBox_{side}_{yv:+.0f}", (sgn * 5.2, yv, 1.55), (2.4, 3.6, 0.65), col, mats["graphite"], bevel=0.06)
            for k in range(-2, 3):
                make_box(
                    f"Ventral_VentFin_{side}_{yv:+.0f}_{k+2}",
                    (sgn * 5.2, yv + k * 0.55, 1.25),
                    (1.9, 0.22, 0.25),
                    col,
                    mats["warm_grey"],
                    bevel=0.02,
                )
        # Recessed warm amber ventral marker lights tucked along inner edge of lower armor skirt
        for yl in (15.0, 0.5, -14.0):
            make_box(
                f"Ventral_Lamp_{side}_{yl:+.0f}",
                (sgn * 7.0, yl, 1.55),
                (0.75, 1.8, 0.35),
                col,
                mats["amber"],
                bevel=0.03,
            )

    # 3. DETAILED AFT ENGINE CORE & STERN MECHANICAL SPINE (narrower for closer engines!)
    make_box("Aft_Engine_Core", (0.0, -25.0, 8.8), (7.4, 17.5, 11.8), col, mats["slate"], bevel=0.18)
    make_box("Stern_Central_Bulkhead", (0.0, -33.0, 8.8), (5.8, 4.2, 12.6), col, mats["graphite"], bevel=0.14)

    # Raised aft armored tail cap peeking between the rear engine pods (matches dorsal & ventral studies)
    tail_secs = [
        [(-2.6, -30.5, 4.2), (2.6, -30.5, 4.2), (3.0, -30.5, 13.4), (-3.0, -30.5, 13.4)],
        [(-2.0, -34.8, 4.8), (2.0, -34.8, 4.8), (2.3, -34.8, 12.8), (-2.3, -34.8, 12.8)],
    ]
    make_loft("Stern_Tail_Housing", tail_secs, col, mats["slate"], bevel=0.14)
    make_box("Stern_Tail_Cap", (0.0, -35.2, 8.8), (2.8, 1.4, 4.8), col, mats["warm_grey"], bevel=0.12)

    # Dorsal & ventral recessed radiator heat-sink bays between the engines (Y = -20 to -26)
    for face, z_bay, z_fin in (("Dorsal", 14.5, 15.0), ("Ventral", 3.1, 2.6)):
        make_box(f"Aft_Radiator_Well_{face}", (0.0, -23.0, z_bay), (5.2, 6.2, 0.9), col, mats["graphite"], bevel=0.06)
        for i in range(-4, 5):
            make_box(
                f"Aft_Radiator_Fin_{face}_{i+4}",
                (0.0, -23.0 + i * 0.62, z_fin),
                (4.4, 0.28, 0.45),
                col,
                mats["warm_grey"],
                bevel=0.02,
            )

    # Stern central structural cross-frame, vertical recessed vent ladder, and service hatch
    make_box("Stern_Cross_Bar", (0.0, -34.8, 8.8), (11.4, 1.3, 2.1), col, mats["slate"], bevel=0.10)
    make_box("Stern_Center_Hub", (0.0, -35.55, 8.8), (2.4, 1.1, 2.5), col, mats["warm_grey"], bevel=0.08)
    make_box("Stern_Vert_Pillar", (0.0, -34.9, 8.8), (2.2, 1.2, 13.0), col, mats["graphite"], bevel=0.08)
    for i in range(-6, 7):
        if abs(i) <= 1:
            continue
        make_box(f"Stern_Ladder_Rung_{i+6}", (0.0, -35.55, 8.8 + i * 0.85), (1.5, 0.28, 0.30), col, mats["warm_grey"], bevel=0.02)
    make_box("Stern_Lower_Hatch", (0.0, -35.55, 4.3), (2.2, 0.55, 2.2), col, mats["chalk"], bevel=0.08)

    # Paired heavy coolant/fuel conduits curving from central spine into each of the 4 engine nacelles (from stern-study.png)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        for tier, tz, dz in (("Upper", 12.6, 1.0), ("Lower", 5.0, -1.0)):
            # Vertical manifold pipe along stern spine
            make_rod(
                f"Stern_Pipe_Vert_{side}_{tier}",
                (sgn * 2.1, -34.8, 8.8 + dz * 1.1),
                (sgn * 2.1, -34.8, tz),
                0.38, 0.38, col, mats["warm_grey"], sides=8,
            )
            # Horizontal feed pipe entering nacelle housing
            make_rod(
                f"Stern_Pipe_Horiz_{side}_{tier}",
                (sgn * 2.1, -34.8, tz),
                (sgn * 4.4, -34.2, tz),
                0.38, 0.38, col, mats["warm_grey"], sides=8,
            )
        # Dorsal & ventral fore-aft engine feed pipes running from mid-hull to engine core
        for face, pz in (("Dorsal", 14.9), ("Ventral", 2.7)):
            make_rod(
                f"Aft_Conduit_{face}_{side}",
                (sgn * 2.2, -17.5, pz),
                (sgn * 2.2, -31.5, pz),
                0.36, 0.36, col, mats["warm_grey"], sides=8,
            )

    # Stern amber service lights
    for x_l, z_l in ((0.0, 14.8), (-2.1, 8.8), (2.1, 8.8), (0.0, 2.4)):
        make_box(f"Stern_Lamp_{x_l:+.1f}_{z_l:.1f}", (x_l, -35.65, z_l), (1.1, 0.3, 0.42), col, mats["amber"], bevel=0.04)

    # 4. Recessed lower flank structural galleries & amber deck strips (both sides)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(
            f"Lower_Truss_{side}",
            (sgn * 10.6, -7.5, 4.9),
            (3.4, 21.0, 4.6),
            col,
            mats["slate"],
            bevel=0.12,
        )
        # Exposed structural diagonal truss ribs along lower recessed flank
        for y_rib in (-15.5, -11.0, -6.5):
            make_box(f"Lower_Truss_Rib_{side}_{y_rib:+.0f}", (sgn * 12.2, y_rib, 4.9), (0.6, 0.9, 4.4), col, mats["graphite"], bevel=0.05)
        # Amber viewport strips along lower recessed flank
        for y_l, z_l, w_l, x_l in (
            (-13.5, 6.2, 2.8, 12.25),
            (-13.5, 3.2, 2.2, 12.25),
            (-1.5,  2.5, 2.6, 11.4),
        ):
            make_box(
                f"Flank_Lights_{side}_{y_l:+.0f}_{z_l:.1f}",
                (sgn * x_l, y_l, z_l),
                (0.45, w_l, 0.50),
                col,
                mats["amber"],
                bevel=0.03,
            )


def build_forward_weapons(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # 1. SOLID CENTRAL VERTICAL ARMORED PROW SPINE (divides left & right gun pairs)
    # Matches bow-study.png: wider beveled dorsal brow & ventral chin, pinched waist between the 4 close-set guns
    upper_prow_sections = []
    for y, hwt, hwb, zb, zt in (
        (19.0, 4.2, 2.2, 8.8, 16.4),
        (28.0, 3.4, 1.8, 8.8, 15.6),
        (34.5, 2.5, 1.5, 8.8, 14.2),
        (37.2, 1.8, 1.3, 9.0, 12.6),
    ):
        upper_prow_sections.append([
            (-hwb, y, zb),
            (hwb, y, zb),
            (hwt, y, zt),
            (-hwt, y, zt),
        ])
    make_loft("Central_Prow_Upper", upper_prow_sections, col, mats["chalk"], bevel=0.18)

    lower_prow_sections = []
    for y, hwt, hwb, zb, zt in (
        (19.0, 2.1, 3.8, 1.4, 8.2),
        (28.0, 1.7, 3.0, 1.8, 8.2),
        (34.5, 1.5, 2.2, 2.8, 8.0),
        (37.2, 1.3, 1.6, 4.2, 7.6),
    ):
        lower_prow_sections.append([
            (-hwb, y, zb),
            (hwb, y, zb),
            (hwt, y, zt),
            (-hwt, y, zt),
        ])
    make_loft("Central_Prow_Lower", lower_prow_sections, col, mats["chalk"], bevel=0.18)

    # Dark recessed central vertical seam & horizontal mid-slot between upper and lower prow blocks
    make_box("Prow_Center_Seam", (0.0, 35.6, 8.5), (0.65, 3.6, 10.2), col, mats["slate"], bevel=0.05)
    make_box("Prow_Mid_Slot", (0.0, 34.0, 8.4), (3.2, 6.5, 1.1), col, mats["graphite"], bevel=0.05)

    # Overarching upper bow brow & lower bow chin lips connecting central prow to outer cheeks (frames the deep recess)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        # Upper armored brow roof overhanging the upper gun bay
        brow_secs = [
            [(sgn * 2.2, 21.0, 13.4), (sgn * 10.2, 21.0, 13.2), (sgn * 9.8, 21.0, 15.8), (sgn * 2.6, 21.0, 16.0)],
            [(sgn * 1.8, 30.0, 13.2), (sgn * 8.6, 30.0, 12.8), (sgn * 8.0, 30.0, 15.0), (sgn * 2.2, 30.0, 15.4)],
            [(sgn * 1.4, 35.8, 12.6), (sgn * 6.8, 35.8, 12.2), (sgn * 6.2, 35.8, 13.6), (sgn * 1.6, 35.8, 14.0)],
        ]
        if sgn < 0:
            brow_secs = [list(reversed(r)) for r in brow_secs]
        make_loft(f"Bow_Upper_Brow_{side}", brow_secs, col, mats["chalk"], bevel=0.16)

        # Lower armored chin floor underhanging the lower gun bay
        chin_secs = [
            [(sgn * 2.2, 21.0, 1.4), (sgn * 9.8, 21.0, 2.0), (sgn * 10.2, 21.0, 3.6), (sgn * 2.2, 21.0, 3.4)],
            [(sgn * 1.8, 30.0, 1.8), (sgn * 8.4, 30.0, 2.4), (sgn * 8.6, 30.0, 3.8), (sgn * 1.8, 30.0, 3.6)],
            [(sgn * 1.4, 35.8, 3.0), (sgn * 6.4, 35.8, 3.4), (sgn * 6.6, 35.8, 4.2), (sgn * 1.4, 35.8, 4.1)],
        ]
        if sgn < 0:
            chin_secs = [list(reversed(r)) for r in chin_secs]
        make_loft(f"Bow_Lower_Chin_{side}", chin_secs, col, mats["chalk"], bevel=0.16)

    # 2. DEEP RECESSED GUN BAYS & FOUR CLOSE-SET HEAVY ASSAULT CANNONS
    # Closer to centerline (X = ±3.6) and recessed deeply inside the armored jaw cavity!
    gun_x = 3.6
    gun_zs = (("Upper", 10.6), ("Lower", 5.8))
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        gx = sgn * gun_x
        # Deep recessed dark backwall & inner mechanical housing (way back at Y=20..24 so the bay feels genuinely caved-in!)
        make_box(f"Gun_Bay_Backwall_{side}", (sgn * 5.4, 21.0, 8.2), (7.6, 4.0, 10.2), col, mats["graphite"], bevel=0.10)
        make_box(f"Gun_Bay_Floor_{side}", (sgn * 5.4, 27.5, 3.8), (7.0, 11.0, 0.8), col, mats["slate"], bevel=0.06)
        make_box(f"Gun_Bay_Ceiling_{side}", (sgn * 5.4, 27.5, 12.6), (7.0, 11.0, 0.8), col, mats["slate"], bevel=0.06)
        make_box(f"Gun_Bay_MidShelf_{side}", (sgn * 5.4, 26.5, 8.2), (6.6, 9.5, 0.9), col, mats["slate"], bevel=0.06)

        for tier, gz in gun_zs:
            # Heavy recessed gun cradle/breech assembly
            make_box(
                f"Cannon_Cradle_{side}_{tier}",
                (gx, 24.5, gz),
                (3.0, 5.2, 2.8),
                col,
                mats["slate"],
                bevel=0.12,
            )
            # Rear breech cylinder
            make_cylinder_y(
                f"Cannon_Breech_{side}_{tier}",
                gx,
                gz,
                22.0,
                27.2,
                1.55,
                1.48,
                14,
                col,
                mats["slate"],
            )
            # Stepped mid-barrel collar & recoil sleeve
            make_cylinder_y(
                f"Cannon_Collar_{side}_{tier}",
                gx,
                gz,
                27.0,
                28.8,
                1.42,
                1.42,
                14,
                col,
                mats["warm_grey"],
            )
            make_cylinder_y(
                f"Cannon_Mid_{side}_{tier}",
                gx,
                gz,
                28.6,
                32.4,
                1.28,
                1.22,
                16,
                col,
                mats["graphite"],
            )
            # Forward muzzle barrel (recessed slightly inside the Y=37.2 bow prow tips!)
            make_cylinder_y(
                f"Cannon_Muzzle_{side}_{tier}",
                gx,
                gz,
                32.2,
                35.4,
                1.14,
                1.08,
                16,
                col,
                mats["graphite"],
                hollow=0.72,
            )
            # Glowing warm amber internal bay lights tucked deep in the outer pocket beside each breech
            make_box(
                f"Gun_Bay_Glow_Side_{side}_{tier}",
                (sgn * 6.4, 24.2, gz),
                (1.1, 1.8, 1.2),
                col,
                mats["amber"],
                bevel=0.04,
            )
            make_box(
                f"Gun_Bay_Glow_Top_{side}_{tier}",
                (sgn * 5.8, 26.8, gz + 1.65),
                (1.4, 1.4, 0.35),
                col,
                mats["amber"],
                bevel=0.03,
            )


def build_hull_armor_side(
    side: str,
    sgn: float,
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
) -> None:
    """Build heavy beveled ivory flank armor, cheek divider, and dorsal shoulder for one side."""

    # 1. Main upper-mid armored flank hull (chunky beveled octagonal belt, tapering cleanly to keel forward)
    # Stops at Y=25.0 around the recessed gun bays so the long cannon barrels & breeches show clearly in Port view!
    # Stations: (y, x_inner_top, x_outer_top, x_outer_mid, x_outer_bot, z_bot, z_mid, z_top)
    flank_stations = [
        (-17.5, 7.2, 11.4, 13.0, 11.2, 7.2, 10.6, 15.6),
        (-10.0, 8.2, 13.2, 14.8, 13.2, 6.8, 10.6, 16.0),
        (2.0,   8.6, 13.6, 15.3, 13.4, 5.4, 10.8, 16.2),
        (16.0,  8.2, 13.0, 14.6, 11.4, 1.6, 9.8,  15.8),
        (23.5,  7.8, 11.4, 12.8, 10.2, 2.0, 9.2,  15.0),
        (26.5,  7.6, 10.2, 11.2, 9.2,  2.6, 8.6,  14.2),
    ]
    rings = []
    for y, xit, xot, xom, xob, zb, zm, zt in flank_stations:
        pts = [
            (sgn * xit, y, zb + 0.8),
            (sgn * xob, y, zb),
            (sgn * xom, y, zm),
            (sgn * xot, y, zt),
            (sgn * xit, y, zt + 0.2),
        ]
        if sgn < 0:
            pts = list(reversed(pts))
        rings.append(pts)
    make_loft(f"Main_Flank_Armor_{side}", rings, col, mats["chalk"], bevel=0.28)

    # 2. Bold beveled horizontal cheek armor divider tusk jutting inward between upper & lower gun bays
    div_sections = [
        [(sgn * 5.6, 23.0, 7.5), (sgn * 11.4, 23.0, 7.2), (sgn * 11.4, 23.0, 9.2), (sgn * 5.6, 23.0, 8.9)],
        [(sgn * 5.4, 30.8, 7.7), (sgn * 9.8,  30.8, 7.5), (sgn * 9.8,  30.8, 9.0), (sgn * 5.4, 30.8, 8.7)],
        [(sgn * 5.4, 33.2, 7.9), (sgn * 8.4,  33.2, 7.8), (sgn * 8.4,  33.2, 8.7), (sgn * 5.4, 33.2, 8.5)],
    ]
    if sgn < 0:
        div_sections = [list(reversed(r)) for r in div_sections]
    make_loft(f"Bow_Cheek_Divider_{side}", div_sections, col, mats["chalk"], bevel=0.14)

    # 3. Sculpted beveled ventral lower hull armor belt (frames the recessed keel trench, tapering cleanly fore & aft!)
    # Matches ventral-study.png: broad ivory armor cheeks flanking the recessed dark keel, NOT a flat box!
    v_skirt_stations = [
        (-16.5, 6.4,  10.8, 12.2, 1.3, 4.6),
        (-9.0,  7.4,  12.6, 14.0, 1.1, 5.2),
        (3.0,   7.4,  12.8, 14.4, 1.0, 5.2),
        (15.5,  6.8,  11.6, 13.2, 1.1, 4.2),
        (22.5,  5.6,  9.6,  10.8, 1.6, 3.8),
    ]
    v_rings = []
    for y, xin, xmid, xout, zb, zt in v_skirt_stations:
        pts = [
            (sgn * xin,  y, zb + 0.35),
            (sgn * xmid, y, zb),
            (sgn * xout, y, zt),
            (sgn * xin,  y, zt + 0.2),
        ]
        if sgn < 0:
            pts = list(reversed(pts))
        v_rings.append(pts)
    make_loft(f"Ventral_Armor_Skirt_{side}", v_rings, col, mats["chalk"], bevel=0.22)

    # Recessed inspection hatch pocket on the aft ventral armor skirt (matches ventral-study.png)
    make_box(f"Ventral_Skirt_Hatch_{side}", (sgn * 9.8, -10.0, 1.12), (2.2, 4.4, 0.35), col, mats["slate"], bevel=0.05)

    # Single angled mid-hull lower side shield framing the recessed lower truss (matches port-study.png)
    skirt_pts = [(-6.5, 1.1), (3.0, 1.1), (5.8, 6.2), (-3.8, 6.2)]
    x_in, x_out = (sgn * 11.4, sgn * 13.4) if sgn > 0 else (sgn * 13.4, sgn * 11.4)
    make_extruded_poly_x(f"Lower_Skirt_Mid_{side}", skirt_pts, x_in, x_out, col, mats["chalk"], bevel=0.18)

    # 4. Stepped dorsal deck armoring & recessed mechanical channels (matches dorsal-study.png height variation!)
    # Recessed dark conduit trench running alongside the central dorsal armor spine
    make_box(f"Dorsal_Trench_Pipe_{side}", (sgn * 6.5, 9.5, 15.6), (0.8, 18.0, 0.8), col, mats["graphite"], bevel=0.06)
    make_box(f"Dorsal_Sensor_Fwd_{side}", (sgn * 6.6, 11.5, 16.3), (2.2, 8.8, 1.25), col, mats["slate"], bevel=0.12)
    make_box(f"Dorsal_Deck_Lamp_{side}", (sgn * 7.2, 16.5, 15.8), (0.9, 1.4, 0.35), col, mats["amber"], bevel=0.03)
    # Aft dorsal shoulder armor plate & recessed maintenance bay behind the bridge
    make_box(f"Dorsal_Aft_Deck_{side}", (sgn * 5.8, -14.2, 15.5), (3.4, 6.8, 0.85), col, mats["slate"], bevel=0.10)
    make_box(f"Dorsal_Aft_Lamp_{side}", (sgn * 5.6, -15.5, 16.0), (1.2, 1.0, 0.30), col, mats["amber"], bevel=0.03)
    # Central forward dorsal ivory armor spine (built once on Port pass to avoid duplicates)
    if sgn < 0:
        dorsal_spine_secs = [
            [(-4.6, 1.5, 15.4),  (4.6, 1.5, 15.4),  (4.0, 1.5, 16.8),  (-4.0, 1.5, 16.8)],
            [(-4.8, 10.5, 15.4), (4.8, 10.5, 15.4), (4.2, 10.5, 16.9), (-4.2, 10.5, 16.9)],
            [(-4.4, 20.5, 15.4), (4.4, 20.5, 15.4), (3.8, 20.5, 16.6), (-3.8, 20.5, 16.6)],
        ]
        make_loft("Dorsal_Armor_Spine", dorsal_spine_secs, col, mats["chalk"], bevel=0.18)
        make_box("Dorsal_Center_Hatch", (0.0, 6.2, 16.85), (2.8, 2.4, 0.55), col, mats["slate"], bevel=0.08)
        make_box("Dorsal_Aft_Bridge_Deck", (0.0, -14.2, 16.5), (6.4, 6.5, 1.1), col, mats["chalk"], bevel=0.14)


def build_propulsion_side(
    side: str,
    sgn: float,
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
) -> None:
    """Build tighter, detailed 2x2 quad-drive thruster nacelles matching stern, dorsal, and ventral orthographics."""
    # Pulled closer together horizontally (X = ±6.7 vs previous ±8.2) so mid-hull armor shoulders overhang cleanly!
    nx = sgn * 6.7
    for tier, nz in (("Upper", 12.8), ("Lower", 4.8)):
        # 1. Forward dark-navy nacelle mounting collar connecting into mid-hull waist
        make_box(f"Nacelle_Mount_{side}_{tier}", (nx, -19.2, nz), (6.4, 3.8, 5.8), col, mats["slate"], bevel=0.18)

        # 2. Main beveled ivory armor cowling sleeve (stepped octagonal shell)
        hw, hh, ch = 3.85, 3.25, 0.95
        cowl_rings = []
        for y, scale in ((-19.6, 0.92), (-21.4, 1.0), (-30.6, 1.0), (-32.0, 0.93)):
            w, h, c = hw * scale, hh * scale, ch * scale
            ring = [
                (nx - w + c, y, nz - h),
                (nx + w - c, y, nz - h),
                (nx + w, y, nz - h + c),
                (nx + w, y, nz + h - c),
                (nx + w - c, y, nz + h),
                (nx - w + c, y, nz + h),
                (nx - w, y, nz + h - c),
                (nx - w, y, nz - h + c),
            ]
            cowl_rings.append(ring)
        make_loft(f"Nacelle_Cowl_{side}_{tier}", cowl_rings, col, mats["chalk"], bevel=0.18)

        # 3. Raised outboard side armor cheek fairing (matches the stepped outer nacelle shoulder in dorsal & ventral studies!)
        cheek_secs = [
            [(nx + sgn * 3.2, -20.5, nz - 1.9), (nx + sgn * 4.5, -20.5, nz - 1.5), (nx + sgn * 4.5, -20.5, nz + 1.5), (nx + sgn * 3.2, -20.5, nz + 1.9)],
            [(nx + sgn * 3.2, -29.8, nz - 1.9), (nx + sgn * 4.5, -29.8, nz - 1.5), (nx + sgn * 4.5, -29.8, nz + 1.5), (nx + sgn * 3.2, -29.8, nz + 1.9)],
        ]
        if sgn < 0:
            cheek_secs = [list(reversed(r)) for r in cheek_secs]
        make_loft(f"Nacelle_OuterCheek_{side}_{tier}", cheek_secs, col, mats["chalk"], bevel=0.14)

        # 4. Stepped top/bottom armored hatch clamp on each nacelle (visible on dorsal & ventral studies)
        hz = nz + (3.25 if tier == "Upper" else -3.25)
        make_box(f"Nacelle_Clamp_{side}_{tier}", (nx, -22.2, hz), (3.4, 3.2, 0.55), col, mats["warm_grey"], bevel=0.08)
        make_box(f"Nacelle_StatusLamp_{side}_{tier}", (nx - sgn * 2.1, -29.5, hz), (1.2, 0.7, 0.30), col, mats["amber"], bevel=0.03)

        # 5. Stepped octagonal thruster nozzle housing with recessed collar & radial cooling ribs
        noz_rings = []
        for y, w, h, c in (
            (-31.5, 3.65, 3.05, 0.90),
            (-33.4, 3.55, 2.95, 0.88),
            (-33.8, 3.30, 2.75, 0.82),
            (-36.6, 3.20, 2.65, 0.80),
            (-37.5, 2.85, 2.35, 0.72),
        ):
            ring = [
                (nx - w + c, y, nz - h),
                (nx + w - c, y, nz - h),
                (nx + w, y, nz - h + c),
                (nx + w, y, nz + h - c),
                (nx + w - c, y, nz + h),
                (nx - w + c, y, nz + h),
                (nx - w, y, nz + h - c),
                (nx - w, y, nz - h + c),
            ]
            noz_rings.append(ring)
        make_loft(f"Nacelle_Nozzle_{side}_{tier}", noz_rings, col, mats["graphite"], bevel=0.12)

        # Outer nozzle stiffening ribs (top, bottom, outer side)
        make_box(f"Nozzle_Rib_Top_{side}_{tier}", (nx, -34.6, nz + 2.85), (1.1, 4.4, 0.45), col, mats["slate"], bevel=0.05)
        make_box(f"Nozzle_Rib_Bot_{side}_{tier}", (nx, -34.6, nz - 2.85), (1.1, 4.4, 0.45), col, mats["slate"], bevel=0.05)
        make_box(f"Nozzle_Rib_Out_{side}_{tier}", (nx + sgn * 3.35, -34.6, nz), (0.45, 4.4, 1.1), col, mats["slate"], bevel=0.05)

        # 6. Glowing cyan horizontal exhaust louvers inside the recessed nozzle
        for i in range(-2, 3):
            lz = nz + i * 0.64
            make_box(
                f"Exhaust_Louver_{side}_{tier}_{i+2}",
                (nx, -37.42, lz),
                (3.2, 0.35, 0.36),
                col,
                mats["cyan"],
                bevel=0.03,
            )


def build_bridge_and_masts(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # Lower bridge plinth (Slate)
    make_box("Bridge_Base", (0.0, -5.0, 16.5), (10.2, 15.0, 1.8), col, mats["slate"], bevel=0.18)

    # Main tiered bridge tower (tapered octagonal loft in Chalk)
    bridge_rings = []
    for z, hw, yf, ya, ch in (
        (17.1, 4.8, 1.8, -10.8, 1.4),
        (18.6, 4.4, 1.2, -10.4, 1.3),
        (19.7, 3.6, 0.2, -9.8,  1.0),
    ):
        ring = [
            (-hw + ch, yf, z),
            (hw - ch, yf, z),
            (hw, yf - ch, z),
            (hw, ya + ch, z),
            (hw - ch, ya, z),
            (-hw + ch, ya, z),
            (-hw, ya + ch, z),
            (-hw, yf - ch, z),
        ]
        bridge_rings.append(ring)
    make_loft("Bridge_Tower", bridge_rings, col, mats["chalk"], bevel=0.14)

    # Warm amber bridge window band wrapping front & front-sides (proud of bridge hull)
    win_rings = []
    for z, hw, yf, ya, ch in (
        (17.50, 4.82, 1.80, -4.5, 1.35),
        (18.30, 4.62, 1.50, -4.5, 1.30),
    ):
        ring = [
            (-hw + ch, yf, z),
            (hw - ch, yf, z),
            (hw, yf - ch, z),
            (hw, ya, z),
            (-hw, ya, z),
            (-hw, yf - ch, z),
        ]
        win_rings.append(ring)
    make_loft("Bridge_Windows", win_rings, col, mats["amber"], bevel=0.04)

    # Roof sensor cupola
    make_box("Bridge_Cupola_Base", (0.0, -3.2, 20.1), (2.4, 2.8, 1.0), col, mats["slate"], bevel=0.10)
    make_box("Bridge_Cupola_Cap", (0.0, -3.2, 20.8), (1.8, 2.0, 0.7), col, mats["chalk"], bevel=0.08)
    make_box("Bridge_Cupola_Lens", (0.0, -2.15, 20.8), (0.9, 0.25, 0.35), col, mats["amber"], bevel=0.02)

    # Aft mast pedestal
    make_box("Mast_Pedestal", (0.0, -9.2, 19.4), (4.2, 3.6, 2.2), col, mats["slate"], bevel=0.12)

    # Twin raked-back whip antennas with amber beacon tips
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        ax = sgn * 1.9
        make_rod(
            f"Antenna_{side}",
            (ax, -9.5, 20.0),
            (ax, -15.8, 26.8),
            0.22,
            0.10,
            col,
            mats["graphite"],
            sides=8,
        )
        make_box(f"Antenna_Tip_{side}", (ax, -15.9, 26.9), (0.34, 0.34, 0.34), col, mats["amber"], bevel=0.06)


def _flank_x_at(y: float, z: float) -> float:
    """Interpolate exact outer X of Main_Flank_Armor at (y, z) so markings sit flush."""
    # Piecewise linear interpolation between stations (-10, 2, 16)
    stations = [
        (-10.0, 13.2, 14.8, 13.2, 6.8, 10.6, 16.0),
        (2.0,   13.6, 15.3, 13.4, 5.4, 10.8, 16.2),
        (16.0,  13.0, 14.6, 11.4, 1.6, 9.8,  15.8),
    ]
    if y <= 2.0:
        s0, s1 = stations[0], stations[1]
    else:
        s0, s1 = stations[1], stations[2]
    ty = max(0.0, min(1.0, (y - s0[0]) / (s1[0] - s0[0])))
    xot = s0[1] + ty * (s1[1] - s0[1])
    xom = s0[2] + ty * (s1[2] - s0[2])
    xob = s0[3] + ty * (s1[3] - s0[3])
    zb = s0[4] + ty * (s1[4] - s0[4])
    zm = s0[5] + ty * (s1[5] - s0[5])
    zt = s0[6] + ty * (s1[6] - s0[6])
    if z >= zm:
        tz = max(0.0, min(1.0, (z - zm) / (zt - zm)))
        return xom + tz * (xot - xom)
    tz = max(0.0, min(1.0, (z - zb) / (zm - zb)))
    return xob + tz * (xom - xob)


def build_markings(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    """Add flush-wrapped paired diagonal Oxide red flank stripes and 3 gold Insignia stars."""
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        # Two parallel diagonal vermilion stripes bent cleanly over the mid-hull crease
        for idx, dy in enumerate((0.0, -3.0)):
            # Sample 3 Z levels (bottom, mid-crease, top) so stripe hugs the bent armor surface!
            z_levels = (6.4, 10.7, 15.7)
            y_lead = (8.8 + dy, 4.0 + dy, -1.6 + dy)
            w_stripe = 1.7
            sections = []
            for y0, z in zip(y_lead, z_levels):
                y1 = y0 - w_stripe
                x0 = _flank_x_at(y0, z)
                x1 = _flank_x_at(y1, z)
                ring = [
                    (sgn * (x0 - 0.18), y0, z),
                    (sgn * (x0 + 0.08), y0, z),
                    (sgn * (x1 + 0.08), y1, z),
                    (sgn * (x1 - 0.18), y1, z),
                ]
                if sgn < 0:
                    ring = list(reversed(ring))
                sections.append(ring)
            make_loft(f"Stripe_{side}_{idx+1}", sections, col, mats["oxide"], bevel=0.02)

        # Three gold 5-pointed stars forward of the stripes, seated flush on the upper flank
        for idx, sy in enumerate((15.2, 12.2, 9.2)):
            sz = 12.8
            sx = _flank_x_at(sy, sz) + 0.06
            star = make_star_mesh(f"Star_{side}_{idx+1}", 1.12, 0.46, 0.18, col, mats["insignia"])
            star.location = (sgn * sx, sy, sz)
            star.rotation_euler = (0.0, sgn * math.radians(-17.5), 0.0)


# ---------------------------------------------------------------------------
# Cameras, lighting & compositor (matching Hotaru blockout renders)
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

    # World ambient lighting
    world = bpy.data.worlds.new("Studio")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.20, 0.26, 0.36, 1.0)
    bg.inputs["Strength"].default_value = 0.75
    scene.world = world

    # Compositor: dark slate-navy studio backdrop + subtle fog glow (like Hotaru/Tsubame)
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

    # 4-point studio area lights scaled for a 75 m ship
    light_specs = [
        ("Key_Light", (-70.0, 65.0, 85.0), 180000.0, 45.0, (1.0, 0.95, 0.88)),
        ("Fill_Light", (85.0, 40.0, 35.0), 75000.0, 50.0, (0.68, 0.82, 1.0)),
        ("Rim_Aft", (40.0, -90.0, 55.0), 90000.0, 40.0, (0.78, 0.88, 1.0)),
        ("Under_Bounce", (-30.0, 20.0, -60.0), 40000.0, 50.0, (0.65, 0.72, 0.85)),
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

    # Review cameras (matching Hotaru's camera suite + Ventral underside view)
    cam_specs = {
        "Overview": ((-95.0, 105.0, 68.0), (0.0, 0.0, 9.0), 78.0, 1600, 1080, None),
        "Port":     ((-140.0, 0.0, 12.5),  (0.0, 0.0, 12.5), 86.0, 1774, 887,  "port-study.png"),
        "Plan":     ((0.0, 0.0, 140.0),    (0.0, 0.0, 0.0),  86.0, 1774, 887,  "dorsal-study.png"),
        "Ventral":  ((0.0, 0.0, -140.0),   (0.0, 0.0, 0.0),  86.0, 1774, 887,  "ventral-study.png"),
        "Bow":      ((0.0, 140.0, 13.0),   (0.0, 0.0, 13.0), 42.0, 1400, 1050, "bow-study.png"),
        "Stern":    ((0.0, -140.0, 13.0),  (0.0, 0.0, 13.0), 42.0, 1400, 1050, "stern-study.png"),
        "Drives":   ((-88.0, -102.0, 64.0),(0.0, -2.0, 9.0), 78.0, 1600, 1080, None),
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
            # Bow to left (-X in screen), stern to right (+X in screen)
            cobj.rotation_euler = (0.0, 0.0, -math.pi / 2.0)
        elif name == "Ventral":
            # Looking straight up (+Z) with bow to left, stern to right (matching ventral-study.png)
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

    c_keel = make_collection("01   Keel and machinery")
    c_weap = make_collection("02   Forward weapons")
    c_port = make_collection("03   Hull armor  /  Port")
    c_stbd = make_collection("03   Hull armor  /  Starboard")
    c_prop_p = make_collection("04   Propulsion  /  Port")
    c_prop_s = make_collection("04   Propulsion  /  Starboard")
    c_bridge = make_collection("05   Bridge and masts")
    c_marks = make_collection("06   Markings")
    c_cams = make_collection("07   Review cameras and lighting")

    build_keel_and_machinery(c_keel, mats)
    build_forward_weapons(c_weap, mats)
    build_hull_armor_side("Port", -1.0, c_port, mats)
    build_hull_armor_side("Starboard", 1.0, c_stbd, mats)
    build_propulsion_side("Port", -1.0, c_prop_p, mats)
    build_propulsion_side("Starboard", 1.0, c_prop_s, mats)
    build_bridge_and_masts(c_bridge, mats)
    build_markings(c_marks, mats)

    cameras = setup_cameras_and_lighting(c_cams)

    bmin, bmax = measure_ship_bounds()
    dims = bmax - bmin
    print(f"Kagero blockout bounds: X=[{bmin.x:.2f}, {bmax.x:.2f}] Y=[{bmin.y:.2f}, {bmax.y:.2f}] Z=[{bmin.z:.2f}, {bmax.z:.2f}]")
    print(f"Dimensions: Length={dims.y:.2f} m, Beam={dims.x:.2f} m, Height={dims.z:.2f} m")

    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))
    print(f"Saved (with packed references): {BLEND_OUT}")

    if "--no-render" in sys.argv:
        return

    render_map = {
        "Overview": "blockout-overview.png",
        "Port": "blockout-port.png",
        "Plan": "blockout-plan.png",
        "Ventral": "blockout-ventral.png",
        "Bow": "blockout-bow.png",
        "Stern": "blockout-stern.png",
        "Drives": "blockout-drives.png",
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

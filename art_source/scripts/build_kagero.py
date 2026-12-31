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
    # Segmented armored ventral service hatches along the central spine with dark recessed perimeter frames
    for idx, (yc, yl) in enumerate(((13.5, 6.2), (4.5, 7.6), (-4.5, 7.2), (-12.5, 5.2))):
        make_box(f"Ventral_HatchFrame_{idx+1}", (0.0, yc, 1.48), (3.85, yl + 0.45, 0.45), col, mats["graphite"], bevel=0.05)
        make_box(f"Ventral_Hatch_{idx+1}", (0.0, yc, 1.38), (3.25, yl - 0.15, 0.50), col, mats["warm_grey"], bevel=0.07)

    # Transverse structural bulkhead ribs across the keel trench
    for yb in (-16.5, -8.5, 9.5, 18.0):
        make_box(f"Ventral_Bulkhead_{yb:+.0f}", (0.0, yb, 1.65), (12.8, 1.35, 0.95), col, mats["slate"], bevel=0.08)

    # Heavy diagonal structural cross-braces + forward X-braces (from ventral-study.png)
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
        # Forward bay X-braces (visible on ventral-study.png forward of the V-braces)
        make_rod(
            f"Ventral_XBrace_A_{side}",
            (sgn * 3.6, 11.4, 1.65),
            (sgn * 6.4, 16.0, 1.65),
            0.30, 0.30, col, mats["warm_grey"], sides=6,
        )
        make_rod(
            f"Ventral_XBrace_B_{side}",
            (sgn * 6.4, 11.4, 1.65),
            (sgn * 3.6, 16.0, 1.65),
            0.30, 0.30, col, mats["warm_grey"], sides=6,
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

    # Paired heavy coolant/fuel conduits curving from central spine into each of the 4 engine nacelles (with pipe collars!)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        for tier, tz, dz in (("Upper", 12.6, 1.0), ("Lower", 5.0, -1.0)):
            make_rod(
                f"Stern_Pipe_Vert_{side}_{tier}",
                (sgn * 2.1, -34.8, 8.8 + dz * 1.1),
                (sgn * 2.1, -34.8, tz),
                0.38, 0.38, col, mats["warm_grey"], sides=8,
            )
            make_rod(
                f"Stern_Pipe_Horiz_{side}_{tier}",
                (sgn * 2.1, -34.8, tz),
                (sgn * 4.4, -34.2, tz),
                0.38, 0.38, col, mats["warm_grey"], sides=8,
            )
            # Collared pipe clamps on stern manifold
            make_box(f"Stern_Pipe_Clamp_{side}_{tier}", (sgn * 2.1, -34.8, 8.8 + dz * 2.4), (1.05, 0.95, 0.45), col, mats["slate"], bevel=0.04)
            make_box(f"Stern_Pipe_Elbow_{side}_{tier}", (sgn * 2.1, -34.8, tz), (0.95, 0.95, 0.95), col, mats["slate"], bevel=0.06)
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

    # 4. Recessed lower flank structural galleries & framed amber deck window strips (both sides)
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        make_box(
            f"Lower_Truss_{side}",
            (sgn * 10.6, -7.8, 4.9),
            (3.4, 21.5, 4.8),
            col,
            mats["slate"],
            bevel=0.12,
        )
        # Exposed structural ribs & horizontal conduit along lower recessed flank
        for y_rib in (-16.0, -11.5, -7.2):
            make_box(f"Lower_Truss_Rib_{side}_{y_rib:+.0f}", (sgn * 12.25, y_rib, 4.9), (0.65, 0.85, 4.5), col, mats["graphite"], bevel=0.05)
        make_cylinder_y(f"Lower_Flank_Pipe_{side}", sgn * 12.35, 4.8, -17.5, -5.5, 0.24, 0.24, 8, col, mats["warm_grey"])
        # Framed amber viewport strips along lower recessed flank (with vertical dark mullions)
        for y_l, z_l, w_l, x_l in (
            (-13.8, 6.2, 2.8, 12.30),
            (-13.8, 3.2, 2.4, 12.30),
            (-9.4,  6.2, 2.2, 12.30),
        ):
            make_box(f"Flank_LightFrame_{side}_{y_l:+.0f}_{z_l:.1f}", (sgn * (x_l - 0.05), y_l, z_l), (0.45, w_l + 0.35, 0.72), col, mats["graphite"], bevel=0.03)
            make_box(f"Flank_Lights_{side}_{y_l:+.0f}_{z_l:.1f}", (sgn * x_l, y_l, z_l), (0.45, w_l, 0.45), col, mats["amber"], bevel=0.02)
            make_box(f"Flank_LightBar_{side}_{y_l:+.0f}_{z_l:.1f}", (sgn * (x_l + 0.08), y_l, z_l), (0.35, 0.22, 0.55), col, mats["graphite"], bevel=0.02)


def build_forward_weapons(col: bpy.types.Collection, mats: dict[str, bpy.types.Material]) -> None:
    # 1. SOLID CENTRAL VERTICAL ARMORED PROW SPINE (segmented beveled plates with crisp dark seam gap)
    upper_prow_aft = []
    for y, hwt, hwb, zb, zt in (
        (19.0, 4.2, 2.2, 8.8, 16.4),
        (27.8, 3.4, 1.8, 8.8, 15.6),
    ):
        upper_prow_aft.append([(-hwb, y, zb), (hwb, y, zb), (hwt, y, zt), (-hwt, y, zt)])
    make_loft("Central_Prow_Upper_Aft", upper_prow_aft, col, mats["chalk"], bevel=0.16)

    upper_prow_fwd = []
    for y, hwt, hwb, zb, zt in (
        (28.05, 3.38, 1.79, 8.8, 15.58),
        (34.5,  2.5,  1.5,  8.8, 14.2),
        (37.2,  1.8,  1.3,  9.0, 12.6),
    ):
        upper_prow_fwd.append([(-hwb, y, zb), (hwb, y, zb), (hwt, y, zt), (-hwt, y, zt)])
    make_loft("Central_Prow_Upper_Fwd", upper_prow_fwd, col, mats["chalk"], bevel=0.16)

    lower_prow_aft = []
    for y, hwt, hwb, zb, zt in (
        (19.0, 2.1, 3.8, 1.4, 8.2),
        (27.8, 1.7, 3.0, 1.8, 8.2),
    ):
        lower_prow_aft.append([(-hwb, y, zb), (hwb, y, zb), (hwt, y, zt), (-hwt, y, zt)])
    make_loft("Central_Prow_Lower_Aft", lower_prow_aft, col, mats["chalk"], bevel=0.16)

    lower_prow_fwd = []
    for y, hwt, hwb, zb, zt in (
        (28.05, 1.69, 2.98, 1.82, 8.2),
        (34.5,  1.5,  2.2,  2.8,  8.0),
        (37.2,  1.3,  1.6,  4.2,  7.6),
    ):
        lower_prow_fwd.append([(-hwb, y, zb), (hwb, y, zb), (hwt, y, zt), (-hwt, y, zt)])
    make_loft("Central_Prow_Lower_Fwd", lower_prow_fwd, col, mats["chalk"], bevel=0.16)

    # Dark recessed central vertical seam & horizontal mid-slot between upper and lower prow blocks
    make_box("Prow_Center_Seam", (0.0, 35.6, 8.5), (0.65, 3.6, 10.2), col, mats["slate"], bevel=0.05)
    make_box("Prow_Mid_Slot", (0.0, 34.0, 8.4), (3.2, 6.5, 1.1), col, mats["graphite"], bevel=0.05)
    # Recessed armor latch pockets along dorsal prow brow
    for sgn in (-1.0, 1.0):
        make_box(f"Prow_Latch_{sgn:+.0f}", (sgn * 1.9, 30.8, 15.05), (0.55, 1.2, 0.25), col, mats["slate"], bevel=0.03)

    # Overarching upper bow brow & lower bow chin lips connecting central prow to outer cheeks
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        brow_secs = [
            [(sgn * 2.2, 21.0, 13.4), (sgn * 10.2, 21.0, 13.2), (sgn * 9.8, 21.0, 15.8), (sgn * 2.6, 21.0, 16.0)],
            [(sgn * 1.8, 30.0, 13.2), (sgn * 8.6, 30.0, 12.8), (sgn * 8.0, 30.0, 15.0), (sgn * 2.2, 30.0, 15.4)],
            [(sgn * 1.4, 35.8, 12.6), (sgn * 6.8, 35.8, 12.2), (sgn * 6.2, 35.8, 13.6), (sgn * 1.6, 35.8, 14.0)],
        ]
        if sgn < 0:
            brow_secs = [list(reversed(r)) for r in brow_secs]
        make_loft(f"Bow_Upper_Brow_{side}", brow_secs, col, mats["chalk"], bevel=0.16)

        chin_secs = [
            [(sgn * 2.2, 21.0, 1.4), (sgn * 9.8, 21.0, 2.0), (sgn * 10.2, 21.0, 3.6), (sgn * 2.2, 21.0, 3.4)],
            [(sgn * 1.8, 30.0, 1.8), (sgn * 8.4, 30.0, 2.4), (sgn * 8.6, 30.0, 3.8), (sgn * 1.8, 30.0, 3.6)],
            [(sgn * 1.4, 35.8, 3.0), (sgn * 6.4, 35.8, 3.4), (sgn * 6.6, 35.8, 4.2), (sgn * 1.4, 35.8, 4.1)],
        ]
        if sgn < 0:
            chin_secs = [list(reversed(r)) for r in chin_secs]
        make_loft(f"Bow_Lower_Chin_{side}", chin_secs, col, mats["chalk"], bevel=0.16)

    # 2. DEEP RECESSED GUN BAYS & FOUR CLOSE-SET HEAVY ASSAULT CANNONS
    gun_x = 3.6
    gun_zs = (("Upper", 10.6), ("Lower", 5.8))
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        gx = sgn * gun_x
        make_box(f"Gun_Bay_Backwall_{side}", (sgn * 5.4, 21.0, 8.2), (7.6, 4.0, 10.2), col, mats["graphite"], bevel=0.10)
        make_box(f"Gun_Bay_Floor_{side}", (sgn * 5.4, 27.5, 3.8), (7.0, 11.0, 0.8), col, mats["slate"], bevel=0.06)
        make_box(f"Gun_Bay_Ceiling_{side}", (sgn * 5.4, 27.5, 12.6), (7.0, 11.0, 0.8), col, mats["slate"], bevel=0.06)
        make_box(f"Gun_Bay_MidShelf_{side}", (sgn * 5.4, 26.5, 8.2), (6.6, 9.5, 0.9), col, mats["slate"], bevel=0.06)

        for tier, gz in gun_zs:
            # Heavy recessed gun cradle/breech assembly with reinforcing ribs
            make_box(f"Cannon_Cradle_{side}_{tier}", (gx, 24.5, gz), (3.0, 5.2, 2.8), col, mats["slate"], bevel=0.12)
            for yr in (23.0, 25.0, 26.8):
                make_box(f"Cannon_Rib_{side}_{tier}_{yr:.0f}", (gx, yr, gz), (3.35, 0.42, 3.05), col, mats["graphite"], bevel=0.05)

            # Rear breech cylinder
            make_cylinder_y(f"Cannon_Breech_{side}_{tier}", gx, gz, 22.0, 27.2, 1.55, 1.48, 16, col, mats["slate"])
            # Stepped mid-barrel collar & recoil sleeve + forward brake ring
            make_cylinder_y(f"Cannon_Collar_{side}_{tier}", gx, gz, 27.0, 28.8, 1.42, 1.42, 16, col, mats["warm_grey"])
            make_cylinder_y(f"Cannon_Mid_{side}_{tier}", gx, gz, 28.6, 32.4, 1.28, 1.22, 18, col, mats["graphite"])
            make_cylinder_y(f"Cannon_Ring_{side}_{tier}", gx, gz, 31.8, 32.6, 1.32, 1.32, 18, col, mats["slate"])
            # Forward muzzle barrel with deep hollow bore
            make_cylinder_y(f"Cannon_Muzzle_{side}_{tier}", gx, gz, 32.2, 35.4, 1.14, 1.08, 18, col, mats["graphite"], hollow=0.72)

            # Paired hydraulic recoil damper cylinders flanking each cannon barrel (outboard top & bottom)
            for dz_p in (-1.1, 1.1):
                make_cylinder_y(
                    f"Cannon_Piston_{side}_{tier}_{dz_p:+.1f}",
                    gx + sgn * 1.45,
                    gz + dz_p,
                    22.5,
                    29.5,
                    0.26,
                    0.22,
                    10,
                    col,
                    mats["warm_grey"],
                )

            # Framed amber internal bay lamp wells tucked deep in the outer pocket beside each breech
            make_box(f"Gun_Bay_LampFrame_{side}_{tier}", (sgn * 6.3, 24.4, gz), (1.5, 2.2, 1.65), col, mats["slate"], bevel=0.05)
            make_box(f"Gun_Bay_Glow_Side_{side}_{tier}", (sgn * 6.3, 24.7, gz), (0.95, 1.7, 1.05), col, mats["amber"], bevel=0.03)
            make_box(f"Gun_Bay_Glow_Top_{side}_{tier}", (sgn * 5.8, 26.8, gz + 1.65), (1.3, 1.3, 0.30), col, mats["amber"], bevel=0.03)


def build_hull_armor_side(
    side: str,
    sgn: float,
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
) -> None:
    """Build heavy beveled ivory flank armor, cheek divider, and dorsal shoulder for one side."""

    # 1. Main upper-mid armored flank hull — segmented into 3 beveled armor plates with crisp panel seam gaps!
    # Stations: (y, x_inner_top, x_outer_top, x_outer_mid, x_outer_bot, z_bot, z_mid, z_top)
    flank_plate_groups = [
        ("Aft", [
            (-17.5, 7.2, 11.4, 13.0, 11.2, 7.2, 10.6, 15.6),
            (-10.0, 8.2, 13.2, 14.8, 13.2, 6.8, 10.6, 16.0),
            (-5.2,  8.4, 13.4, 15.0, 13.3, 6.2, 10.7, 16.1),
        ]),
        ("Mid", [
            (-4.95, 8.4, 13.42, 15.02, 13.32, 6.18, 10.7, 16.1),
            (2.0,   8.6, 13.6,  15.3,  13.4,  5.4,  10.8, 16.2),
            (15.8,  8.2, 13.02, 14.62, 11.44, 1.64, 9.82, 15.8),
        ]),
        ("Fwd", [
            (16.05, 8.2, 13.0, 14.6, 11.4, 1.6, 9.8, 15.8),
            (23.5,  7.8, 11.4, 12.8, 10.2, 2.0, 9.2, 15.0),
            (26.5,  7.6, 10.2, 11.2, 9.2,  2.6, 8.6, 14.2),
        ]),
    ]
    for plate_tag, st_list in flank_plate_groups:
        rings = []
        for y, xit, xot, xom, xob, zb, zm, zt in st_list:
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
        make_loft(f"Flank_Armor_{plate_tag}_{side}", rings, col, mats["chalk"], bevel=0.20)

    # Recessed dark sensor/service pocket on aft flank (visible on port-study.png behind the red stripes)
    make_box(f"Flank_Sensor_Pocket_{side}", (sgn * 14.1, -8.2, 13.2), (0.65, 3.8, 1.35), col, mats["slate"], bevel=0.06)
    make_box(f"Flank_Sensor_Lens_{side}", (sgn * 14.35, -7.2, 13.2), (0.30, 1.1, 0.45), col, mats["warm_grey"], bevel=0.03)

    # Flush armor fastener / latch pockets along the plate seams (Hotaru Phase 3 assembly language)
    for ly, lz in ((-14.0, 13.5), (-5.8, 14.2), (-4.2, 14.2), (14.8, 14.0), (17.0, 13.8), (14.8, 6.2), (-5.8, 8.2)):
        lx = _flank_x_at(ly, lz)
        make_box(f"Flank_Latch_{side}_{ly:+.0f}_{lz:.0f}", (sgn * lx, ly, lz), (0.28, 0.65, 0.50), col, mats["slate"], bevel=0.03)

    # 2. Bold beveled horizontal cheek armor divider tusk jutting inward between upper & lower gun bays
    div_sections = [
        [(sgn * 5.6, 23.0, 7.5), (sgn * 11.4, 23.0, 7.2), (sgn * 11.4, 23.0, 9.2), (sgn * 5.6, 23.0, 8.9)],
        [(sgn * 5.4, 30.8, 7.7), (sgn * 9.8,  30.8, 7.5), (sgn * 9.8,  30.8, 9.0), (sgn * 5.4, 30.8, 8.7)],
        [(sgn * 5.4, 33.2, 7.9), (sgn * 8.4,  33.2, 7.8), (sgn * 8.4,  33.2, 8.7), (sgn * 5.4, 33.2, 8.5)],
    ]
    if sgn < 0:
        div_sections = [list(reversed(r)) for r in div_sections]
    make_loft(f"Bow_Cheek_Divider_{side}", div_sections, col, mats["chalk"], bevel=0.14)

    # 3. Sculpted beveled ventral lower hull armor belt — segmented into Aft & Fwd beveled plates with panel seam!
    # Outer aft edge steps down to Z=2.6 so the recessed dark aft lower-flank machinery bay reads cleanly in Port view!
    v_plate_groups = [
        ("Aft", [
            (-16.5, 6.4, 10.6, 11.6, 1.3, 2.6),
            (-9.0,  7.4, 12.2, 12.8, 1.1, 2.8),
            (0.8,   7.4, 12.8, 14.2, 1.0, 4.8),
        ]),
        ("Fwd", [
            (1.05,  7.4, 12.8, 14.2, 1.0, 4.8),
            (15.5,  6.8, 11.6, 13.2, 1.1, 4.2),
            (22.5,  5.6, 9.6,  10.8, 1.6, 3.8),
        ]),
    ]
    for ptag, st_list in v_plate_groups:
        v_rings = []
        for y, xin, xmid, xout, zb, zt in st_list:
            pts = [
                (sgn * xin,  y, zb + 0.35),
                (sgn * xmid, y, zb),
                (sgn * xout, y, zt),
                (sgn * xin,  y, zt + 0.2),
            ]
            if sgn < 0:
                pts = list(reversed(pts))
            v_rings.append(pts)
        make_loft(f"Ventral_Armor_Skirt_{ptag}_{side}", v_rings, col, mats["chalk"], bevel=0.18)

    # Recessed inspection hatch pocket & latch sockets on ventral armor skirt (matches ventral-study.png)
    make_box(f"Ventral_Skirt_HatchFrame_{side}", (sgn * 9.8, -10.0, 1.15), (2.5, 4.8, 0.35), col, mats["graphite"], bevel=0.04)
    make_box(f"Ventral_Skirt_Hatch_{side}", (sgn * 9.8, -10.0, 1.08), (1.9, 4.0, 0.30), col, mats["slate"], bevel=0.04)
    for vy in (-1.2, 2.2, 13.0):
        make_box(f"Ventral_Latch_{side}_{vy:+.0f}", (sgn * 10.6, vy, 1.06), (0.65, 0.55, 0.22), col, mats["slate"], bevel=0.02)

    # Single angled mid-hull lower side shield framing the recessed lower truss (matches port-study.png)
    skirt_pts = [(-6.5, 1.1), (3.0, 1.1), (5.8, 6.2), (-3.8, 6.2)]
    x_in, x_out = (sgn * 11.4, sgn * 13.4) if sgn > 0 else (sgn * 13.4, sgn * 11.4)
    make_extruded_poly_x(f"Lower_Skirt_Mid_{side}", skirt_pts, x_in, x_out, col, mats["chalk"], bevel=0.18)

    # 4. Stepped dorsal deck armoring & recessed mechanical channels (matches dorsal-study.png height variation!)
    make_cylinder_y(f"Dorsal_Trench_Pipe_{side}", sgn * 6.4, 15.65, 0.5, 19.5, 0.38, 0.38, 10, col, mats["graphite"])
    for cy in (3.0, 7.5, 12.0, 16.5):
        make_box(f"Dorsal_Pipe_Clamp_{side}_{cy:.0f}", (sgn * 6.4, cy, 15.65), (1.05, 0.55, 0.95), col, mats["warm_grey"], bevel=0.04)
    make_box(f"Dorsal_Sensor_Fwd_{side}", (sgn * 6.6, 11.5, 16.3), (2.2, 8.8, 1.25), col, mats["slate"], bevel=0.12)
    for k in range(-3, 4):
        make_box(f"Dorsal_Sensor_Fin_{side}_{k+3}", (sgn * 6.6, 11.5 + k * 0.95, 16.95), (1.6, 0.32, 0.25), col, mats["graphite"], bevel=0.02)
    make_box(f"Dorsal_Deck_Lamp_{side}", (sgn * 7.2, 16.8, 15.8), (0.9, 1.4, 0.35), col, mats["amber"], bevel=0.03)
    make_box(f"Dorsal_Aft_Deck_{side}", (sgn * 5.8, -14.2, 15.5), (3.4, 6.8, 0.85), col, mats["slate"], bevel=0.10)
    make_box(f"Dorsal_Aft_Lamp_{side}", (sgn * 5.6, -15.5, 16.0), (1.2, 1.0, 0.30), col, mats["amber"], bevel=0.03)
    if sgn < 0:
        dorsal_aft = [
            [(-4.6, 1.5,  15.4), (4.6, 1.5,  15.4), (4.0, 1.5,  16.8), (-4.0, 1.5,  16.8)],
            [(-4.8, 10.4, 15.4), (4.8, 10.4, 15.4), (4.2, 10.4, 16.9), (-4.2, 10.4, 16.9)],
        ]
        dorsal_fwd = [
            [(-4.8, 10.65, 15.4), (4.8, 10.65, 15.4), (4.2, 10.65, 16.9), (-4.2, 10.65, 16.9)],
            [(-4.4, 20.5,  15.4), (4.4, 20.5,  15.4), (3.8, 20.5,  16.6), (-3.8, 20.5,  16.6)],
        ]
        make_loft("Dorsal_Armor_Spine_Aft", dorsal_aft, col, mats["chalk"], bevel=0.16)
        make_loft("Dorsal_Armor_Spine_Fwd", dorsal_fwd, col, mats["chalk"], bevel=0.16)
        make_box("Dorsal_Center_HatchFrame", (0.0, 6.2, 16.82), (3.2, 2.8, 0.45), col, mats["graphite"], bevel=0.05)
        make_box("Dorsal_Center_Hatch", (0.0, 6.2, 16.92), (2.5, 2.1, 0.45), col, mats["slate"], bevel=0.06)
        make_box("Dorsal_Aft_Bridge_Deck", (0.0, -14.2, 16.5), (6.4, 6.5, 1.1), col, mats["chalk"], bevel=0.14)


def build_propulsion_side(
    side: str,
    sgn: float,
    col: bpy.types.Collection,
    mats: dict[str, bpy.types.Material],
) -> None:
    """Build tighter, Phase-3 detailed 2x2 quad-drive thruster nacelles matching stern, dorsal, and ventral orthographics."""
    nx = sgn * 6.7
    for tier, nz in (("Upper", 12.8), ("Lower", 4.8)):
        # 1. Forward dark-navy nacelle mounting collar connecting into mid-hull waist
        make_box(f"Nacelle_Mount_{side}_{tier}", (nx, -19.2, nz), (6.4, 3.8, 5.8), col, mats["slate"], bevel=0.18)

        # 2. Main beveled ivory armor cowling sleeve — segmented into Fwd & Aft beveled armor plates with seam gap!
        hw, hh, ch = 3.85, 3.25, 0.95
        cowl_groups = [
            ("Fwd", ((-19.6, 0.92), (-21.4, 1.0), (-26.1, 1.0))),
            ("Aft", ((-26.32, 1.0), (-30.6, 1.0), (-32.0, 0.93))),
        ]
        for ctag, y_scales in cowl_groups:
            cowl_rings = []
            for y, scale in y_scales:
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
            make_loft(f"Nacelle_Cowl_{ctag}_{side}_{tier}", cowl_rings, col, mats["chalk"], bevel=0.15)

        # 3. Raised outboard side armor cheek fairing with recessed side vent & latch pockets
        cheek_secs = [
            [(nx + sgn * 3.2, -20.5, nz - 1.9), (nx + sgn * 4.5, -20.5, nz - 1.5), (nx + sgn * 4.5, -20.5, nz + 1.5), (nx + sgn * 3.2, -20.5, nz + 1.9)],
            [(nx + sgn * 3.2, -29.8, nz - 1.9), (nx + sgn * 4.5, -29.8, nz - 1.5), (nx + sgn * 4.5, -29.8, nz + 1.5), (nx + sgn * 3.2, -29.8, nz + 1.9)],
        ]
        if sgn < 0:
            cheek_secs = [list(reversed(r)) for r in cheek_secs]
        make_loft(f"Nacelle_OuterCheek_{side}_{tier}", cheek_secs, col, mats["chalk"], bevel=0.14)
        make_box(f"Nacelle_SideVent_{side}_{tier}", (nx + sgn * 4.42, -26.2, nz), (0.35, 3.2, 0.75), col, mats["slate"], bevel=0.04)
        make_box(f"Nacelle_SideLatch_{side}_{tier}", (nx + sgn * 4.45, -22.2, nz + 0.6), (0.28, 0.65, 0.50), col, mats["slate"], bevel=0.03)

        # 4. Stepped top/bottom armored hatch clamp & status lamp on each nacelle
        hz = nz + (3.25 if tier == "Upper" else -3.25)
        make_box(f"Nacelle_ClampFrame_{side}_{tier}", (nx, -22.2, hz), (3.75, 3.55, 0.45), col, mats["slate"], bevel=0.05)
        make_box(f"Nacelle_Clamp_{side}_{tier}", (nx, -22.2, hz + (0.12 if tier == "Upper" else -0.12)), (3.1, 2.9, 0.45), col, mats["warm_grey"], bevel=0.07)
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

        # Outer nozzle stiffening ribs (top, bottom, outer & inner sides)
        make_box(f"Nozzle_Rib_Top_{side}_{tier}", (nx, -34.6, nz + 2.85), (1.1, 4.4, 0.45), col, mats["slate"], bevel=0.05)
        make_box(f"Nozzle_Rib_Bot_{side}_{tier}", (nx, -34.6, nz - 2.85), (1.1, 4.4, 0.45), col, mats["slate"], bevel=0.05)
        make_box(f"Nozzle_Rib_Out_{side}_{tier}", (nx + sgn * 3.35, -34.6, nz), (0.45, 4.4, 1.1), col, mats["slate"], bevel=0.05)
        make_box(f"Nozzle_Rib_In_{side}_{tier}",  (nx - sgn * 3.20, -34.6, nz), (0.45, 4.0, 1.0), col, mats["slate"], bevel=0.05)

        # 6. Recessed dark exhaust throat frame + glowing cyan horizontal exhaust louvers
        make_box(f"Exhaust_Throat_{side}_{tier}", (nx, -37.25, nz), (3.6, 0.45, 3.2), col, mats["slate"], bevel=0.08)
        for i in range(-2, 3):
            lz = nz + i * 0.64
            make_box(
                f"Exhaust_Louver_{side}_{tier}_{i+2}",
                (nx, -37.45, lz),
                (3.15, 0.35, 0.35),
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

    # Warm amber bridge window band wrapping front & front-sides, framed by dark mullions & overhanging visor!
    win_rings = []
    for z, hw, yf, ya, ch in (
        (17.50, 4.78, 1.76, -4.4, 1.35),
        (18.28, 4.58, 1.48, -4.4, 1.30),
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
    make_loft("Bridge_Windows", win_rings, col, mats["amber"], bevel=0.03)

    # Dark sill & overhanging brow visor framing the amber bridge windows (matches bow-study & port-study)
    for tag, z_bar, hw, yf, ch in (
        ("Sill",  17.42, 4.90, 1.88, 1.38),
        ("Visor", 18.38, 4.72, 1.62, 1.32),
    ):
        v_rings = [
            [(-hw + ch, yf, z_bar - 0.12), (hw - ch, yf, z_bar - 0.12), (hw, yf - ch, z_bar - 0.12),
             (hw, -4.5, z_bar - 0.12), (-hw, -4.5, z_bar - 0.12), (-hw, yf - ch, z_bar - 0.12)],
            [(-hw + ch, yf, z_bar + 0.12), (hw - ch, yf, z_bar + 0.12), (hw, yf - ch, z_bar + 0.12),
             (hw, -4.5, z_bar + 0.12), (-hw, -4.5, z_bar + 0.12), (-hw, yf - ch, z_bar + 0.12)],
        ]
        make_loft(f"Bridge_Window_{tag}", v_rings, col, mats["slate"], bevel=0.04)

    # Vertical dark window mullions dividing the bridge glass into distinct panes
    for mx in (-2.4, -1.2, 0.0, 1.2, 2.4):
        make_box(f"Bridge_Mullion_Front_{mx:+.1f}", (mx, 1.68, 17.90), (0.26, 0.35, 0.92), col, mats["graphite"], bevel=0.02)
    for sgn in (-1.0, 1.0):
        for my in (-0.4, -1.8, -3.2):
            make_box(f"Bridge_Mullion_Side_{sgn:+.0f}_{my:.1f}", (sgn * 4.74, my, 17.90), (0.35, 0.26, 0.92), col, mats["graphite"], bevel=0.02)

    # Rear bridge service door, vent grille & amber service lamps (visible in stern-study.png)
    make_box("Bridge_Rear_Door", (-1.8, -10.55, 18.2), (1.7, 0.35, 1.9), col, mats["warm_grey"], bevel=0.04)
    make_box("Bridge_Rear_Vent", (1.9, -10.55, 18.2), (1.6, 0.35, 1.6), col, mats["graphite"], bevel=0.04)
    for lx in (-0.5, 0.5):
        make_box(f"Bridge_Rear_Lamp_{lx:+.1f}", (lx, -10.62, 18.9), (0.55, 0.22, 0.24), col, mats["amber"], bevel=0.02)

    # Roof sensor cupola with twin optic lenses
    make_box("Bridge_Cupola_Base", (0.0, -3.2, 20.1), (2.5, 2.9, 1.0), col, mats["slate"], bevel=0.10)
    make_box("Bridge_Cupola_Cap", (0.0, -3.2, 20.85), (1.9, 2.1, 0.75), col, mats["chalk"], bevel=0.08)
    make_box("Bridge_Cupola_Lens", (0.0, -2.10, 20.85), (0.95, 0.25, 0.35), col, mats["amber"], bevel=0.02)

    # Aft mast pedestal & antenna mounting collars
    make_box("Mast_Pedestal", (0.0, -9.2, 19.4), (4.2, 3.6, 2.2), col, mats["slate"], bevel=0.12)
    make_box("Mast_Pedestal_Cap", (0.0, -9.2, 20.55), (2.6, 2.2, 0.45), col, mats["warm_grey"], bevel=0.06)

    # Twin raked-back whip antennas with mounting collars and amber beacon tips
    for side, sgn in (("Port", -1.0), ("Starboard", 1.0)):
        ax = sgn * 1.9
        make_box(f"Antenna_Collar_{side}", (ax, -9.5, 20.3), (0.75, 0.95, 0.85), col, mats["graphite"], bevel=0.05)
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
        # Two parallel diagonal vermilion stripes sampled densely so they hug the bent armor surface cleanly
        for idx, dy in enumerate((0.0, -2.9)):
            n_pts = 7
            z0, z1 = 6.2, 15.65
            y_start, y_end = 9.0 + dy, -1.6 + dy
            w_stripe = 1.65
            sections = []
            for k in range(n_pts):
                t = k / (n_pts - 1)
                z = z0 + t * (z1 - z0)
                y0 = y_start + t * (y_end - y_start)
                y1 = y0 - w_stripe
                x0 = _flank_x_at(y0, z)
                x1 = _flank_x_at(y1, z)
                ring = [
                    (sgn * (x0 - 0.16), y0, z),
                    (sgn * (x0 + 0.13), y0, z),
                    (sgn * (x1 + 0.13), y1, z),
                    (sgn * (x1 - 0.16), y1, z),
                ]
                if sgn < 0:
                    ring = list(reversed(ring))
                sections.append(ring)
            make_loft(f"Stripe_{side}_{idx+1}", sections, col, mats["oxide"], bevel=0.02)

        # Three gold 5-pointed stars centered cleanly inside the Mid flank armor plate (no seam overlap!)
        for idx, sy in enumerate((13.8, 11.2, 8.6)):
            sz = 12.8
            sx = _flank_x_at(sy, sz) + 0.06
            star = make_star_mesh(f"Star_{side}_{idx+1}", 1.10, 0.45, 0.18, col, mats["insignia"])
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

    # Review cameras (matching Hotaru's camera suite + Ventral underside & BowDetail close-up)
    cam_specs = {
        "Overview":  ((-95.0, 105.0, 68.0), (0.0, 0.0, 9.0),   78.0, 1600, 1080, None),
        "BowDetail": ((-62.0, 82.0, 32.0),  (-4.0, 20.0, 9.0), 34.0, 1600, 980,  None),
        "Port":      ((-140.0, 0.0, 12.5),  (0.0, 0.0, 12.5),  86.0, 1774, 887,  "port-study.png"),
        "Plan":      ((0.0, 0.0, 140.0),    (0.0, 0.0, 0.0),   86.0, 1774, 887,  "dorsal-study.png"),
        "Ventral":   ((0.0, 0.0, -140.0),   (0.0, 0.0, 0.0),   86.0, 1774, 887,  "ventral-study.png"),
        "Bow":       ((0.0, 140.0, 13.0),   (0.0, 0.0, 13.0),  42.0, 1400, 1050, "bow-study.png"),
        "Stern":     ((0.0, -140.0, 13.0),  (0.0, 0.0, 13.0),  42.0, 1400, 1050, "stern-study.png"),
        "Drives":    ((-88.0, -102.0, 64.0),(0.0, -2.0, 9.0),  78.0, 1600, 1080, None),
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
        "BowDetail": "assembly-bow.png",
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

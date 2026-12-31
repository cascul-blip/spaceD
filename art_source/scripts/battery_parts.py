"""Mesh helpers shared by the heavy and light batteries."""

import bpy, bmesh
from math import cos, sin, pi
from mathutils import Vector

materials = [
    bpy.data.materials[n]
    for n in (
        "Gunmetal",
        "Secondary armor",
        "Structure",
        "Bores",
        "Glazing",
        "Ceramic",
        "Burnished barrel",
    )
]
steel, edge, dark, black, amber, white, blued = range(len(materials))


def tools(group):
    def node(name, parent, loc, data=None):
        ob = bpy.data.objects.new(name, data)
        group.objects.link(ob)
        ob.parent = parent
        ob.location = loc
        if not data:
            ob.empty_display_size = 0.6
        return ob

    def part(name, parent, vertices, faces, colors, bevel=0):
        mesh = bpy.data.meshes.new(name)
        center = sum(map(Vector, vertices), Vector()) / len(vertices)
        mesh.from_pydata([Vector(p) - center for p in vertices], [], faces)
        for mat in materials:
            mesh.materials.append(mat)
        for face, c in zip(mesh.polygons, colors):
            face.material_index = c
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        ob = node(name, parent, center, mesh)
        if bevel:
            mod = ob.modifiers.new("Edge break", "BEVEL")
            mod.width = bevel
            mod.segments = 2
            mod.harden_normals = True
            ob.modifiers.new("Face normals", "WEIGHTED_NORMAL")
        return ob

    # Each station is measured aft from the nose. Color applies to the following strip.
    def turn(name, parent, profile, N=96):
        verts = [
            (r * cos(2 * pi * i / N), -d, r * sin(2 * pi * i / N))
            for d, r, c in profile
            for i in range(N)
        ]
        faces = []
        colors = []
        for j, (_, _, c) in enumerate(profile):
            for i in range(N):
                k = (i + 1) % N
                a = j * N
                b = (a + N) % len(verts)
                faces.append((a + i, a + k, b + k, b + i))
                colors.append(c)
        return part(name, parent, verts, faces, colors)

    def block(name, parent, x, d, z, w, l, h, c, b=0.05):
        verts = [
            (x + i * w / 2, -d + j * l / 2, z + k * h / 2)
            for i in (-1, 1)
            for j in (-1, 1)
            for k in (-1, 1)
        ]
        faces = [
            (0, 1, 3, 2),
            (4, 5, 7, 6),
            (0, 1, 5, 4),
            (2, 3, 7, 6),
            (0, 2, 6, 4),
            (1, 3, 7, 5),
        ]
        return part(name, parent, verts, faces, [c] * 6, b)

    return node, turn, block

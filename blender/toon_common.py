"""Delade hjälpfunktioner för Ghibli-toon-renderingarna (Blender, bakgrundsläge).

Toon-shadern: Diffuse BSDF -> Shader to RGB -> ColorRamp (konstanta steg) styr en
blandning mellan en skuggfärg och en ljusfärg per material, plus en valfri
glans-highlight (Glossy -> Shader to RGB -> ColorRamp). Resultatet går ut via en
Emission-nod så att färgerna blir exakt de vi anger (kräver EEVEE).
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

OUTLINE_COLOR = (0.012, 0.007, 0.006, 1.0)  # linjär; varm mörkbrun kontur  # varm mörkbrun kontur, inte ren svart


def reset_scene(world_color=(1.0, 0.93, 0.85), world_strength=0.25):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = eng
            break
        except TypeError:
            continue
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.eevee.taa_render_samples = 64

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*world_color, 1.0)  # omgivningsljus
    bg.inputs["Strength"].default_value = world_strength
    return scene


def add_sun(direction, color=(1.0, 0.93, 0.8), strength=3.0):
    light = bpy.data.lights.new("Sun", "SUN")
    light.color = color
    light.energy = strength
    light.angle = math.radians(2.0)
    ob = bpy.data.objects.new("Sun", light)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return ob


def _sock(sockets, name, typ=None):
    for s in sockets:
        if s.name == name and (typ is None or s.type == typ):
            return s
    raise KeyError(name)


def _ramp(nodes, stops):
    r = nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "CONSTANT"
    els = r.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    els[0].position = stops[0][0]
    els[0].color = (stops[0][1],) * 3 + (1.0,)
    for pos, val in stops[1:]:
        e = els.new(pos)
        e.color = (val,) * 3 + (1.0,)
    return r


def srgb(c):
    """sRGB (som i en färgväljare) -> linjär, så att angivna färger syns som de skrivs."""
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# Global kantljusinställning (sätts av byggskripten): (sRGB-färg, styrka, riktning)
RIM = None


def toon_material(name, lit, shadow, spec=None, spec_strength=0.45, bands=None):
    """lit/shadow: sRGB-tupler. spec: sRGB för glans-highlight (metall/lack) eller None.

    bands: ColorRamp-steg [(position, blandvärde 0..1)] för ljus/skugga.
    """
    bands = bands or [(0.0, 0.0), (0.16, 0.45), (0.42, 1.0)]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes, links = nt.nodes, nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")

    diff = nodes.new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (1, 1, 1, 1)
    s2r = nodes.new("ShaderNodeShaderToRGB")
    links.new(diff.outputs[0], s2r.inputs[0])
    ramp = _ramp(nodes, bands)
    links.new(s2r.outputs["Color"], ramp.inputs["Fac"])

    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    _sock(mix.inputs, "A", "RGBA").default_value = (*srgb(shadow), 1.0)
    _sock(mix.inputs, "B", "RGBA").default_value = (*srgb(lit), 1.0)
    links.new(ramp.outputs["Color"], _sock(mix.inputs, "Factor", "VALUE"))
    color_out = _sock(mix.outputs, "Result", "RGBA")

    if spec is not None:
        gloss = nodes.new("ShaderNodeBsdfGlossy")
        gloss.inputs["Roughness"].default_value = 0.3
        s2r2 = nodes.new("ShaderNodeShaderToRGB")
        links.new(gloss.outputs[0], s2r2.inputs[0])
        ramp2 = _ramp(nodes, [(0.0, 0.0), (0.55, spec_strength)])
        links.new(s2r2.outputs["Color"], ramp2.inputs["Fac"])
        add = nodes.new("ShaderNodeMix")
        add.data_type = "RGBA"
        add.blend_type = "ADD"
        links.new(ramp2.outputs["Color"], _sock(add.inputs, "Factor", "VALUE"))
        links.new(color_out, _sock(add.inputs, "A", "RGBA"))
        _sock(add.inputs, "B", "RGBA").default_value = (*srgb(spec), 1.0)
        color_out = _sock(add.outputs, "Result", "RGBA")

    if RIM is not None:
        color_out = _add_rim(nodes, links, color_out, *RIM)

    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = 1.0
    links.new(color_out, emit.inputs["Color"])
    links.new(emit.outputs[0], out.inputs["Surface"])
    return mat


def _add_rim(nodes, links, color_out, rim_color, strength, direction):
    """Skarp, varm ljuskant på ytor som både vetter mot `direction` (världsrymd)
    och ligger nära silhuetten (Layer Weight > Facing)."""
    geo = nodes.new("ShaderNodeNewGeometry")
    dot = nodes.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = Vector(direction).normalized()
    links.new(geo.outputs["Normal"], dot.inputs[0])
    side = _ramp(nodes, [(0.0, 0.0), (0.25, 1.0)])
    links.new(dot.outputs["Value"], side.inputs["Fac"])
    lw = nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    edge = _ramp(nodes, [(0.0, 0.0), (0.5, 1.0)])
    links.new(lw.outputs["Facing"], edge.inputs["Fac"])
    mul = nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    links.new(side.outputs["Color"], mul.inputs[0])
    links.new(edge.outputs["Color"], mul.inputs[1])
    amt = nodes.new("ShaderNodeMath")
    amt.operation = "MULTIPLY"
    amt.inputs[1].default_value = strength
    links.new(mul.outputs[0], amt.inputs[0])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "SCREEN"
    links.new(amt.outputs[0], _sock(mix.inputs, "Factor", "VALUE"))
    links.new(color_out, _sock(mix.inputs, "A", "RGBA"))
    _sock(mix.inputs, "B", "RGBA").default_value = (*srgb(rim_color), 1.0)
    return _sock(mix.outputs, "Result", "RGBA")


def outline_material():
    mat = bpy.data.materials.get("Outline")
    if mat:
        return mat
    mat = bpy.data.materials.new("Outline")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = OUTLINE_COLOR
    mat.node_tree.links.new(emit.outputs[0], out.inputs["Surface"])
    mat.use_backface_culling = True
    return mat


def mesh_object(name, bm, mats, outline=0.0, smooth=True, thickness=0.0):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        ob.data.materials.append(m)
    if thickness > 0:
        sol = ob.modifiers.new("Thickness", "SOLIDIFY")
        sol.thickness = thickness
        sol.offset = 0.0
    if outline > 0:
        ob.data.materials.append(outline_material())
        sol = ob.modifiers.new("Outline", "SOLIDIFY")
        sol.thickness = outline
        sol.offset = 1.0
        sol.use_flip_normals = True
        sol.use_rim = False
        sol.material_offset = len(mats)
    return ob


def lathe(profile, segments=24, cap_top=True, cap_bottom=True, offset=(0.0, 0.0)):
    """profile: lista av (z, rx, ry[, x_off]) uppifrån och ned; offset=(x, y) för hela
    formen. Returnerar bmesh."""
    bm = bmesh.new()
    rings = []
    for p in profile:
        z, rx, ry = p[:3]
        xo = p[3] if len(p) > 3 else 0.0
        ring = []
        for i in range(segments):
            a = 2 * math.pi * i / segments
            ring.append(bm.verts.new((offset[0] + xo + rx * math.cos(a), offset[1] + ry * math.sin(a), z)))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_top:
        bm.faces.new(list(reversed(rings[0])))
    if cap_bottom:
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def sphere(radius=1.0, scale=(1, 1, 1), loc=(0, 0, 0), u=24, v=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=radius)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*scale, 1)), verts=bm.verts)
    return bm


def cone(r1, r2, depth, loc=(0, 0, 0), segments=32, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                          radius1=r1, radius2=r2, depth=depth)
    m = Matrix.Translation(loc)
    if rot is not None:
        m = m @ rot
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts)
    return bm


def box(size, loc=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(loc) @ Matrix.Diagonal((*size, 1)), verts=bm.verts)
    return bm


def empty(name, loc, parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent is not None:
        attach(ob, parent)
    return ob


def attach(child, parent):
    """Parenta utan att flytta barnet (barnets geometri ligger i världskoordinater)."""
    bpy.context.view_layer.update()
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()

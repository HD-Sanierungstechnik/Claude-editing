"""Stilisierte 3D-Figuren (Pixar-Anmutung) aus Grundkörpern: Milo (21) und Oma Rose (75).

Jede Figur liefert Steuer-Empties: root, pelvis, torso, head, eyes (Blick), lids (Lidschluss),
brows (Winkel/Höhe), mouth (Lächeln/Öffnung), Arme (shoulder/elbow/wrist), Beine.
Gesicht schaut nach -y. Einheiten: Meter.
"""
import math
import random

import bmesh
import bpy
import mathutils

R = math.radians
V = mathutils.Vector


def link(o, parent=None):
    if o.name not in bpy.context.scene.collection.objects:
        try:
            bpy.context.scene.collection.objects.link(o)
        except RuntimeError:
            pass
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.05
    link(e, parent)
    e.location = loc
    return e


def mat(name, rgb, rough=0.5, sss=0.0, coat=0.0, sheen=0.0, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.03
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def smooth(o, level=1):
    for p in o.data.polygons:
        p.use_smooth = True
    if level:
        mod = o.modifiers.new("sub", "SUBSURF")
        mod.levels = level
        mod.render_levels = level
    return o


def sphere(name, r, loc, m, parent=None, scale=(1, 1, 1), seg=24, ring=16, rot=(0, 0, 0), sub=0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o, parent)
    o.location = loc
    o.scale = scale
    o.rotation_euler = rot
    me.materials.append(m)
    smooth(o, sub)
    return o


def rbox(name, size, loc, m, parent=None, rot=(0, 0, 0), sub=2, bevel=None):
    """Abgerundeter Quader (Subdivision auf Würfel)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o, parent)
    for v in me.vertices:
        v.co = V((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o.location = loc
    o.rotation_euler = rot
    me.materials.append(m)
    if bevel is None:
        bevel = min(size) * 0.3
    if bevel:
        bv = o.modifiers.new("bev", "BEVEL")
        bv.width = bevel
        bv.segments = 3
    smooth(o, sub)
    return o


def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0), verts=24, sub=0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o, parent)
    o.location = loc
    o.rotation_euler = rot
    me.materials.append(m)
    smooth(o, sub)
    return o


def torus(name, R_, r, loc, m, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=40, minor_segments=10,
                                     location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    for c in o.users_collection:
        c.objects.unlink(o)
    link(o, parent)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def curve_tube(name, pts, bevel, m, parent=None):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = bevel
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    link(o, parent)
    cu.materials.append(m)
    return o


def half_sphere(name, r, m, parent=None):
    """Oberes Lid: Halbkugel (z >= 0)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=r)
    kill = [v for v in bm.verts if v.co.z < -1e-4]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o, parent)
    me.materials.append(m)
    sol = o.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.004
    smooth(o, 0)
    return o


class Char:
    pass


PAL = {
    #        skin               lip                 iris               hair                 brow                top                 top2               pants              shoe              metal
    "milo": [(0.60, 0.34, 0.22), (0.38, 0.11, 0.09), (0.28, 0.16, 0.07), (0.025, 0.014, 0.008), (0.06, 0.035, 0.02), (0.80, 0.45, 0.03), (0.62, 0.33, 0.02), (0.05, 0.07, 0.14), (0.92, 0.92, 0.92), (0.08, 0.08, 0.09)],
    "oma": [(0.82, 0.55, 0.45), (0.55, 0.18, 0.2), (0.25, 0.42, 0.62), (0.8, 0.8, 0.82), (0.72, 0.72, 0.74), (0.45, 0.32, 0.70), (0.95, 0.93, 0.9), (0.18, 0.16, 0.2), (0.25, 0.15, 0.12), (0.85, 0.68, 0.35)],
    "teacher": [(0.78, 0.52, 0.40), (0.50, 0.20, 0.18), (0.20, 0.30, 0.20), (0.55, 0.55, 0.57), (0.40, 0.40, 0.42), (0.17, 0.10, 0.06), (0.93, 0.93, 0.95), (0.14, 0.14, 0.17), (0.12, 0.07, 0.04), (0.6, 0.6, 0.62)],
    "girl": [(0.45, 0.26, 0.16), (0.45, 0.13, 0.12), (0.22, 0.13, 0.06), (0.03, 0.02, 0.015), (0.04, 0.025, 0.015), (0.12, 0.42, 0.30), (0.95, 0.93, 0.88), (0.25, 0.3, 0.45), (0.9, 0.3, 0.35), (0.85, 0.68, 0.35)],
    "boy": [(0.85, 0.62, 0.50), (0.60, 0.25, 0.22), (0.20, 0.45, 0.70), (0.85, 0.65, 0.25), (0.55, 0.40, 0.15), (0.12, 0.28, 0.65), (0.08, 0.18, 0.45), (0.30, 0.30, 0.32), (0.2, 0.2, 0.22), (0.5, 0.5, 0.5)],
}


def build(kind, origin=(0, 0, 0)):
    random.seed({"milo": 3, "oma": 9, "teacher": 5, "girl": 11, "boy": 13}[kind])
    P = PAL[kind]
    hood = kind in ("milo", "boy")
    c = Char()
    c.kind = kind
    milo = kind == "milo"
    skin_rgb = P[0]
    SK = mat(f"{kind}_skin", skin_rgb, 0.45, sss=0.25)
    LIP = mat(f"{kind}_lip", P[1], 0.35, sss=0.2)
    MOUTH_IN = mat(f"{kind}_mouthin", (0.12, 0.02, 0.03), 0.6)
    TEETH = mat(f"{kind}_teeth", (0.92, 0.9, 0.85), 0.3)
    SCL = mat(f"{kind}_sclera", (0.95, 0.94, 0.92), 0.15, coat=1.0)
    IRIS = mat(f"{kind}_iris", P[2], 0.2, coat=1.0)
    PUP = mat(f"{kind}_pupil", (0.01, 0.01, 0.01), 0.1, coat=1.0)
    HAIR = mat(f"{kind}_hair", P[3], 0.55, sheen=0.15)
    BROW = mat(f"{kind}_brow", P[4], 0.6)
    TOP = mat(f"{kind}_top", P[5], 0.85, sheen=0.3)
    TOP2 = mat(f"{kind}_top2", P[6], 0.85, sheen=0.3)
    PANTS = mat(f"{kind}_pants", P[7], 0.8, sheen=0.2)
    SHOE = mat(f"{kind}_shoe", P[8], 0.5)
    METAL = mat(f"{kind}_metal", P[9], 0.25, metal=1.0)
    GLASS = mat(f"{kind}_glass", (1, 1, 1), 0.0)
    gb = GLASS.node_tree.nodes["Principled BSDF"]
    gb.inputs["Transmission Weight"].default_value = 1.0
    gb.inputs["IOR"].default_value = 1.2
    c.mats = dict(SK=SK, TOP=TOP)

    root = empty(f"{kind}_root", origin)
    pelvis = empty(f"{kind}_pelvis", (0, 0, 0.5), root)
    torso = empty(f"{kind}_torso", (0, 0, 0.05), pelvis)
    # Körper
    if hood:
        rbox(f"{kind}_chest", (0.40, 0.25, 0.44), (0, 0, 0.24), TOP, torso)
        torus(f"{kind}_hood", 0.13, 0.05, (0, 0.06, 0.47), TOP2, torso, rot=(R(70), 0, 0))
        rbox(f"{kind}_pocket", (0.24, 0.02, 0.1), (0, -0.125, 0.1), TOP2, torso)
        for sx in (-0.04, 0.04):
            curve_tube(f"{kind}_string", [V((sx, -0.13, 0.42)), V((sx * 1.2, -0.14, 0.33)), V((sx, -0.135, 0.26))], 0.004,
                       TOP2, torso)
    elif kind == "teacher":
        rbox(f"{kind}_chest", (0.44, 0.27, 0.46), (0, 0, 0.24), TOP, torso)
        rbox(f"{kind}_shirt", (0.13, 0.02, 0.2), (0, -0.135, 0.36), TOP2, torso)
        rbox(f"{kind}_tie", (0.04, 0.012, 0.2), (0, -0.148, 0.33), mat(f"{kind}_tiem", (0.55, 0.08, 0.08), 0.5, sheen=0.4), torso)
        for sx in (-1, 1):
            rbox(f"{kind}_lapel{sx}", (0.06, 0.015, 0.2), (sx * 0.075, -0.14, 0.36), TOP, torso, rot=(0, R(sx * 18), 0))
        sphere(f"{kind}_btn", 0.012, (0.0, -0.142, 0.12), METAL, torso)
    else:
        rbox(f"{kind}_chest", (0.40, 0.27, 0.42), (0, 0, 0.23), TOP, torso)
        rbox(f"{kind}_blouse", (0.14, 0.02, 0.16), (0, -0.135, 0.36), TOP2, torso)
        for z in (0.30, 0.22, 0.14):
            sphere(f"{kind}_btn", 0.012, (0.045, -0.14, z), METAL, torso)
    rbox(f"{kind}_hips", (0.36, 0.26, 0.16), (0, 0, 0.0), PANTS, pelvis)
    cyl(f"{kind}_neck", 0.05, 0.08, (0, 0, 0.45), SK, torso)

    # Kopf
    head = empty(f"{kind}_head", (0, 0, 0.47), torso)
    HR = 0.17
    hc = empty(f"{kind}_hc", (0, 0, 0.16), head)  # Kopfmitte
    skull = sphere(f"{kind}_skull", HR, (0, 0, 0), SK, hc, scale=(1.0, 0.95, 1.08) if milo else ((1.0, 0.95, 1.12) if kind == "teacher" else (1.04, 0.97, 1.0)), sub=1)
    sphere(f"{kind}_nose", 0.028 if milo else 0.032, (0, -HR * 0.98, -0.02), SK, hc, scale=(1.0, 1.1, 1.2), sub=1)
    for sx in (-1, 1):
        sphere(f"{kind}_ear", 0.04, (sx * HR * 0.98, 0.0, -0.01), SK, hc, scale=(0.45, 0.8, 1.1), sub=1)
        if kind in ("oma", "girl"):
            sphere(f"{kind}_cheek", 0.05, (sx * 0.075, -HR * 0.78, -0.045), mat(f"blush{sx}", (0.85, 0.42, 0.38), 0.5, sss=0.3), hc,
                   scale=(0.8, 0.35, 0.5))

    # Augen
    c.eyes, c.lids, c.lowlids, c.brows = [], [], [], []
    ER = {"milo": 0.042, "oma": 0.036, "teacher": 0.034, "girl": 0.044, "boy": 0.04}[kind]
    for sx in (-1, 1):
        ep = empty(f"{kind}_eyep{sx}", (sx * 0.062, -HR * 0.80, 0.03), hc)
        eye = empty(f"{kind}_eye{sx}", (0, 0, 0), ep)
        sphere(f"{kind}_sclera{sx}", ER, (0, 0, 0), SCL, eye, seg=32, ring=20)
        cyl(f"{kind}_iris{sx}", ER * 0.55, 0.004, (0, -ER * 0.93, 0), IRIS, eye, rot=(R(90), 0, 0), verts=32)
        cyl(f"{kind}_pupil{sx}", ER * 0.27, 0.005, (0, -ER * 0.95, 0), PUP, eye, rot=(R(90), 0, 0), verts=24)
        c.eyes.append(eye)
        lid = empty(f"{kind}_lidp{sx}", (0, 0, 0), ep)
        half_sphere(f"{kind}_lid{sx}", ER * 1.07, SK, lid)
        c.lids.append(lid)
        low = empty(f"{kind}_lowp{sx}", (0, 0, 0), ep)
        lo = half_sphere(f"{kind}_low{sx}", ER * 1.06, SK, low)
        c.lowlids.append(low)
        bp = empty(f"{kind}_browp{sx}", (sx * 0.064, -HR * 0.86, 0.095 if milo else 0.085), hc)
        L = 0.05 if milo else 0.045
        curve_tube(f"{kind}_brow{sx}", [V((-L, 0, -0.004)), V((0, 0, 0.006)), V((L, 0, -0.004))],
                   0.011 if milo else 0.008, BROW, bp)
        c.brows.append(bp)

    # Mund: Bezier-Lippe + dunkle Mundhöhle (Öffnung über Skalierung)
    mp = empty(f"{kind}_mouthp", (0, -HR * 0.88, -0.085), hc)
    c.mouth_in = sphere(f"{kind}_mouthin", 0.035, (0, 0.012, 0), MOUTH_IN, mp, scale=(1.0, 0.5, 0.05))
    c.teeth = rbox(f"{kind}_teeth", (0.045, 0.01, 0.012), (0, -0.004, 0.006), TEETH, mp, sub=1)
    c.lip = curve_tube(f"{kind}_lip", [V((-0.04, 0, 0)), V((0, -0.006, 0)), V((0.04, 0, 0))], 0.009, LIP, mp)
    c.mouthp = mp

    # Haare
    if milo:
        for i in range(70):
            th = random.uniform(0, math.tau)
            ph = random.uniform(R(-10), R(80))
            if math.sin(th) < -0.55 and ph < R(30):  # Stirn frei lassen
                continue
            d = V((math.cos(th) * math.cos(ph), math.sin(th) * math.cos(ph) * 0.95, math.sin(ph) * 1.08))
            p = d * (HR * 0.98) + V((0, 0.0, 0.03))
            sphere(f"{kind}_curl{i}", random.uniform(0.038, 0.052), p, HAIR, hc, sub=0, seg=16, ring=10,
                   scale=(1, 1, random.uniform(0.8, 1.1)))
        for i in range(7):  # Locken in die Stirn
            x = -0.09 + i * 0.03
            sphere(f"{kind}_fringe{i}", random.uniform(0.03, 0.038), (x, -HR * 0.66, 0.15 + random.uniform(-0.005, 0.012)),
                   HAIR, hc, seg=16, ring=10)
        # Brille
        for sx in (-1, 1):
            torus(f"{kind}_rim{sx}", 0.05, 0.0045, (sx * 0.064, -HR * 1.0, 0.03), METAL, hc, rot=(R(90), 0, 0))
            curve_tube(f"{kind}_temple{sx}", [V((sx * 0.112, -HR * 1.0, 0.035)), V((sx * 0.16, -0.05, 0.03)),
                                               V((sx * 0.165, 0.03, 0.0))], 0.004, METAL, hc)
        curve_tube(f"{kind}_bridge", [V((-0.016, -HR * 1.02, 0.04)), V((0, -HR * 1.04, 0.05)), V((0.016, -HR * 1.02, 0.04))],
                   0.004, METAL, hc)
    elif kind == "teacher":
        # kurze graue Haare, hohe Stirn, Schnurrbart
        sphere(f"{kind}_cap", HR * 1.02, (0, 0.06, 0.035), HAIR, hc, scale=(1.05, 1.0, 1.0), rot=(R(-38), 0, 0), sub=1)
        for sx in (-1, 1):
            sphere(f"{kind}_side{sx}", 0.06, (sx * HR * 0.92, 0.03, 0.02), HAIR, hc, scale=(0.5, 1.0, 0.9), sub=1)
        curve_tube(f"{kind}_stache", [V((-0.05, -HR * 0.9, -0.065)), V((-0.02, -HR * 0.99, -0.052)), V((0, -HR * 1.0, -0.055)),
                                       V((0.02, -HR * 0.99, -0.052)), V((0.05, -HR * 0.9, -0.065))], 0.012, HAIR, hc)
    elif kind == "girl":
        sphere(f"{kind}_cap", HR * 1.04, (0, 0.03, 0.04), HAIR, hc, scale=(1.05, 1.0, 1.02), rot=(R(-22), 0, 0), sub=1)
        sphere(f"{kind}_tail", 0.07, (0, 0.2, 0.06), HAIR, hc, scale=(0.8, 0.9, 1.5), sub=1)
        torus(f"{kind}_scrunchie", 0.035, 0.012, (0, 0.17, 0.11), mat(f"{kind}_scr", (0.95, 0.75, 0.2), 0.6), hc, rot=(R(70), 0, 0))
        for i in range(6):
            sphere(f"{kind}_bang{i}", 0.035, (-0.085 + i * 0.034, -HR * 0.72, 0.13 - abs(i - 2.5) * 0.008), HAIR, hc,
                   scale=(1.0, 0.8, 1.2), seg=16, ring=10)
    elif kind == "boy":
        sphere(f"{kind}_cap", HR * 1.03, (0, 0.03, 0.05), HAIR, hc, scale=(1.03, 1.0, 1.0), rot=(R(-30), 0, 0), sub=1)
        for i in range(9):
            x = -0.11 + i * 0.0275
            cone_ = sphere(f"{kind}_spike{i}", 0.032, (x, -HR * 0.6 + abs(x) * 0.3, 0.16 + random.uniform(0, 0.02)), HAIR, hc,
                           scale=(1.0, 0.9, 1.6), rot=(R(-35), R(x * 120), 0), seg=16, ring=10)
    else:
        sphere(f"{kind}_cap", HR * 1.03, (0, 0.05, 0.05), HAIR, hc, scale=(1.04, 1.0, 1.0), rot=(R(-25), 0, 0), sub=1)
        sphere(f"{kind}_bun", 0.075, (0, 0.06, 0.18), HAIR, hc, sub=1)
        for i in range(10):
            th = R(200 + i * 14)
            sphere(f"{kind}_wave{i}", 0.04, (math.cos(th) * HR * 0.98, math.sin(th) * HR * 0.6 + 0.01, 0.07 + 0.02 * math.sin(i)),
                   HAIR, hc, seg=16, ring=10)
        # Halbbrille tief auf der Nase + Kette
        for sx in (-1, 1):
            torus(f"{kind}_rim{sx}", 0.036, 0.0035, (sx * 0.05, -HR * 1.06, -0.02), METAL, hc, rot=(R(80), 0, 0))
            curve_tube(f"{kind}_temple{sx}", [V((sx * 0.086, -HR * 1.04, -0.015)), V((sx * 0.155, -0.06, 0.02)),
                                               V((sx * 0.17, 0.03, 0.0))], 0.003, METAL, hc)
        curve_tube(f"{kind}_bridge", [V((-0.014, -HR * 1.08, -0.01)), V((0, -HR * 1.1, 0.0)), V((0.014, -HR * 1.08, -0.01))],
                   0.003, METAL, hc)
        curve_tube(f"{kind}_chain", [V((-0.17, 0.0, -0.02)), V((-0.15, -0.06, -0.16)), V((0, -0.12, -0.24)),
                                      V((0.15, -0.06, -0.16)), V((0.17, 0.0, -0.02))], 0.0018, METAL, hc)
        sphere(f"{kind}_earring", 0.012, (-HR * 1.0, -0.01, -0.06), mat("pearl", (0.95, 0.93, 0.88), 0.15, coat=1), hc)
        sphere(f"{kind}_earring2", 0.012, (HR * 1.0, -0.01, -0.06), mat("pearl2", (0.95, 0.93, 0.88), 0.15, coat=1), hc)
    c.glasses_lenses = []

    # Arme
    c.arm = {}
    for side, sx in (("L", -1), ("R", 1)):
        sh = empty(f"{kind}_sh{side}", (sx * 0.22, 0, 0.40), torso)
        sphere(f"{kind}_shoulder{side}", 0.07, (0, 0, 0), TOP, sh, sub=0)
        sphere(f"{kind}_upper{side}", 0.06, (0, 0, -0.13), TOP, sh, scale=(1, 1, 2.6))
        el = empty(f"{kind}_el{side}", (0, 0, -0.27), sh)
        sphere(f"{kind}_fore{side}", 0.052, (0, 0, -0.11), TOP if milo else TOP, el, scale=(1, 1, 2.4))
        if hood or kind == "teacher":
            torus(f"{kind}_cuff{side}", 0.045, 0.014, (0, 0, -0.22), TOP2, el)
        wr = empty(f"{kind}_wr{side}", (0, 0, -0.24), el)
        sphere(f"{kind}_palm{side}", 0.042, (0, 0, -0.04), SK, wr, scale=(0.75, 1.1, 1.05))
        for k in range(4):
            sphere(f"{kind}_finger{side}{k}", 0.013, (0.0, -0.03 + k * 0.02, -0.09), SK, wr, scale=(1, 1, 2.6))
        sphere(f"{kind}_thumb{side}", 0.014, (sx * -0.025, -0.04, -0.05), SK, wr, scale=(1, 1, 2.2), rot=(R(30), 0, 0))
        c.arm[side] = (sh, el, wr)
    c.leg = {}
    for side, sx in (("L", -1), ("R", 1)):
        hp = empty(f"{kind}_hip{side}", (sx * 0.1, 0, 0), pelvis)
        sphere(f"{kind}_thigh{side}", 0.085, (0, 0, -0.2), PANTS, hp, scale=(1, 1, 2.6))
        kn = empty(f"{kind}_knee{side}", (0, 0, -0.42), hp)
        sphere(f"{kind}_shin{side}", 0.068, (0, 0, -0.2), PANTS, kn, scale=(1, 1, 3.0))
        rbox(f"{kind}_shoe{side}", (0.12, 0.24, 0.09), (0, -0.05, -0.43), SHOE, kn, sub=2)
        c.leg[side] = (hp, kn)

    c.root, c.pelvis, c.torso, c.head, c.hc = root, pelvis, torso, head, hc
    return c


# ---------------------------------------------------------------- Mimik und Pose
EXPR = {
    #          lid_up(0=offen..1=zu) brow_ang brow_z  smile  open  look(x,z)
    "neutral": dict(lid=0.25, low=0.1, bang=0, bz=0.0, smile=0.0, open=0.0),
    "stress": dict(lid=0.05, low=0.0, bang=-18, bz=0.004, smile=-0.6, open=0.25),
    "twitch": dict(lid=0.45, low=0.35, bang=-22, bz=-0.004, smile=-0.4, open=0.05),
    "shock": dict(lid=-0.1, low=-0.05, bang=18, bz=0.02, smile=-0.2, open=1.0),
    "skeptic": dict(lid=0.4, low=0.15, bang=0, bz=0.0, smile=0.15, open=0.0, raise_one=True),
    "calm": dict(lid=0.35, low=0.15, bang=0, bz=0.0, smile=0.35, open=0.0),
    "smile": dict(lid=0.3, low=0.3, bang=6, bz=0.006, smile=0.9, open=0.15),
    "impatient": dict(lid=0.1, low=0.05, bang=12, bz=0.01, smile=-0.3, open=0.1),
    "amazed": dict(lid=-0.05, low=0.0, bang=15, bz=0.016, smile=0.3, open=0.6),
}


def lerpd(a, b, t):
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k, 0), b.get(k, 0)
        if isinstance(va, bool) or isinstance(vb, bool):
            out[k] = vb if t > 0.5 else va
        else:
            out[k] = va + (vb - va) * t
    return out


def face(c, e, look=(0.0, 0.0), blink=0.0):
    """e: dict aus EXPR (oder gemischt)."""
    lid = min(1.0, e["lid"] + blink * (1 - e["lid"]))
    for i, (lp, lo) in enumerate(zip(c.lids, c.lowlids)):
        # Oberlid: bei 0 offen (nach hinten gedreht), bei 1 geschlossen
        lp.rotation_euler = (R(-95 + 175 * lid), 0, 0)
        lo.rotation_euler = (R(265 - 65 * e["low"]), 0, 0)
    for eye in c.eyes:
        eye.rotation_euler = (R(look[1]), 0, R(look[0]))
    for i, bp in enumerate(c.brows):
        sx = -1 if i == 0 else 1
        ang = e["bang"]
        extra = 0.0
        if e.get("raise_one") and i == 1:
            extra = 0.02
            ang += 14
        bp.rotation_euler = (0, R(-sx * ang), 0)
        base = 0.095 if c.kind == "milo" else 0.085
        bp.location.z = base + e["bz"] + extra
    # Lippe: Mundwinkel hoch/runter, Mitte
    sp = c.lip.data.splines[0].bezier_points
    s = e["smile"]
    op = e["open"]
    w = 0.04 + 0.006 * s
    sp[0].co = V((-w, 0.004, 0.018 * s))
    sp[2].co = V((w, 0.004, 0.018 * s))
    sp[1].co = V((0, -0.006, -0.004 * abs(s) - 0.012 * op))
    for bp in sp:
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    c.mouth_in.scale = (1.0 + 0.2 * s, 0.5, 0.05 + 0.75 * op)
    c.mouth_in.location = (0, 0.012, -0.012 * op)
    c.teeth.hide_render = op < 0.2 and s < 0.6
    c.teeth.location = (0, -0.004, 0.006 - 0.004 * op)


def arm(c, side, sh=(0, 0, 0), el=0, wr=(0, 0, 0)):
    s, e, w = c.arm[side]
    s.rotation_euler = (R(sh[0]), R(sh[1]), R(sh[2]))
    e.rotation_euler = (R(el), 0, 0)
    w.rotation_euler = (R(wr[0]), R(wr[1]), R(wr[2]))


def seated(c, lean=0.0, head=(0, 0, 0)):
    c.pelvis.location = (0, 0, 0.5)
    for side in "LR":
        hp, kn = c.leg[side]
        hp.rotation_euler = (R(-90), 0, 0)
        kn.rotation_euler = (R(90), 0, 0)
    c.torso.rotation_euler = (R(lean), 0, 0)
    c.head.rotation_euler = (R(head[0]), R(head[1]), R(head[2]))


def standing(c, lean=0.0, head=(0, 0, 0)):
    c.pelvis.location = (0, 0, 0.88)
    for side in "LR":
        hp, kn = c.leg[side]
        hp.rotation_euler = (0, 0, 0)
        kn.rotation_euler = (0, 0, 0)
    c.torso.rotation_euler = (R(lean), 0, 0)
    c.head.rotation_euler = (R(head[0]), R(head[1]), R(head[2]))

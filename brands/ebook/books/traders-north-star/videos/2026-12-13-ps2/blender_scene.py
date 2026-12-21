"""PS2-Low-Poly-Reel in Blender (Cycles): Trader-Zimmer, Figur aus Blöcken, Item-Bühne mit dem Buch.

  python3 blender_scene.py OUT_DIR [--frames 1-945] [--res 1.0] [--samples 16] [--only SHOT]

res 1.0 = 360x640 (absichtlich niedrig, wird im Compositing pixelgenau auf 1080x1920 hochskaliert).
Texturen vorher mit gen_tex.py erzeugen.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
import mathutils

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shots import FPS, LENGTH, shot_at  # noqa: E402

ROOT = HERE.parents[5]
TEX = HERE / "build/tex"
BOOKTEX = ROOT / "remotion/public/book"

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--frames", default=f"1-{int(LENGTH * FPS)}")
ap.add_argument("--res", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=16)
ap.add_argument("--only", default="")
a = ap.parse_args(sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.render.resolution_x = int(360 * a.res)
sc.render.resolution_y = int(640 * a.res)
sc.render.image_settings.file_format = "PNG"
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 4
sc.cycles.filter_width = 0.6  # etwas härtere Kanten (PS2-Look)
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass

w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
WBG = w.node_tree.nodes["Background"]
WBG.inputs[0].default_value = (0.01, 0.012, 0.025, 1)
WBG.inputs[1].default_value = 1.0

# ------------------------------------------------------------------ Materialien
_imgs = {}


def img(path):
    p = str(path)
    if p not in _imgs:
        _imgs[p] = bpy.data.images.load(p)
    return _imgs[p]


def col(name, rgb, rough=0.8, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def texmat(name, path, rough=0.8, emit=0.0, alpha=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img(path)
    t.interpolation = "Closest"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    m["tex"] = t.name
    return m


def set_tex(m, path):
    m.node_tree.nodes[m["tex"]].image = img(path)


# ------------------------------------------------------------------ Geometrie
def boxo(name, size, loc, mat, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def plane(name, size, loc, rot, mat, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None)
    sc.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


R = math.radians

# ------------------------------------------------------------------ Zimmer
M = {
    "wall": col("wall", (0.20, 0.22, 0.30)),
    "floor": texmat("floor", TEX / "floor.png"),
    "desk": col("desk", (0.16, 0.11, 0.08), 0.6),
    "dark": col("dark", (0.03, 0.03, 0.035), 0.5),
    "chair": col("chair", (0.05, 0.05, 0.06), 0.5),
    "chair_acc": col("chair_acc", (0.55, 0.08, 0.10), 0.5),
    "bed": col("bed", (0.18, 0.24, 0.42)),
    "pillow": col("pillow", (0.8, 0.8, 0.78)),
    "lamp": col("lamp", (1.0, 0.8, 0.5), 0.5, 6.0),
    "poster": texmat("poster", TEX / "poster.png", emit=0.3),
    "window_night": col("win_n", (0.10, 0.20, 0.55), 0.5, 1.2),
    "frame": col("frame", (0.75, 0.75, 0.72)),
}
floor = plane("floor", (6, 6), (0, 0, 0), (0, 0, 0), M["floor"])
# Boden-UV kacheln
for l in floor.data.uv_layers.active.data:
    l.uv = (l.uv[0] * 8, l.uv[1] * 8)
plane("wall_back", (6, 3.2), (0, 2.3, 1.6), (R(90), 0, 0), M["wall"])
plane("wall_front", (6, 3.2), (0, -2.6, 1.6), (R(90), 0, 0), M["wall"])
plane("wall_left", (6, 3.2), (-2.3, 0, 1.6), (R(90), 0, R(90)), M["wall"])
plane("wall_right", (6, 3.2), (2.7, 0, 1.6), (R(90), 0, R(90)), M["wall"])
win = plane("window", (1.0, 1.1), (-2.28, 0.6, 1.6), (R(90), 0, R(90)), M["window_night"])
for dz in (-0.58, 0.58):
    boxo("wf", (0.06, 1.1, 0.06), (-2.27, 0.6, 1.6 + dz), M["frame"])
for dy in (-0.53, 0.0, 0.53):
    boxo("wf", (0.06, 0.06, 1.2), (-2.27, 0.6 + dy, 1.6), M["frame"])
plane("poster", (0.48, 0.64), (-1.3, 2.28, 1.75), (R(90), 0, R(180)), M["poster"])

# Schreibtisch
boxo("desk_top", (2.4, 0.75, 0.05), (0, 1.62, 0.74), M["desk"])
for x in (-1.15, 1.15):
    boxo("desk_leg", (0.06, 0.7, 0.72), (x, 1.62, 0.36), M["desk"])
boxo("keyboard", (0.5, 0.16, 0.025), (0, 1.38, 0.775), M["dark"])
boxo("mouse", (0.06, 0.1, 0.03), (0.38, 1.4, 0.775), M["dark"])

# Monitore: Rahmen + leuchtende Bildfläche (Textur wird pro Shot getauscht)
SCR = {}
for key, x, rz, tex in (("c", 0.0, 0.0, "scr_red_big"), ("l", -0.7, R(-24), "scr_red_side"), ("r", 0.7, R(24), "scr_red_side2")):
    piv = empty(f"mon_{key}", (x, 1.86, 1.08))
    piv.rotation_euler = (0, 0, rz)
    boxo("mon_frame", (0.66, 0.04, 0.42), (0, 0.02, 0), M["dark"], piv)
    boxo("mon_stand", (0.06, 0.06, 0.28), (0, 0.04, -0.3), M["dark"], piv)
    m = texmat(f"screen_{key}", TEX / f"{tex}.png", 0.4, emit=1.6)
    SCR[key] = m
    plane("screen", (0.62, 0.38), (0, -0.002, 0), (R(90), 0, R(180)), m, piv)
    # UV der Bildfläche: Bild nicht gespiegelt
    s = bpy.context.object
    for l in s.data.uv_layers.active.data:
        l.uv = (1 - l.uv[0], l.uv[1])

# Lampe
boxo("lamp_base", (0.14, 0.14, 0.03), (0.98, 1.75, 0.78), M["dark"])
boxo("lamp_arm", (0.03, 0.03, 0.4), (0.98, 1.75, 0.98), M["dark"])
lamp_head = boxo("lamp_head", (0.16, 0.12, 0.08), (0.94, 1.62, 1.16), M["lamp"])

# Bett
boxo("bed", (1.0, 2.0, 0.42), (1.95, 0.0, 0.21), M["bed"])
boxo("pillow", (0.8, 0.3, 0.12), (1.95, 0.85, 0.48), M["pillow"])

# Zettel + Stift (Schreibszene)
paper = plane("paper", (0.24, 0.32), (0.02, 1.2, 0.767), (0, 0, R(8)), texmat("paper", TEX / "paper.png", 0.9))

# Stuhl
chair = empty("chair", (0, 0.62, 0))
boxo("seat", (0.5, 0.5, 0.08), (0, 0, 0.44), M["chair"], chair)
boxo("back", (0.5, 0.08, 0.75), (0, -0.25, 0.88), M["chair"], chair)
boxo("back_acc", (0.12, 0.085, 0.7), (0, -0.25, 0.88), M["chair_acc"], chair)
boxo("post", (0.06, 0.06, 0.38), (0, 0, 0.2), M["dark"], chair)
boxo("foot", (0.6, 0.06, 0.04), (0, 0, 0.03), M["dark"], chair)
boxo("foot2", (0.06, 0.6, 0.04), (0, 0, 0.03), M["dark"], chair)

# ------------------------------------------------------------------ Figur (Blöcke, flach schattiert)
SK = col("skin", (0.62, 0.40, 0.27), 0.7)
SH = col("shirt", (0.86, 0.86, 0.84), 0.85)
PA = col("pants", (0.07, 0.08, 0.13), 0.8)
HA = col("hair", (0.06, 0.04, 0.03), 0.6)
SO = col("shoes", (0.9, 0.9, 0.9), 0.6)
FACE = texmat("face", TEX / "face_neutral.png", 0.7, alpha=True)

root = empty("root", (0, 0.66, 0))
pelvis = empty("pelvis", (0, 0, 0.52), root)
boxo("hips", (0.36, 0.24, 0.16), (0, 0, 0.02), PA, pelvis)
torso = empty("torso", (0, 0, 0.08), pelvis)
boxo("chest", (0.44, 0.24, 0.50), (0, 0, 0.27), SH, torso)
boxo("neck", (0.1, 0.1, 0.08), (0, 0, 0.55), SK, torso)
headp = empty("headp", (0, 0, 0.56), torso)
bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.15, location=(0, 0, 0))
head = bpy.context.object
head.scale = (1.0, 0.95, 1.15)
bpy.ops.object.transform_apply(scale=True)
head.location = (0, 0.0, 0.17)
head.parent = headp
head.data.materials.append(SK)
face = plane("faceplane", (0.24, 0.24), (0, 0.142, 0.16), (R(90), 0, R(180)), FACE, headp)
for l in face.data.uv_layers.active.data:
    l.uv = (1 - l.uv[0], l.uv[1])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.17, location=(0, 0, 0))
hair = bpy.context.object
hair.scale = (1.02, 1.0, 0.75)
bpy.ops.object.transform_apply(scale=True)
hair.location = (0, -0.03, 0.27)
hair.parent = headp
hair.data.materials.append(HA)
boxo("ear", (0.3, 0.05, 0.07), (0, 0.0, 0.17), SK, headp)

ARM = {}
for side, sx in (("L", -1), ("R", 1)):
    sh = empty(f"sh{side}", (sx * 0.27, 0, 0.47), torso)
    boxo("sleeve", (0.13, 0.13, 0.16), (0, 0, -0.06), SH, sh)
    boxo("upper", (0.1, 0.1, 0.28), (0, 0, -0.14), SK, sh)
    el = empty(f"el{side}", (0, 0, -0.28), sh)
    boxo("fore", (0.09, 0.09, 0.26), (0, 0, -0.13), SK, el)
    hd = empty(f"hand{side}", (0, 0, -0.27), el)
    boxo("hand", (0.09, 0.06, 0.1), (0, 0, -0.03), SK, hd)
    ARM[side] = (sh, el, hd)
LEG = {}
for side, sx in (("L", -1), ("R", 1)):
    hp = empty(f"hip{side}", (sx * 0.1, 0, 0), pelvis)
    boxo("thigh", (0.15, 0.15, 0.44), (0, 0, -0.22), PA, hp)
    kn = empty(f"knee{side}", (0, 0, -0.44), hp)
    boxo("shin", (0.13, 0.13, 0.42), (0, 0, -0.21), PA, kn)
    boxo("shoe", (0.14, 0.24, 0.08), (0, 0.05, -0.45), SO, kn)
    LEG[side] = (hp, kn)

# Buch in der Hand (Leseszene) und Stift
def book_mesh(name, scale, mats_cover):
    """Paperback: Quader mit Cover vorne (-y), Rücken -x, Seiten sonst."""
    Wb, Hb, Db = 1.4 * scale, 2.1 * scale, 0.11 * scale
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = (Wb, Db, Hb)
    bpy.ops.object.transform_apply(scale=True)
    me = o.data
    for mname in ("cover", "back", "spine", "pages"):
        me.materials.append(mats_cover[mname])
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="uv")
    uv.active = True
    uv.active_render = True
    for p in me.polygons:
        n = p.normal
        if n.y < -0.5:
            p.material_index = 0
        elif n.y > 0.5:
            p.material_index = 1
        elif n.x < -0.5:
            p.material_index = 2
        else:
            p.material_index = 3
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if abs(n.y) > 0.5:
                u = v.x / Wb + 0.5
                if n.y > 0:
                    u = 1 - u
                uv.data[li].uv = (u, v.z / Hb + 0.5)
            elif abs(n.x) > 0.5:
                u = v.y / Db + 0.5
                if n.x < 0:
                    u = 1 - u
                uv.data[li].uv = (u, v.z / Hb + 0.5)
            else:
                uv.data[li].uv = (v.x / Wb + 0.5, v.y / Db + 0.5)
    return o


BM = {
    "cover": texmat("bk_cover", BOOKTEX / "cover.png", 0.45),
    "back": texmat("bk_back", BOOKTEX / "back.png", 0.5),
    "spine": texmat("bk_spine", BOOKTEX / "spine.png", 0.5),
    "pages": col("bk_pages", (0.85, 0.8, 0.7), 0.9),
}
hand_book = book_mesh("hand_book", 0.12, BM)
hand_book.parent = torso
hand_book.location = (0.0, 0.36, 0.40)
hand_book.rotation_euler = (R(-30), 0, R(180))  # Cover zeigt zur Kamera vorne
pen = boxo("pen", (0.012, 0.012, 0.13), (0, 0.03, -0.06), col("pen", (0.1, 0.2, 0.6), 0.4), ARM["R"][2], (R(30), 0, 0))

# ------------------------------------------------------------------ Item-Bühne (weit weg)
STAGE = mathutils.Vector((60, 0, 0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=12, location=STAGE)
dome = bpy.context.object
dome.data.materials.append(col("dome", (0.02, 0.03, 0.09), 1.0, 0.6))
for p in dome.data.polygons:
    p.flip()
item_book = book_mesh("item_book", 0.55, BM)
item_book.location = STAGE + mathutils.Vector((0, 0, 0.0))
RAYM = col("ray", (1.0, 0.82, 0.45), 0.5, 3.0)
rays = empty("rays", STAGE + mathutils.Vector((0, 1.6, 0)))
for i in range(12):
    r = empty(f"ray{i}", (0, 0, 0), rays)
    r.rotation_euler = (0, R(i * 30), 0)
    plane("rayp", (0.12 if i % 2 else 0.06, 5.0), (0, 0, 2.6), (R(90), 0, 0), RAYM, r)
SPK = col("spark", (1.0, 0.95, 0.8), 0.5, 8.0)
sparks = empty("sparks", STAGE)
for i in range(10):
    ang = i / 10 * math.tau
    boxo("spark", (0.05, 0.05, 0.05), (math.cos(ang) * 1.05, -0.2, math.sin(ang) * 1.3), SPK, sparks, (R(45), R(45), 0))
bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.9, depth=0.08, location=STAGE + mathutils.Vector((0, 0, -0.98)))
ped = bpy.context.object
ped.data.materials.append(col("ped", (0.85, 0.7, 0.4), 0.3, 1.5))

# ------------------------------------------------------------------ Licht
def area(name, loc, size, color, energy, target):
    d = bpy.data.lights.new(name, "AREA")
    d.size = size
    d.color = color
    d.energy = energy
    o = bpy.data.objects.new(name, d)
    o.location = loc
    sc.collection.objects.link(o)
    v = mathutils.Vector(target) - o.location
    o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    return d, o


L_mon, _ = area("L_mon", (0, 1.65, 1.15), 0.9, (1, .3, .3), 60, (0, 0.6, 1.1))
L_win, _ = area("L_win", (-2.0, 0.6, 1.8), 1.2, (.4, .55, 1), 40, (0.5, 0.8, 0.8))
L_fill, _ = area("L_fill", (1.5, -1.8, 2.6), 2.5, (.6, .65, .9), 25, (0, 0.8, 1.0))
L_lamp = bpy.data.lights.new("L_lamp", "POINT")
L_lamp.color = (1, .75, .45)
L_lamp.shadow_soft_size = 0.2
o = bpy.data.objects.new("L_lamp", L_lamp)
o.location = (0.85, 1.45, 1.1)
sc.collection.objects.link(o)
L_sun = bpy.data.lights.new("L_sun", "SUN")
L_sun.color = (1, .78, .5)
L_sun.angle = R(3)
o = bpy.data.objects.new("L_sun", L_sun)
o.rotation_euler = (R(60), 0, R(-70))
sc.collection.objects.link(o)
L_item, _ = area("L_item", STAGE + mathutils.Vector((1.5, -3.5, 2.5)), 2.0, (1, .95, .9), 300, STAGE)
L_item2, _ = area("L_item2", STAGE + mathutils.Vector((-2.5, -1.5, 0.5)), 1.5, (.5, .65, 1), 150, STAGE)

cam_d = bpy.data.cameras.new("cam")
cam_d.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam


def look(loc, target, fov):
    cam.location = loc
    v = mathutils.Vector(target) - mathutils.Vector(loc)
    cam.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    cam_d.angle_y = R(fov)


# ------------------------------------------------------------------ Hilfen
def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def sm(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(p, q, t):
    if isinstance(p, (tuple, list)):
        return tuple(lerp(a_, b_, t) for a_, b_ in zip(p, q))
    return p + (q - p) * t


def arm(side, sh, el, shz=0.0, shy=0.0):
    s, e, _ = ARM[side]
    s.rotation_euler = (R(sh), R(shy), R(shz))
    e.rotation_euler = (R(el), 0, 0)


def seated(lean=0.0, head_pitch=0.0, head_yaw=0.0):
    pelvis.location = (0, 0, 0.52)
    root.location = (0, 0.66, 0)
    root.rotation_euler = (0, 0, 0)
    for side in "LR":
        hp, kn = LEG[side]
        hp.rotation_euler = (R(90), 0, 0)
        kn.rotation_euler = (R(-90), 0, 0)
    torso.rotation_euler = (R(lean), 0, 0)
    headp.rotation_euler = (R(head_pitch), 0, R(head_yaw))


def set_face(name):
    set_tex(FACE, TEX / f"face_{name}.png")


def screens(c, l="scr_red_side", r="scr_red_side2", emit=1.6):
    for k, n in (("c", c), ("l", l), ("r", r)):
        set_tex(SCR[k], TEX / f"{n}.png")
        SCR[k].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = emit


def window(night=True):
    b = M["window_night"].node_tree.nodes["Principled BSDF"]
    if night:
        b.inputs["Base Color"].default_value = (0.10, 0.20, 0.55, 1)
        b.inputs["Emission Color"].default_value = (0.10, 0.20, 0.55, 1)
        b.inputs["Emission Strength"].default_value = 1.2
    else:
        b.inputs["Base Color"].default_value = (1.0, 0.75, 0.45, 1)
        b.inputs["Emission Color"].default_value = (1.0, 0.75, 0.45, 1)
        b.inputs["Emission Strength"].default_value = 4.0


def lights(mon=(1, .3, .3), mon_e=60, win_e=40, fill=25, lamp=0.0, sun=0.0, item=False):
    L_mon.color = mon
    L_mon.energy = mon_e
    L_win.energy = win_e
    L_fill.energy = fill
    L_lamp.energy = lamp
    lamp_head.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0 if lamp else 0.0
    L_sun.energy = sun
    L_item.energy = 300 if item else 0
    L_item2.energy = 150 if item else 0


RED = (1, .28, .3)
BLUE = (.45, .6, 1)
COOL = (.6, .75, 1)


# ------------------------------------------------------------------ Shots
def pose(t):
    name, s0, s1 = shot_at(t)
    u = (t - s0) / (s1 - s0)
    lt = t - s0
    hand_book.hide_render = True
    pen.hide_render = True
    paper.hide_render = False
    chair.location = (0, 0.62, 0)
    window(True)
    WBG.inputs[0].default_value = (0.01, 0.012, 0.025, 1)

    if name == "title":
        seated(lean=6, head_pitch=8)
        arm("L", 55, 40, -8)
        arm("R", 55, 40, 8)
        set_face("stress")
        screens("scr_red_big")
        lights(RED, 70, 30, 12)
        look(lerp((-1.6, -1.6, 2.1), (-0.9, -0.55, 1.7), ease(u)), (0, 1.3, 1.05), 50)
    elif name == "loss_screen":
        seated()
        screens("scr_red_big")
        lights(RED, 70, 30, 12)
        sh = 0.006 * math.sin(lt * 70) if lt > 0.25 else 0
        look(lerp((0.42, 0.45, 1.55), (0.32, 0.7, 1.45), ease(u)), (sh, 1.86, 1.08 + sh), 40)
    elif name == "face_stress":
        seated(lean=4, head_pitch=-4)
        k = ease(lt / 0.35)
        arm("L", lerp(50, 155, k), lerp(40, 105, k), lerp(0, -38, k))
        arm("R", lerp(50, 155, k), lerp(40, 105, k), lerp(0, 38, k))
        set_face("stress")
        screens("scr_red_big")
        lights(RED, 90, 25, 10)
        look(lerp((0.3, 1.75, 1.42), (0.2, 1.6, 1.38), ease(u)), (0, 0.8, 1.32), 46)
    elif name == "revenge":
        seated(lean=14, head_pitch=6)
        tap = math.sin(lt * 38)
        arm("L", 58 + 6 * tap, 38, -6)
        arm("R", 58 - 6 * tap, 38, 6)
        set_face("stress")
        screens("scr_red_big")
        flash = 1.0 + 0.8 * max(0, math.sin(lt * 9))
        lights(RED, 80 * flash, 20, 10)
        look(lerp((1.9, 1.75, 1.75), (1.65, 1.6, 1.65), ease(u)), (0, 0.9, 1.0), 50)
    elif name == "slump":
        seated(lean=-14, head_pitch=22)
        arm("L", 8, 10, -6)
        arm("R", 8, 10, 6)
        set_face("sad")
        pop = t >= 9.4
        screens("scr_notif" if pop else "scr_red_side", "scr_off", "scr_off", 1.2 if pop else 0.6)
        lights(BLUE if pop else RED, 50 if pop else 20, 15, 5)
        look(lerp((-1.9, -2.0, 2.4), (-1.75, -1.8, 2.3), u), (0, 0.9, 0.9), 46)
    elif name == "dm":
        seated(lean=10, head_pitch=4)
        arm("L", 50, 40, -6)
        arm("R", 62, 30, 4)
        set_face("focus")
        screens("scr_dm", "scr_off", "scr_off", 1.6)
        lights(BLUE, 70, 15, 6)
        look(lerp((0.55, 0.05, 1.62), (0.3, 0.75, 1.42), ease(u)), (0, 1.86, 1.06), 40)
    elif name in ("item", "cta"):
        lights(item=True, mon_e=0, win_e=0, fill=0)
        rise = ease(lt / 0.6) if name == "item" else 1.0
        item_book.location = STAGE + mathutils.Vector((0, 0, lerp(-0.8, 0.15, rise) + 0.05 * math.sin(t * 3)))
        # Item: zwei schnelle Umdrehungen, die vorne (Cover zur Kamera) auslaufen; CTA: sanftes Pendeln
        ang = 4 * math.pi * (1 - ease(lt / 2.2)) if name == "item" else 0.32 * math.sin(lt * 1.3)
        item_book.rotation_euler = (0, 0, ang)
        rays.rotation_euler = (0, t * 0.6, 0)
        sparks.rotation_euler = (0, t * 1.4, 0)
        if name == "item":
            look(STAGE + mathutils.Vector((0, lerp(-6.5, -5.2, ease(u)), 0.4)), STAGE + mathutils.Vector((0, 0, 0.15)), 40)
        else:
            look(STAGE + mathutils.Vector((0, -5.6, -0.75)), STAGE + mathutils.Vector((0, 0, -0.85)), 40)
    elif name == "read":
        seated(lean=-6, head_pitch=24)
        arm("L", 40, 95, -32)
        arm("R", 40, 95, 32)
        hand_book.hide_render = False
        set_face("focus")
        screens("scr_off", "scr_off", "scr_off", 0.3)
        lights(COOL, 8, 20, 10, lamp=60)
        look(lerp((0.35, 1.8, 1.4), (0.25, 1.65, 1.36), ease(u)), (0, 0.85, 1.02), 52)
    elif name == "write":
        seated(lean=18, head_pitch=30)
        wob = math.sin(lt * 14) * 4
        arm("R", 48 + wob * 0.6, 30, 18)
        arm("L", 45, 55, -30)
        pen.hide_render = False
        set_face("focus")
        screens("scr_calm", "scr_off", "scr_off", 0.8)
        lights(COOL, 20, 20, 10, lamp=70)
        look(lerp((-0.55, 1.85, 1.8), (-0.48, 1.8, 1.7), ease(u)), (0.0, 1.05, 1.0), 58)
    elif name == "skip":
        seated(lean=-12, head_pitch=-2)
        arm("L", 25, 100, -40)
        arm("R", 30, 95, 40)
        set_face("focus")
        screens("scr_skip", "scr_calm", "scr_calm", 1.4)
        lights(COOL, 55, 25, 15)
        look(lerp((1.75, 0.95, 1.4), (1.55, 1.05, 1.35), ease(u)), (0, 1.15, 1.1), 50)
    elif name == "streak":
        seated(lean=4)
        arm("L", 50, 40, -6)
        arm("R", 50, 40, 6)
        set_face("smile")
        screens("scr_streak", "scr_calm", "scr_calm", 1.6)
        lights((.4, 1, .6), 55, 25, 15)
        look(lerp((0.25, 0.45, 1.5), (0.12, 0.85, 1.35), ease(u)), (0, 1.86, 1.06), 40)
    elif name == "victory":
        # Stehen am Fenster, Morgensonne, Siegerpose mit Kamerafahrt um ihn herum
        pelvis.location = (0, 0, 0.9)
        root.location = (-1.0, 0.4, 0)
        root.rotation_euler = (0, 0, R(-60))
        for side in "LR":
            hp, kn = LEG[side]
            hp.rotation_euler = (0, 0, 0)
            kn.rotation_euler = (0, 0, 0)
        torso.rotation_euler = (0, 0, 0)
        headp.rotation_euler = (R(-8), 0, 0)
        k = ease((lt - 0.4) / 0.5)
        arm("L", lerp(5, 165, k), lerp(5, 10, k), lerp(-8, -20, k))
        arm("R", lerp(5, 165, k), lerp(5, 10, k), lerp(8, 20, k))
        chair.location = (0.0, 30.0, 0)  # Stuhl aus dem Bild, sonst schiebt er sich bei der Kreisfahrt davor
        set_face("smile")
        window(False)
        screens("scr_off", "scr_off", "scr_off", 0.2)
        WBG.inputs[0].default_value = (0.25, 0.18, 0.12, 1)
        lights(COOL, 0, 120, 30, sun=4.0)
        ang = lerp(R(-95), R(30), sm(u))
        c = mathutils.Vector((-1.0, 0.4, 1.15))
        look(c + mathutils.Vector((math.cos(ang) * 2.9, math.sin(ang) * 2.9, 0.1)), c + mathutils.Vector((0, 0, 0.1)), 48)


f0, f1 = (int(x) for x in a.frames.split("-"))
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
for fr in range(f0, f1 + 1):
    t = (fr - 1) / FPS
    if a.only and shot_at(t)[0] != a.only:
        continue
    sc.frame_set(fr)
    pose(t)
    sc.render.filepath = str(out / f"{fr:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", fr, flush=True)

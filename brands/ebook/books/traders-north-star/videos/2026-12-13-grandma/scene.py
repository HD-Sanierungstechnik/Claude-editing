"""„Grandma took my mouse“ – Wohnzimmer-Set, Animation und Kameras aller Blender-Szenen (0–22,6 s).

Aufruf:
  python3 scene.py --at 3.0 --out test.png [--samples 16 --res 540]        # Einzelbild
  python3 scene.py --range 0 22.6 --out build/frames [--step 1]          # Sequenz (frame = round(t*30))
"""
import argparse
import math
import sys
from pathlib import Path

import bpy
import mathutils

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars  # noqa: E402
from chars import R, V, mat, rbox, cyl, sphere, torus, empty, curve_tube  # noqa: E402

FPS = 30
SCR = HERE / "build" / "screens"
COVER = HERE.parents[5] / "remotion" / "public" / "book" / "cover.png"

ap = argparse.ArgumentParser()
ap.add_argument("--at", type=float, nargs="*")
ap.add_argument("--range", type=float, nargs=2)
ap.add_argument("--step", type=int, default=1)
ap.add_argument("--out", required=True)
ap.add_argument("--samples", type=int, default=20)
ap.add_argument("--res", type=int, default=720)
ap.add_argument("--skip-existing", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.light_sampling_threshold = 0.02
sc.render.resolution_x = a.res
sc.render.resolution_y = int(a.res * 16 / 9)
sc.render.film_transparent = False
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -1.2
sc.render.image_settings.file_format = "PNG"
sc.render.use_persistent_data = True

world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.016, 0.03, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0


def obj_from(o):
    return o


def img_node_mat(name, path, emit=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        nt.links.remove(b.inputs["Base Color"].links[0])
        b.inputs["Roughness"].default_value = 0.08
        b.inputs["Coat Weight"].default_value = 0.12
    return m, tex


def plane(name, w, h, loc, m, rot=(0, 0, 0), parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="uv")
    for li, c in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = c
    o = bpy.data.objects.new(name, me)
    chars.link(o, parent)
    o.location = loc
    o.rotation_euler = rot
    me.materials.append(m)
    return o


def aim(o, target):
    v = V(target) - o.location
    o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()


def area(name, loc, target, size, col, energy, shape="RECTANGLE", sy=None):
    d = bpy.data.lights.new(name, "AREA")
    d.size = size
    d.shape = shape
    if sy:
        d.size_y = sy
    d.color = col
    d.energy = energy
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    aim(o, target)
    return o


def point(name, loc, col, energy, r=0.1):
    d = bpy.data.lights.new(name, "POINT")
    d.color = col
    d.energy = energy
    d.shadow_soft_size = r
    o = bpy.data.objects.new(name, d)
    sc.collection.objects.link(o)
    o.location = loc
    return o


SCULTA = HERE / "sculta"
_glb_cache = {}


def sculta_part(name, glb, loc=(0, 0, 0), rotz=0.0, parent=None):
    """Mit Sculta gebautes Requisit (sculta/*.sculta → *.glb) laden, unter ein Empty hängen."""
    if glb not in _glb_cache:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(SCULTA / glb))
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            for c in list(o.users_collection):
                c.objects.unlink(o)
        _glb_cache[glb] = new
    root = empty(name, loc, parent)
    root.rotation_euler = (0, 0, rotz)
    src = _glb_cache[glb]
    tops = [o for o in src if o.parent is None or o.parent not in src]
    mapping = {}
    for o in src:
        cp = o.copy()
        if o.data is not None:
            cp.data = o.data
        sc.collection.objects.link(cp)
        mapping[o] = cp
    for o in src:
        cp = mapping[o]
        if o in tops:
            cp.parent = root
            cp.matrix_parent_inverse.identity()
        else:
            cp.parent = mapping[o.parent]
        for p in cp.data.polygons if cp.type == "MESH" else []:
            p.use_smooth = False
    return root


# ------------------------------------------------------------------ Set
WOOD = mat("wood", (0.33, 0.17, 0.08), 0.45, coat=0.3)
WOOD_D = mat("wood_d", (0.16, 0.08, 0.04), 0.4, coat=0.4)
FLOOR = mat("floor", (0.30, 0.17, 0.09), 0.35)
WALL = mat("wall", (0.55, 0.45, 0.33), 0.9)
WALL2 = mat("wall2", (0.20, 0.27, 0.22), 0.9)
RUG = mat("rug", (0.42, 0.07, 0.06), 0.95, sheen=0.6)
VELVET = mat("velvet", (0.05, 0.22, 0.14), 0.8, sheen=1.0)
BLACK = mat("plastic", (0.02, 0.02, 0.025), 0.35)
DESK = mat("desk", (0.85, 0.82, 0.76), 0.5)
CHAIR = mat("chair", (0.08, 0.08, 0.1), 0.5)
CERAMIC = mat("ceramic", (0.92, 0.9, 0.86), 0.15, coat=1.0)
BRASS = mat("brass", (0.8, 0.6, 0.3), 0.25, metal=1.0)
YARN = mat("yarn", (0.85, 0.25, 0.35), 0.9, sheen=1.0)
YARN2 = mat("yarn2", (0.2, 0.55, 0.75), 0.9, sheen=1.0)
WICKER = mat("wicker", (0.45, 0.3, 0.15), 0.8)
SHADE = mat("shade", (1.0, 0.75, 0.45), 0.8, emit=0.0)
sb = SHADE.node_tree.nodes["Principled BSDF"]
sb.inputs["Emission Color"].default_value = (1.0, 0.62, 0.3, 1)
sb.inputs["Emission Strength"].default_value = 3.0
NIGHT = mat("night", (0.05, 0.1, 0.25), 1.0)
nb = NIGHT.node_tree.nodes["Principled BSDF"]
nb.inputs["Emission Color"].default_value = (0.08, 0.16, 0.45, 1)
nb.inputs["Emission Strength"].default_value = 1.2
CURTAIN = mat("curtain", (0.55, 0.35, 0.12), 0.9, sheen=0.8)

# Boden, Wände
rbox("floor", (6, 7, 0.1), (0, 0.6, -0.05), FLOOR, sub=0, bevel=0)
for i in range(13):  # Dielenfugen
    rbox(f"plank{i}", (0.006, 7, 0.002), (-3 + i * 0.5, 0.6, 0.0005), WOOD_D, sub=0, bevel=0)
rbox("wall_front", (6, 0.1, 3.2), (0, -1.65, 1.6), WALL, sub=0, bevel=0)
rbox("wall_back", (6, 0.1, 3.2), (0, 2.95, 1.6), WALL2, sub=0, bevel=0)
rbox("wall_left", (0.1, 7, 3.2), (-2.3, 0.6, 1.6), WALL, sub=0, bevel=0)
rbox("wall_right", (0.1, 7, 3.2), (2.3, 0.6, 1.6), WALL2, sub=0, bevel=0)
rbox("skirting", (6, 0.03, 0.1), (0, 2.89, 0.05), WOOD_D, sub=0, bevel=0)
# Fenster hinter den Monitoren
plane("window", 1.1, 1.2, (-1.2, -1.59, 1.65), NIGHT)
rbox("wframe", (1.18, 0.06, 0.06), (-1.2, -1.58, 2.25), WOOD, sub=0, bevel=0.01)
rbox("wframe2", (1.18, 0.06, 0.06), (-1.2, -1.58, 1.05), WOOD, sub=0, bevel=0.01)
rbox("wframe3", (0.04, 0.06, 1.2), (-1.2, -1.58, 1.65), WOOD, sub=0, bevel=0.01)
for sx in (-1, 1):
    rbox(f"curtain{sx}", (0.35, 0.08, 1.9), (-1.2 + sx * 0.72, -1.52, 1.55), CURTAIN, sub=1, bevel=0.03)
rbox("rug", (2.6, 2.2, 0.012), (0.3, 1.0, 0.006), RUG, sub=0, bevel=0.004)
for i, c in enumerate([(0.75, 0.6, 0.3), (0.1, 0.2, 0.3)]):
    rbox(f"rugband{i}", (2.4 - i * 0.2, 0.05, 0.002), (0.3, 1.0 - 0.95 + i * 0.1, 0.013), mat(f"rb{i}", c, 0.9), sub=0, bevel=0)
    rbox(f"rugbandb{i}", (2.4 - i * 0.2, 0.05, 0.002), (0.3, 1.0 + 0.95 - i * 0.1, 0.013), mat(f"rbb{i}", c, 0.9), sub=0,
         bevel=0)

# Schreibtisch
DY = -0.78
sculta_part("desk", "desk.glb", (0, DY, 0))

screens = {}


def monitor(name, x, y, rotz):
    root = empty(name, (x, y, 0.76))
    root.rotation_euler = (0, 0, rotz)
    sculta_part(f"{name}_body", "monitor.glb", (0, 0, 0), 0.0, root)
    m, tex = img_node_mat(f"{name}_scr", SCR / "spag_10.png", emit=2.2)
    plane(f"{name}_screen", 0.63, 0.355, (0, 0.0095, 0.33), m, rot=(0, 0, R(180)), parent=root)
    screens[name] = tex
    return root


mon_c = monitor("monC", 0, -0.98, 0)
mon_l = monitor("monL", -0.68, -0.86, R(-28))
mon_r = monitor("monR", 0.68, -0.86, R(28))
# Tastatur, Maus, Tasse, Energy-Dosen (Chaos)
sculta_part("keyboard", "keyboard.glb", (-0.08, -0.6, 0.7625))
mouse = sculta_part("mouse", "mouse.glb", (0.28, -0.6, 0.767))
pad = rbox("mousepad", (0.26, 0.22, 0.004), (0.28, -0.62, 0.765), mat("pad", (0.1, 0.12, 0.2), 0.8), sub=0, bevel=0)
CAN = mat("can", (0.1, 0.85, 0.3), 0.3, metal=0.8)
for i, (x, y) in enumerate([(-0.6, -0.55), (-0.52, -0.62), (0.62, -0.58)]):
    cyl(f"can{i}", 0.033, 0.12, (x, y, 0.82), CAN, sub=0)
for i in range(5):  # Notizzettel am Monitor
    plane(f"note{i}", 0.07, 0.07, (-0.3 + i * 0.13, -0.962, 1.12 + (i % 2) * 0.17), mat(f"notec{i}", (1.0, 0.85, 0.2), 0.8),
          rot=(R(90), R((i * 37) % 20 - 10), 0))
# Milos Bürostuhl
rbox("chair_seat", (0.5, 0.48, 0.08), (0, 0.04, 0.4), CHAIR, sub=1, bevel=0.03)
rbox("chair_back", (0.46, 0.07, 0.48), (0, 0.33, 0.78), CHAIR, rot=(R(-8), 0, 0), sub=1, bevel=0.03)
cyl("chair_post", 0.03, 0.34, (0, 0.04, 0.2), BRASS)
for k in range(5):
    ang = k * math.tau / 5
    rbox(f"chair_leg{k}", (0.04, 0.32, 0.03), (math.sin(ang) * 0.15, 0.04 + math.cos(ang) * 0.15, 0.04), BLACK,
         rot=(0, 0, -ang), sub=0, bevel=0.01)

# Omas Ohrensessel, Lampe, Strickkorb, Uhr
OMA_SEAT = V((0.45, 1.75, 0))
OMA_ROT = R(-18)
wing = empty("wing", OMA_SEAT)
wing.rotation_euler = (0, 0, OMA_ROT)
rbox("wing_seat", (0.72, 0.66, 0.2), (0, 0.04, 0.32), VELVET, wing, sub=2, bevel=0.06)
rbox("wing_base", (0.7, 0.62, 0.22), (0, 0.06, 0.12), VELVET, wing, sub=1, bevel=0.03)
rbox("wing_back", (0.74, 0.16, 0.95), (0, 0.36, 0.82), VELVET, wing, rot=(R(-6), 0, 0), sub=2, bevel=0.07)
for sx in (-1, 1):
    rbox(f"wing_arm{sx}", (0.14, 0.6, 0.26), (sx * 0.38, 0.05, 0.52), VELVET, wing, sub=2, bevel=0.06)
    rbox(f"wing_ear{sx}", (0.1, 0.26, 0.5), (sx * 0.36, 0.26, 1.02), VELVET, wing, rot=(0, 0, R(sx * -20)), sub=2,
         bevel=0.05)
    for sy in (-1, 1):
        cyl(f"wing_foot{sx}{sy}", 0.025, 0.06, (sx * 0.3, 0.06 + sy * 0.25, 0.0), WOOD_D, wing)
lamp = empty("lamp", (1.12, 2.25, 0))
cyl("lamp_base", 0.15, 0.03, (0, 0, 0.015), BRASS, lamp)
cyl("lamp_pole", 0.012, 1.5, (0, 0, 0.77), BRASS, lamp)
shade_me = bpy.data.meshes.new("shade")
import bmesh  # noqa: E402

bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.24, radius2=0.15, depth=0.3)
bm.to_mesh(shade_me)
bm.free()
shade = bpy.data.objects.new("shade", shade_me)
chars.link(shade, lamp)
shade.location = (0, 0, 1.55)
shade_me.materials.append(SHADE)
shade.modifiers.new("sol", "SOLIDIFY").thickness = 0.01
lamp_light = point("lamp_light", (1.12, 2.25, 1.5), (1.0, 0.6, 0.3), 120, 0.12)
basket = empty("basket", (0.98, 1.55, 0))
cyl("basket_body", 0.18, 0.22, (0, 0, 0.11), WICKER, basket, verts=32)
torus("basket_rim", 0.18, 0.018, (0, 0, 0.22), WICKER, basket)
sphere("yarn_a", 0.07, (0.05, 0.03, 0.24), YARN, basket, sub=1)
sphere("yarn_b", 0.06, (-0.07, -0.02, 0.23), YARN2, basket, sub=1)
side_t = empty("sidetable", (-0.25, 2.0, 0))
cyl("st_top", 0.22, 0.03, (0, 0, 0.6), WOOD, side_t, verts=32)
cyl("st_leg", 0.025, 0.6, (0, 0, 0.3), WOOD_D, side_t)
# Bilder an der Rückwand
for i, (x, z, w, h, c) in enumerate([(-0.9, 1.75, 0.5, 0.38, (0.25, 0.4, 0.5)), (0.2, 2.0, 0.34, 0.45, (0.6, 0.45, 0.25)),
                                      (1.5, 1.7, 0.42, 0.32, (0.35, 0.5, 0.3))]):
    rbox(f"frame{i}", (w, 0.03, h), (x, 2.89, z), BRASS, sub=0, bevel=0.01)
    rbox(f"pic{i}", (w - 0.06, 0.01, h - 0.06), (x, 2.87, z), mat(f"picm{i}", c, 0.8), sub=0, bevel=0)
# Wanduhr (Rückwand) mit Sekundenzeiger
clock = empty("clock", (-0.35, 2.86, 2.15))
clock.rotation_euler = (R(90), 0, 0)
cm, _ = img_node_mat("clockface", SCR / "clockface.png", rough=0.4)
cyl("clock_body", 0.2, 0.05, (0, 0, 0), WOOD_D, clock, verts=48)
face_disc = cyl("clock_face", 0.175, 0.052, (0, 0, -0.001), cm, clock, verts=48)
# UV für Zifferblatt: planar
me = face_disc.data
uvl = me.uv_layers.new(name="uv")
for poly in me.polygons:
    poly.use_smooth = False
for poly in me.polygons:
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        uvl.data[li].uv = (0.5 + co.x / 0.35, 0.5 - co.y / 0.35)
plane("clock_plane", 0.35, 0.35, (-0.35, 2.833, 2.15), cm)
hand_h = empty("hand_h", (0, 0, 0.03), clock)
rbox("hh", (0.012, 0.09, 0.004), (0, -0.04, 0), BLACK, hand_h, sub=0, bevel=0)
hand_m = empty("hand_m", (0, 0, 0.033), clock)
rbox("hm", (0.008, 0.13, 0.004), (0, -0.06, 0), BLACK, hand_m, sub=0, bevel=0)
hand_s = empty("hand_s", (0, 0, 0.036), clock)
rbox("hs", (0.004, 0.15, 0.003), (0, -0.065, 0), mat("red", (0.8, 0.05, 0.05), 0.4), hand_s, sub=0, bevel=0)
hand_h.rotation_euler = (0, 0, R(-70))
hand_m.rotation_euler = (0, 0, R(160))

# ------------------------------------------------------------------ Figuren
milo = chars.build("milo", (0, 0.0, 0))
oma = chars.build("oma", (0, 0, 0))
GL = mat("lens", (1, 1, 1), 0.0)
gl = GL.node_tree.nodes["Principled BSDF"]
gl.inputs["Transmission Weight"].default_value = 1.0
gl.inputs["IOR"].default_value = 1.05
for sx in (-1, 1):
    cyl(f"milo_lens{sx}", 0.048, 0.002, (sx * 0.064, -0.17, 0.03), GL, milo.hc, rot=(R(90), 0, 0), verts=32)
    cyl(f"oma_lens{sx}", 0.034, 0.002, (sx * 0.05, -0.17 * 1.06, -0.02), GL, oma.hc, rot=(R(80), 0, 0), verts=32)

# Requisiten an Omas Händen
needles = []
for side in "LR":
    wr = oma.arm[side][2]
    n = cyl(f"needle{side}", 0.0028, 0.22, (0, -0.04, -0.08), BRASS, wr, rot=(R(70), 0, R(-60 if side == "L" else 60)))
    needles.append(n)
knit = rbox("knit", (0.11, 0.015, 0.08), (0.03, -0.05, -0.13), YARN, oma.arm["L"][2], rot=(0, 0, R(30)), sub=1, bevel=0.008)
cup = empty("cup", (0, -0.04, -0.09), oma.arm["R"][2])
sculta_part("cup_model", "teacup.glb", (0, 0, 0), 0.0, cup)
cyl("cup_tea", 0.037, 0.002, (0, 0, 0.026), mat("tea", (0.35, 0.15, 0.04), 0.05), cup, verts=32)
cup_rest = V((0.75, -0.62, 0.8))  # Abstellposition (Weltkoordinaten)
book = empty("bookp", (0, 0, 0))
BW, BH, BD = 0.15, 0.225, 0.022
rbox("book_block", (BW, BD, BH), (0, 0, 0), mat("bookblk", (0.02, 0.02, 0.025), 0.5), book, sub=0, bevel=0.002)
cov_m, _ = img_node_mat("cover", COVER, rough=0.45)
plane("book_cover", BW, BH, (0, -BD / 2 - 0.0008, 0), cov_m, parent=book)
rbox("book_pages", (BW - 0.008, BD - 0.006, BH - 0.008), (0.004, 0, 0), mat("paper", (0.85, 0.8, 0.7), 0.9), book, sub=0,
     bevel=0)

# ------------------------------------------------------------------ Licht
mon_light = area("mon_light", (0, -0.9, 1.1), (0, 0, 1.2), 0.65, (1, 0.3, 0.35), 40, sy=0.38)
side_light = area("side_light", (0.5, -0.8, 1.1), (0, 0, 1.2), 0.5, (1, 0.25, 0.3), 15)
key = area("key", (1.6, -1.2, 2.4), (0.2, 0.4, 1.0), 1.4, (1.0, 0.85, 0.7), 140)
rim = area("rim", (-1.6, 2.4, 2.4), (0, 0, 1.1), 1.2, (0.55, 0.65, 1.0), 160)
fill = area("fill", (0, -0.5, 2.8), (0, 0.5, 0), 2.0, (1.0, 0.8, 0.6), 30)
face_light = area("face_light", (0, -1, 1.3), (0, 0, 1.3), 0.4, (1, 0.9, 0.8), 0)

cam_d = bpy.data.cameras.new("cam")
cam_d.sensor_fit = "VERTICAL"
cam_d.sensor_height = 24
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 2.8


# ------------------------------------------------------------------ Hilfen
def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def sm(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def lerp(p, q, t):
    if isinstance(p, (tuple, list)):
        return tuple(lerp(a_, b_, t) for a_, b_ in zip(p, q))
    return p + (q - p) * t


def set_cam(loc, tgt, lens, fstop=2.8, focus=None, roll=0.0):
    cam.location = loc
    v = V(tgt) - V(loc)
    q = v.to_track_quat("-Z", "Y")
    if roll:
        q = q @ mathutils.Quaternion((0, 0, 1), R(roll))
    cam.rotation_euler = q.to_euler()
    cam_d.lens = lens
    cam_d.dof.aperture_fstop = fstop
    cam_d.dof.focus_distance = (V(focus) - V(loc)).length if focus else v.length


def place(c, loc, rotz=0.0):
    c.root.location = loc
    c.root.rotation_euler = (0, 0, rotz)


def hide(c, h):
    for o in bpy.data.objects:
        if o.name.startswith(c.kind + "_") or (c.kind == "oma" and o.parent and _under(o, c.root)):
            o.hide_render = h


def _under(o, root):
    p = o.parent
    while p:
        if p == root:
            return True
        p = p.parent
    return False


def hide_tree(root, h):
    for o in bpy.data.objects:
        if o == root or _under(o, root):
            o.hide_render = h


def ik(c, side, target, pole, wr=(0, 0, 0), lens=(0.27, 0.30)):
    """Zweigelenk-IK: Hand (Handmitte) auf target (Welt), Ellbogen Richtung pole (Welt-Richtung)."""
    bpy.context.view_layer.update()
    sh, el, w = c.arm[side]
    pm = sh.parent.matrix_world.copy()
    inv = pm.inverted()
    S = sh.location.copy()
    T = inv @ V(target)
    P = (inv.to_3x3() @ V(pole)).normalized()
    a_, b_ = lens
    d = T - S
    L = max(abs(a_ - b_) + 1e-3, min(a_ + b_ - 1e-3, d.length))
    dn = d.normalized()
    alpha = math.acos(clamp((a_ * a_ + L * L - b_ * b_) / (2 * a_ * L), -1, 1))
    beta = math.acos(clamp((a_ * a_ + b_ * b_ - L * L) / (2 * a_ * b_), -1, 1))
    n = (P - P.dot(dn) * dn)
    if n.length < 1e-6:
        n = V((0, 0, -1)) - V((0, 0, -1)).dot(dn) * dn
    n.normalize()
    u = dn * math.cos(alpha) + n * math.sin(alpha)
    E = S + u * a_
    f = (S + dn * L - E).normalized()
    wv = (f - f.dot(u) * u)
    wv.normalize()
    xa = wv.cross(u)
    m3 = mathutils.Matrix((xa, -wv, -u)).transposed()
    sh.rotation_euler = m3.to_euler("XYZ")
    el.rotation_euler = (-(math.pi - beta), 0, 0)
    w.rotation_euler = (R(wr[0]), R(wr[1]), R(wr[2]))


def W(c, local):
    """Punkt im Figuren-Wurzelraum → Welt."""
    bpy.context.view_layer.update()
    return c.root.matrix_world @ V(local)


def Wd(c, local):
    bpy.context.view_layer.update()
    return c.root.matrix_world.to_3x3() @ V(local)


def mix(e1, e2, t):
    return chars.lerpd(chars.EXPR[e1] if isinstance(e1, str) else e1, chars.EXPR[e2] if isinstance(e2, str) else e2, t)


def blink_at(t, times, dur=0.16):
    for b in times:
        if b <= t <= b + dur:
            return math.sin((t - b) / dur * math.pi)
    return 0.0


def set_screen(name, img):
    tex = screens[name]
    p = str(SCR / img)
    im = bpy.data.images.get(img)
    if im is None:
        im = bpy.data.images.load(p)
        im.name = img
    tex.image = im


def screens_state(t):
    """Bildschirm-Inhalt über die ganze Geschichte."""
    blink = int(t * 4) % 2
    if t < 3.35:
        n = 10 + min(3, int(t / 0.9))
        set_screen("monC", f"{'spagb' if blink else 'spag'}_{n:02d}.png")
    elif t < 10.0:
        set_screen("monC", f"{'spagb' if blink and t < 5.6 else 'spag'}_14.png")
    elif t < 11.2:
        n = max(0, 14 - int((t - 10.0) / 1.1 * 15))
        set_screen("monC", f"spag_{n:02d}.png")
    elif t < 12.1:
        set_screen("monC", "spag_00.png")
    elif t < 13.4:
        k = int(clamp((t - 12.1) / 0.8) * 40)
        set_screen("monC", f"clean_{k:02d}.png")
    elif t < 16.75:
        u = 60 + int(clamp((t - 13.4) / 3.3) * 19)
        set_screen("monC", f"wait_{u:02d}.png")
    elif t < 17.75:
        set_screen("monC", "entry.png")
    else:
        set_screen("monC", "off.png")
    if t < 12.1:
        s = int(t * 6) % 4
        set_screen("monL", f"side_{s}.png")
        set_screen("monR", f"side_{(s + 2) % 4}.png")
    else:
        set_screen("monL", "off.png")
        set_screen("monR", "off.png")
    # Monitorlicht passend
    if t < 10.0:
        col, e = (1.0, 0.22 + 0.08 * blink, 0.32), 26 + 8 * blink
    elif t < 12.1:
        col, e = (0.8, 0.8, 1.0), 18
    elif t < 17.75:
        col, e = (1.0, 0.92, 0.8), 18
    else:
        col, e = (0.5, 0.6, 1.0), 3
    mon_light.data.color = col
    mon_light.data.energy = e
    side_light.data.color = col
    side_light.data.energy = 18 if t < 12.1 else 0
    for nm in ("monL", "monR"):
        pass
    # Sekundenzeiger tickt
    hand_s.rotation_euler = (0, 0, R(-6 * int(t + 20)))


# ------------------------------------------------------------------ Posen
def milo_at_desk(t, mood="stress", look=(0, 0), lean=14, head=(0, 0, 0), mouse_hand=True, click=0.0, blink=0.0):
    place(milo, (0, 0.06, 0))
    chars.seated(milo, lean=lean, head=head)
    chars.face(milo, chars.EXPR[mood] if isinstance(mood, str) else mood, look=look, blink=blink)
    if mouse_hand:
        ik(milo, "R", (0.28, -0.6, 0.812 - 0.005 * click), Wd(milo, (1, 0.3, -1)), wr=(-15 - 10 * click, 0, 0))
    else:
        ik(milo, "R", W(milo, (0.12, -0.3, 0.68)), Wd(milo, (1, 0.2, -1)), wr=(-10, 0, 0))
    ik(milo, "L", (-0.12 + 0.02 * math.sin(t * 25), -0.6, 0.83), Wd(milo, (-1, 0.3, -1)), wr=(-15, 0, 0))


def oma_in_chair(t, mood="calm", look=(0, 0), head=(0, 0, 0), knit=1.0, knit_speed=7.0):
    place(oma, OMA_SEAT + V((0, -0.06, 0.02)), OMA_ROT)
    chars.seated(oma, lean=-6, head=head)
    chars.face(oma, chars.EXPR[mood] if isinstance(mood, str) else mood, look=look)
    k = math.sin(t * knit_speed) * 0.025 * knit
    ik(oma, "L", W(oma, (-0.08, -0.42, 0.86 + k)), Wd(oma, (-1, 0.2, -0.6)), wr=(-30, 0, R(20) * 0))
    ik(oma, "R", W(oma, (0.08, -0.42, 0.86 - k)), Wd(oma, (1, 0.2, -0.6)), wr=(-30, 0, 0))


def oma_standing(pos=(0.62, -0.18, 0), rotz=R(25), mood="calm", look=(0, 0), head=(0, 0, 0), lean=4):
    place(oma, pos, rotz)
    chars.standing(oma, lean=lean, head=head)
    chars.face(oma, chars.EXPR[mood] if isinstance(mood, str) else mood, look=look)


def props(knitting=False, cup_in_hand=False, book_in_hand=False):
    for n in needles:
        n.hide_render = not knitting
    bpy.data.objects["knit"].hide_render = not knitting
    hide_tree(cup, not cup_in_hand)
    hide_tree(book, not book_in_hand)


# ------------------------------------------------------------------ Szenen
SHOTS = []


def shot(t0, t1):
    def deco(fn):
        SHOTS.append((t0, t1, fn))
        return fn
    return deco


@shot(0.0, 2.4)
def s1_eye(t, u):
    """Extreme Nahaufnahme: Milos Auge, rotes Monitorlicht, Kerzen spiegeln sich."""
    hide_tree(oma.root, True)
    props()
    look = (14 * math.sin(t * 5.3) + 6 * math.sin(t * 13), 3 * math.sin(t * 7))
    tw = 0.5 + 0.5 * math.sin(t * 31) if 1.2 < t < 1.7 else 0.0
    e = mix("stress", "twitch", tw)
    milo_at_desk(t, e, look=look, lean=14, click=abs(math.sin(t * 12)), blink=blink_at(t, [0.9]))
    bpy.context.view_layer.update()
    eye = milo.eyes[0].matrix_world.translation
    d = Wd(milo, (0, -1, 0)).normalized()
    p = eye + d * lerp(0.62, 0.5, sm(u)) + V((0.07, 0, 0.02))
    set_cam(p, eye + V((0.06, 0, 0.0)), 50, fstop=4.0, focus=eye)


@shot(2.4, 4.8)
def s2_ots(t, u):
    """Über die Schulter: Indikator-Spaghetti, er klickt noch einen dazu."""
    hide_tree(oma.root, True)
    props()
    milo_at_desk(t, "stress", look=(0, -5), lean=16, head=(-5, 0, 0), click=1.0 if 3.25 < t < 3.4 else 0.0)
    set_cam(lerp((0.5, 0.38, 1.5), (0.44, 0.26, 1.46), sm(u)), (-0.04, -0.98, 1.06), 34, fstop=4.0,
            focus=(0, -0.98, 1.09))


@shot(4.8, 7.4)
def s3_oma(t, u):
    """Oma im Ohrensessel strickt, Nadeln stoppen, Augenbraue geht hoch, Push-in."""
    hide_tree(oma.root, False)
    props(knitting=True)
    stop = sm((t - 5.5) / 0.25)
    e = mix("calm", "skeptic", sm((t - 5.9) / 0.35))
    oma_in_chair(t, e, look=(lerp(0, -18, sm((t - 5.7) / 0.3)), -4), head=(lerp(0, 6, stop), 0, lerp(0, 8, stop)),
                 knit=1 - stop)
    milo_at_desk(t, "stress", lean=16, click=abs(math.sin(t * 12)))
    bpy.context.view_layer.update()
    hc = oma.hc.matrix_world.translation
    fwd = Wd(oma, (0, -1, 0)).normalized()
    p0 = hc + fwd * 1.5 + V((0.4, 0, -0.1))
    p1 = hc + fwd * 1.0 + V((0.12, 0, -0.04))
    pc = lerp(tuple(p0), tuple(p1), ease_out(u * 1.05))
    set_cam(pc, hc + V((0, 0, -0.12 * (1 - u))), 50, fstop=2.2, focus=hc)


@shot(7.4, 8.7)
def s4a_mouse(t, u):
    """Ihre Hand nimmt die Maus in Zeitlupe, seine Hand zieht zurück."""
    hide_tree(oma.root, False)
    props()
    k = sm((t - 7.45) / 0.9)
    milo_at_desk(t, "shock", lean=14, mouse_hand=k < 0.45)
    oma_standing((0.72, -0.12, 0), R(35), "skeptic", lean=12)
    tgt = lerp((0.5, -0.45, 1.05), (0.28, -0.6, 0.835), k)
    ik(oma, "L", tgt, Wd(oma, (-0.5, 0.3, -1)), wr=(-20 * k, 0, 0))
    ik(oma, "R", W(oma, (0.15, -0.1, 0.62)), Wd(oma, (1, 0, -1)))
    set_cam(lerp((0.42, -1.1, 0.82), (0.4, -1.04, 0.82), u), (0.2, -0.3, 1.04), 22, fstop=2.8, focus=(0.28, -0.6, 0.8))


@shot(8.7, 10.0)
def s4b_shock(t, u):
    """Milo schockiert (Nahaufnahme von vorn), Oma halb im Bild."""
    hide_tree(oma.root, False)
    props()
    jerk = ease_out((t - 8.7) / 0.18)
    milo_at_desk(t, "shock", lean=lerp(14, -4, jerk), head=(lerp(0, 8, jerk), 0, 0), mouse_hand=False, look=(18, 2))
    oma_standing((0.72, -0.12, 0), R(35), "calm", lean=12)
    ik(oma, "L", (0.28, -0.6, 0.835), Wd(oma, (-0.5, 0.3, -1)), wr=(-20, 0, 0))
    ik(oma, "R", W(oma, (0.15, -0.1, 0.62)), Wd(oma, (1, 0, -1)))
    bpy.context.view_layer.update()
    hc = milo.hc.matrix_world.translation
    p = hc + V((-0.12, -0.75 + 0.06 * u, -0.05))
    set_cam(p, hc + V((0.08, 0, -0.06)), 45, fstop=2.4, focus=hc, roll=-4)


@shot(10.0, 11.2)
def s5a_delete(t, u):
    """Bildschirm-Nahaufnahme: Indikatoren verschwinden einer nach dem anderen."""
    hide_tree(oma.root, True)
    props()
    milo_at_desk(t, "shock", mouse_hand=False)
    set_cam(lerp((0.12, -0.42, 1.12), (0.08, -0.5, 1.1), u), (0, -0.98, 1.09), 32, fstop=5.6, focus=(0, -0.98, 1.09))


@shot(11.2, 12.1)
def s5b_oma_face(t, u):
    """Oma, ruhig, im Licht des aufgeräumten Bildschirms."""
    hide_tree(oma.root, False)
    mon_light.data.energy = 10
    key.data.energy = 60
    sc.view_settings.exposure = -1.7
    props()
    milo_at_desk(t, "shock", mouse_hand=False)
    oma_standing((0.5, -0.22, 0), R(15), "calm", look=(0, -10), head=(-6, 0, 0), lean=18)
    ik(oma, "L", (0.28, -0.6, 0.835), Wd(oma, (-0.5, 0.3, -1)), wr=(-20, 0, 0))
    ik(oma, "R", W(oma, (0.15, -0.1, 0.62)), Wd(oma, (1, 0, -1)))
    bpy.context.view_layer.update()
    hc = oma.hc.matrix_world.translation
    fwd = Wd(oma, (0, -1, 0)).normalized()
    p = hc + fwd * lerp(1.0, 0.9, u) + V((0.16, 0, -0.06))
    set_cam(p, hc + V((0, 0, -0.03)), 50, fstop=2.8, focus=hc + fwd * 0.17)


@shot(12.1, 13.4)
def s5c_lines(t, u):
    """Zwei saubere Linien. Nebenmonitore aus."""
    hide_tree(oma.root, True)
    props()
    milo_at_desk(t, "shock", mouse_hand=False)
    set_cam(lerp((0.3, -0.05, 1.32), (0.22, -0.18, 1.28), sm(u)), (0, -0.98, 1.06), 24, fstop=5.6, focus=(0, -0.98, 1.09))


@shot(13.4, 16.4)
def s6_wait(t, u):
    """Halbtotale: Oma nippt am Tee und wartet, Milo zappelt. Uhr tickt."""
    hide_tree(oma.root, False)
    props(cup_in_hand=True)
    fid = math.sin(t * 9)
    milo_at_desk(t, "impatient", look=(lerp(-25, 25, 0.5 + 0.5 * math.sin(t * 2.2)), 0), lean=8 + 4 * fid,
                 head=(0, 0, 18 * math.sin(t * 2.2)), mouse_hand=False)
    for side in "LR":  # Bein wippt
        milo.leg[side][1].rotation_euler = (R(90 + (6 * fid if side == "R" else 0)), 0, 0)
    oma_standing((0.72, 0.2, 0), R(30), "calm", look=(-10, -6), lean=4)
    sip = sm((t - 14.0) / 0.5) * (1 - sm((t - 15.2) / 0.5))
    ik(oma, "R", W(oma, lerp((0.14, -0.3, 0.95), (0.03, -0.22, 1.42), sip)), Wd(oma, (1, 0, -1)), wr=(lerp(-70, -40, sip), 0, 0))
    ik(oma, "L", W(oma, (-0.18, -0.05, 0.62)), Wd(oma, (-1, 0.2, -1)))
    if 14.4 < t < 15.0:
        chars.face(oma, mix("calm", "smile", 0.0), look=(0, -6), blink=1.0)
    set_cam(lerp((0.5, -1.38, 1.8), (0.48, -1.3, 1.76), u), (0.44, 0.1, 1.24), 20, fstop=4.0, focus=(0.35, 0.1, 1.2))


@shot(16.4, 17.3)
def s7a_click(t, u):
    """Ein Klick."""
    hide_tree(oma.root, False)
    props()
    milo_at_desk(t, "impatient", mouse_hand=False)
    oma_standing((0.6, -0.22, 0), R(35), "calm", lean=22, look=(-10, -20))
    c = 1.0 if 16.75 < t < 16.85 else 0.0
    ik(oma, "L", (0.28, -0.6, 0.835 - 0.006 * c), Wd(oma, (-0.5, 0.3, -1)), wr=(-20 - 12 * c, 0, 0))
    ik(oma, "R", W(oma, (0.14, -0.3, 0.95)), Wd(oma, (1, 0, -1)), wr=(-70, 0, 0))
    set_cam(lerp((0.42, -1.1, 0.82), (0.41, -1.06, 0.82), u), (0.22, -0.35, 1.0), 26, fstop=2.8, focus=(0.28, -0.6, 0.82))


@shot(17.3, 18.0)
def s7b_off(t, u):
    hide_tree(oma.root, True)
    props()
    milo_at_desk(t, "impatient", mouse_hand=False)
    set_cam((0.06, -0.48, 1.1), (0, -0.98, 1.09), 30, fstop=5.6, focus=(0, -0.98, 1.09))


@shot(18.0, 19.6)
def s7c_jaw(t, u):
    """Milo, Kinnlade fällt. Hinten strickt Oma schon wieder."""
    hide_tree(oma.root, False)
    props(knitting=True)
    drop = ease_out((t - 18.15) / 0.35)
    e = mix("impatient", "shock", drop)
    milo_at_desk(t, e, mouse_hand=False, lean=lerp(8, 0, drop), head=(lerp(0, 5, drop), 0, 0), look=(0, 0))
    oma_in_chair(t, "calm", look=(0, -6))
    bpy.context.view_layer.update()
    hc = milo.hc.matrix_world.translation
    oh = oma.hc.matrix_world.translation
    p = V((0.25, -0.72 + 0.06 * u, 1.24))
    fo = lerp(tuple(hc), tuple(oh), sm((t - 18.9) / 0.4))
    set_cam(p, (-0.12, 1.55, 1.16), 24, fstop=2.8, focus=fo)


@shot(19.6, 22.6)
def s8_book(t, u):
    """„Grandma, where did you learn that?“ – sie zieht das Buch aus dem Strickkorb."""
    hide_tree(oma.root, False)
    reach = sm((t - 20.4) / 0.5)
    lift = sm((t - 20.95) / 0.55)
    props(knitting=reach < 0.5, book_in_hand=t > 20.85)
    e = mix("calm", "smile", sm((t - 21.4) / 0.4))
    oma_in_chair(t, e, look=(lerp(-14, 0, lift), lerp(0, -4, lift)), head=(0, 0, lerp(-10, 0, lift)),
                 knit=1 - reach)
    milo_at_desk(t, "amazed", mouse_hand=False)
    bpy.context.view_layer.update()
    hc = oma.hc.matrix_world.translation
    fwd = Wd(oma, (0, -1, 0)).normalized()
    p = hc + fwd * lerp(1.5, 1.2, sm(u)) + V((-0.05, 0, -0.2))
    tgt = hc + V((0, 0, lerp(-0.14, -0.24, lift)))
    set_cam(p, tgt, 38, fstop=4.0, focus=hc + V((0, 0, -0.1)))
    basket_w = V((0.92, 1.55, 0.36))
    hold = W(oma, (0.0, -0.46, 0.8))
    bpy.context.view_layer.update()
    if lift > 0:
        bp = lerp(tuple(basket_w + V((0, 0, 0.08))), tuple(hold), lift)
        book.location = bp
        camv = (cam.location - V(bp)).normalized()
        q = (-camv).to_track_quat("Y", "Z")
        book.rotation_euler = q.to_euler()
        book.rotation_euler.rotate_axis("Y", R(lerp(-40, 0, lift)))
    if reach > 0:
        if lift <= 0:
            tgt = lerp(tuple(W(oma, (0.08, -0.42, 0.86))), tuple(basket_w), reach)
        else:
            tgt = V(book.location) + Wd(oma, (0.085, 0.0, -0.06))
        ik(oma, "R", tgt, Wd(oma, (1, 0.3, -0.6)), wr=(lerp(-30, -10, lift), 0, 0))


def apply(t):
    for t0, t1, fn in SHOTS:
        if t0 <= t < t1:
            # Grundzustände zurücksetzen
            for side in "LR":
                milo.leg[side][1].rotation_euler = (R(90), 0, 0)
            screens_state(t)
            key.data.energy = 140
            sc.view_settings.exposure = -1.2
            fn(t, (t - t0) / (t1 - t0))
            return fn.__name__
    raise SystemExit(f"keine Szene für t={t}")


def render(path):
    sc.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


if a.at:
    Path(a.out).mkdir(parents=True, exist_ok=True)
    for t in a.at:
        print("shot", apply(t), tuple(round(x, 2) for x in cam.location), tuple(round(x, 2) for x in book.location), cam_d.dof.focus_distance, flush=True)
        render(Path(a.out) / f"t{t:05.2f}.png")
else:
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f0, f1 = round(a.range[0] * FPS), round(a.range[1] * FPS)
    frames = []
    for t0, t1, fn in SHOTS:
        s0, s1 = max(f0, math.ceil(t0 * FPS - 1e-6)), min(f1, math.ceil(t1 * FPS - 1e-6))
        frames += list(range(s0, s1, a.step))
    for fr in frames:
        p = out / f"{fr:04d}.png"
        if a.skip_existing and p.exists():
            continue
        t = fr / FPS
        apply(t)
        render(p)
        print("frame", fr, flush=True)

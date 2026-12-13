"""„They say trading is gambling“ – Klassenzimmer + Milos Zimmer, Animation und Kameras aller Blender-Szenen (0–23,4 s).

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

# Kalender an der Rückwand (Haken kommen in S10 dazu)
cal_m, cal_tex = img_node_mat("calendar", SCR / "cal_00.png", rough=0.7)
plane("calendar", 0.42, 0.48, (0.83, 2.885, 1.45), cal_m)
rbox("cal_pin", (0.03, 0.01, 0.03), (0.83, 2.875, 1.71), mat("pin", (0.8, 0.1, 0.1), 0.3), sub=0, bevel=0.003)

import bmesh  # noqa: E402

LAMPSHADE = mat("lampshade", (0.9, 0.75, 0.3), 0.4, metal=0.6)
BULB = mat("bulb", (1, 0.8, 0.5), 0.3)
bb = BULB.node_tree.nodes["Principled BSDF"]
bb.inputs["Emission Color"].default_value = (1.0, 0.7, 0.4, 1)
bb.inputs["Emission Strength"].default_value = 25.0


def desk_lamp(name, loc, rotz=0.0, energy=40):
    """Schreibtischlampe: Fuß, Arm, Schirm, Glühbirne + Punktlicht."""
    root = empty(name, loc)
    root.rotation_euler = (0, 0, rotz)
    cyl(f"{name}_base", 0.07, 0.02, (0, 0, 0.01), LAMPSHADE, root, verts=32)
    rbox(f"{name}_arm1", (0.018, 0.018, 0.34), (0, 0.04, 0.17), LAMPSHADE, root, rot=(R(-14), 0, 0), sub=0, bevel=0.005)
    rbox(f"{name}_arm2", (0.018, 0.018, 0.26), (0, -0.04, 0.38), LAMPSHADE, root, rot=(R(60), 0, 0), sub=0, bevel=0.005)
    me = bpy.data.meshes.new(f"{name}_shade")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.085, radius2=0.03, depth=0.12)
    bm.to_mesh(me)
    bm.free()
    sh = bpy.data.objects.new(f"{name}_shade", me)
    chars.link(sh, root)
    sh.location = (0, -0.16, 0.42)
    sh.rotation_euler = (R(-40), 0, 0)
    me.materials.append(LAMPSHADE)
    sh.modifiers.new("sol", "SOLIDIFY").thickness = 0.004
    sphere(f"{name}_bulb", 0.025, (0, -0.17, 0.4), BULB, root)
    bpy.context.view_layer.update()
    lp = point(f"{name}_light", tuple(root.matrix_world @ V((0, -0.2, 0.36))), (1.0, 0.62, 0.32), energy, 0.05)
    return root, lp


room_lamp, room_lamp_light = desk_lamp("rlamp", (0.85, -0.78, 0.762), R(-30), 35)

# Buch (echtes Cover)
book = empty("bookp", (0, 0, 0))
BW, BH, BD = 0.15, 0.225, 0.022
rbox("book_block", (BW, BD, BH), (0, 0, 0), mat("bookblk", (0.02, 0.02, 0.025), 0.5), book, sub=0, bevel=0.002)
cov_m, _ = img_node_mat("cover", COVER, rough=0.45)
plane("book_cover", BW, BH, (0, -BD / 2 - 0.0008, 0), cov_m, parent=book)
rbox("book_pages", (BW - 0.008, BD - 0.006, BH - 0.008), (0.004, 0, 0), mat("paper", (0.85, 0.8, 0.7), 0.9), book, sub=0,
     bevel=0)

# ------------------------------------------------------------------ Klassenzimmer (x um CX versetzt)
CX = 20.0


def C(x, y, z=0.0):
    return (x + CX, y, z)


CWALL = mat("cwall", (0.62, 0.55, 0.42), 0.9)
CWALL2 = mat("cwall2", (0.33, 0.45, 0.50), 0.9)
CFLOOR = mat("cfloor", (0.36, 0.22, 0.12), 0.4)
CEIL = mat("ceil", (0.8, 0.78, 0.74), 0.9)
METAL = mat("metal", (0.55, 0.57, 0.6), 0.35, metal=0.9)
SDESK = mat("sdesk", (0.62, 0.42, 0.22), 0.45, coat=0.3)
SCHAIR = mat("schair", (0.12, 0.30, 0.55), 0.5)
SKY = mat("sky", (0.6, 0.8, 1.0), 1.0)
skb = SKY.node_tree.nodes["Principled BSDF"]
skb.inputs["Emission Color"].default_value = (0.75, 0.88, 1.0, 1)
skb.inputs["Emission Strength"].default_value = 3.0
PANEL = mat("panel", (1, 1, 1), 0.5)
pb = PANEL.node_tree.nodes["Principled BSDF"]
pb.inputs["Emission Color"].default_value = (1.0, 0.97, 0.9, 1)
pb.inputs["Emission Strength"].default_value = 4.0

rbox("cfloor", (6, 7, 0.1), C(0, -0.2, -0.05), CFLOOR, sub=0, bevel=0)
for i in range(16):
    rbox(f"ctile{i}", (0.006, 7, 0.002), C(-3 + i * 0.4, -0.2, 0.0005), WOOD_D, sub=0, bevel=0)
rbox("cwall_front", (6, 0.1, 3.3), C(0, -3.35, 1.65), CWALL2, sub=0, bevel=0)
rbox("cwall_back", (6, 0.1, 3.3), C(0, 3.0, 1.65), CWALL, sub=0, bevel=0)
rbox("cwall_left", (0.1, 7, 3.3), C(-2.8, -0.2, 1.65), CWALL, sub=0, bevel=0)
rbox("cwall_right", (0.1, 7, 3.3), C(2.8, -0.2, 1.65), CWALL, sub=0, bevel=0)
rbox("ceil", (6, 7, 0.1), C(0, -0.2, 3.3), CEIL, sub=0, bevel=0)
for i, y in enumerate((-1.8, 0.4, 2.2)):
    for j, x in enumerate((-1.2, 1.2)):
        rbox(f"cpanel{i}{j}", (0.9, 0.5, 0.02), C(x, y, 3.24), PANEL, sub=0, bevel=0)
# Tafel
board_m, _ = img_node_mat("board", SCR / "board.png", rough=0.85)
plane("board", 2.4, 1.1, C(0, -3.29, 1.55), board_m, rot=(0, 0, R(180)))
for z in (0.99, 2.11):
    rbox(f"bframe{z}", (2.5, 0.05, 0.05), C(0, -3.27, z), WOOD, sub=0, bevel=0.01)
for x in (-1.23, 1.23):
    rbox(f"bframev{x}", (0.05, 0.05, 1.17), C(x, -3.27, 1.55), WOOD, sub=0, bevel=0.01)
rbox("chalk_tray", (2.4, 0.09, 0.02), C(0, -3.24, 0.97), WOOD, sub=0, bevel=0.005)
for i in range(3):
    cyl(f"chalk{i}", 0.006, 0.07, C(-0.8 + i * 0.12, -3.22, 0.99), CERAMIC, rot=(0, R(90), 0))
# Fenster rechte Wand
cwin = []
for i, y in enumerate((-1.8, 0.0, 1.8)):
    w = plane(f"cwin{i}", 1.2, 1.5, C(2.74, y, 1.7), SKY, rot=(0, 0, R(90)))
    cwin.append(w)
    rbox(f"cwinf{i}a", (0.06, 1.28, 0.06), C(2.72, y, 2.48), WOOD, sub=0, bevel=0.01)
    rbox(f"cwinf{i}b", (0.06, 1.28, 0.06), C(2.72, y, 0.92), WOOD, sub=0, bevel=0.01)
    rbox(f"cwinf{i}c", (0.06, 0.05, 1.5), C(2.72, y, 1.7), WOOD, sub=0, bevel=0.01)
# Rückwand: Regal mit Büchern, Poster
rbox("shelf_body", (1.6, 0.35, 1.2), C(-1.6, 2.78, 0.6), WOOD, sub=0, bevel=0.01)
rr = __import__("random").Random(7)
for s in range(3):
    x = -2.32
    while x < -0.92:
        w = rr.uniform(0.03, 0.06)
        h = rr.uniform(0.2, 0.3)
        col = rr.choice([(0.6, 0.1, 0.1), (0.1, 0.3, 0.6), (0.8, 0.6, 0.1), (0.15, 0.45, 0.2), (0.85, 0.85, 0.8)])
        rbox(f"sb{s}_{x:.2f}", (w, 0.22, h), C(x + w / 2, 2.66, 0.08 + s * 0.38 + h / 2), mat(f"sbm{s}{x:.2f}", col, 0.7),
             sub=0, bevel=0.003)
        x += w + 0.006
for i, (x, z, w, h, c) in enumerate([(0.6, 1.9, 0.9, 0.6, (0.85, 0.75, 0.35)), (1.75, 1.75, 0.6, 0.8, (0.3, 0.55, 0.7))]):
    rbox(f"cposter{i}", (w, 0.02, h), C(x, 2.94, z), mat(f"cpm{i}", c, 0.8), sub=0, bevel=0)
# linke Wand: Pinnwand mit Zetteln
rbox("pinboard", (0.04, 1.6, 0.9), C(-2.74, -0.4, 1.6), mat("cork", (0.55, 0.38, 0.2), 0.95), sub=0, bevel=0)
for i in range(8):
    rbox(f"pin_note{i}", (0.01, 0.2, 0.25), C(-2.715, -1.0 + (i % 4) * 0.4, 1.4 + (i // 4) * 0.4),
         mat(f"pnm{i}", rr.choice([(0.95, 0.95, 0.9), (1.0, 0.85, 0.3), (0.6, 0.85, 1.0)]), 0.8),
         rot=(R(rr.uniform(-6, 6)), 0, 0), sub=0, bevel=0)


def student_desk(name, x, y):
    rbox(f"{name}_top", (0.78, 0.52, 0.035), C(x, y - 0.42, 0.72), SDESK, sub=0, bevel=0.008)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"{name}_leg{sx}{sy}", 0.015, 0.7, C(x + sx * 0.35, y - 0.42 + sy * 0.22, 0.35), METAL)
    rbox(f"{name}_seat", (0.42, 0.4, 0.035), C(x, y + 0.06, 0.42), SCHAIR, sub=0, bevel=0.01)
    rbox(f"{name}_back", (0.4, 0.03, 0.26), C(x, y + 0.27, 0.72), SCHAIR, rot=(R(-6), 0, 0), sub=0, bevel=0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"{name}_cleg{sx}{sy}", 0.011, 0.42, C(x + sx * 0.17, y + 0.06 + sy * 0.16, 0.21), METAL)
        cyl(f"{name}_cpost{sx}", 0.011, 0.34, C(x + sx * 0.17, y + 0.25, 0.6), METAL)


SEATS = {"girl": (-1.2, 0.0), "milo": (0.0, 0.0), "boy": (1.2, 0.0), "ex1": (-1.2, 1.4), "ex2": (1.2, 1.4),
         "empty": (0.0, 1.4)}
for nm, (x, y) in SEATS.items():
    student_desk(f"sd_{nm}", x, y)
# Hefte/Stifte auf den Tischen
for nm, (x, y) in SEATS.items():
    rbox(f"nb_{nm}", (0.21, 0.28, 0.008), C(x - 0.12, y - 0.45, 0.742), mat(f"nbm{nm}", (0.9, 0.9, 0.85), 0.8),
         rot=(0, 0, R(rr.uniform(-12, 12))), sub=0, bevel=0)
    cyl(f"pen_{nm}", 0.004, 0.14, C(x + 0.12, y - 0.45, 0.744), mat(f"penm{nm}", (0.9, 0.7, 0.1), 0.4),
        rot=(R(90), 0, R(rr.uniform(20, 70))))
# Rucksack am leeren Platz
rbox("backpack", (0.3, 0.18, 0.4), C(0.15, 1.75, 0.2), mat("bp", (0.7, 0.15, 0.15), 0.8), sub=2, bevel=0.05)
# Lehrerpult (Sculta-Tisch, gedreht) + Stuhl
TD = (1.45, -2.05)
sculta_part("tdesk", "desk.glb", C(TD[0], TD[1], 0), R(180))
rbox("tchair_seat", (0.48, 0.46, 0.06), C(TD[0], TD[1] - 0.82, 0.42), CHAIR, sub=1, bevel=0.02)
rbox("tchair_back", (0.46, 0.06, 0.5), C(TD[0], TD[1] - 1.08, 0.75), CHAIR, rot=(R(6), 0, 0), sub=1, bevel=0.02)
cyl("tchair_post", 0.03, 0.38, C(TD[0], TD[1] - 0.82, 0.2), BRASS)
for i, (dx, col) in enumerate([(-0.55, (0.6, 0.1, 0.1)), (-0.5, (0.1, 0.3, 0.6)), (-0.45, (0.2, 0.5, 0.25))]):
    rbox(f"tbook{i}", (0.2, 0.28, 0.04), C(TD[0] + dx + 0.1, TD[1] - 0.05, 0.78 + i * 0.04), mat(f"tbm{i}", col, 0.6),
         rot=(0, 0, R(i * 8)), sub=0, bevel=0.004)
sphere("apple", 0.045, C(TD[0] + 0.25, TD[1] + 0.05, 0.81), mat("apple", (0.7, 0.05, 0.05), 0.3, coat=0.5))
class_lamp, class_lamp_light = desk_lamp("clamp", C(TD[0] + 0.55, TD[1] + 0.05, 0.762), R(160), 45)

# ------------------------------------------------------------------ Figuren
milo = chars.build("milo", (0, 0.0, 0))
teacher = chars.build("teacher", C(0, -2.7, 0))
teacher.root.scale = (1.08, 1.08, 1.08)
girl = chars.build("girl", C(-1.2, 0.06, 0))
boy = chars.build("boy", C(1.2, 0.06, 0))
ex1 = chars.build("girl", C(-1.2, 1.46, 0))
ex2 = chars.build("boy", C(1.2, 1.46, 0))
for c_, col in ((ex1, (0.75, 0.35, 0.1)), (ex2, (0.45, 0.12, 0.35))):
    c_.mats["TOP"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
GL = mat("lens", (1, 1, 1), 0.0)
gl = GL.node_tree.nodes["Principled BSDF"]
gl.inputs["Transmission Weight"].default_value = 1.0
gl.inputs["IOR"].default_value = 1.05
for sx in (-1, 1):
    cyl(f"milo_lens{sx}", 0.048, 0.002, (sx * 0.064, -0.17, 0.03), GL, milo.hc, rot=(R(90), 0, 0), verts=32)

# ------------------------------------------------------------------ Licht
mon_light = area("mon_light", (0, -0.9, 1.1), (0, 0, 1.2), 0.65, (1, 0.3, 0.35), 40, sy=0.38)
side_light = area("side_light", (0.5, -0.8, 1.1), (0, 0, 1.2), 0.5, (1, 0.25, 0.3), 15)
key = area("key", (1.6, -1.2, 2.4), (0.2, 0.4, 1.0), 1.4, (1.0, 0.85, 0.7), 140)
rim = area("rim", (-1.6, 2.4, 2.4), (0, 0, 1.1), 1.2, (0.55, 0.65, 1.0), 160)
fill = area("fill", (0, -0.5, 2.8), (0, 0.5, 0), 2.0, (1.0, 0.8, 0.6), 30)
room_sun = area("room_sun", (-1.2, -1.45, 1.7), (0.3, 0.6, 0.9), 1.1, (1.0, 0.82, 0.6), 0)
c_win = area("c_win", C(2.55, -0.4, 1.8), C(-1.5, -0.4, 0.6), 3.5, (1.0, 0.93, 0.82), 900, sy=1.6)
c_fill = area("c_fill", C(0, -0.4, 3.1), C(0, -0.4, 0), 4.0, (1.0, 0.95, 0.88), 300, sy=5.0)
c_front = area("c_front", C(-0.6, -2.2, 2.4), C(0, 0.3, 1.0), 1.2, (1.0, 0.9, 0.8), 120)
c_back = area("c_back", C(0.4, 2.4, 2.4), C(0, -2.7, 1.4), 1.2, (0.9, 0.93, 1.0), 120)
c_moon = area("c_moon", C(2.55, -1.8, 2.0), C(1.2, -2.6, 1.0), 1.5, (0.4, 0.55, 1.0), 0)
ROOM_LIGHTS = [mon_light, side_light, key, rim, fill]
CLASS_LIGHTS = [c_win, c_fill, c_front, c_back]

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


def set_cal(n):
    img = f"cal_{n:02d}.png"
    im = bpy.data.images.get(img)
    if im is None:
        im = bpy.data.images.load(str(SCR / img))
        im.name = img
    cal_tex.image = im


EXPR = dict(chars.EXPR)
EXPR["laugh"] = dict(lid=0.62, low=0.55, bang=10, bz=0.012, smile=1.0, open=1.0)
EXPR["proud"] = dict(lid=0.22, low=0.15, bang=-4, bz=0.0, smile=0.45, open=0.0)
EXPR["focus"] = dict(lid=0.4, low=0.1, bang=-6, bz=0.0, smile=0.05, open=0.0)
EXPR["happy"] = dict(lid=0.2, low=0.25, bang=8, bz=0.008, smile=0.8, open=0.25)
EXPR["read"] = dict(lid=0.55, low=0.1, bang=10, bz=0.008, smile=0.1, open=0.12)


def E(e1, e2=None, t=0.0):
    a_ = EXPR[e1] if isinstance(e1, str) else e1
    if e2 is None:
        return a_
    return chars.lerpd(a_, EXPR[e2] if isinstance(e2, str) else e2, clamp(t))


def mode(m):
    """Lichtstimmung je Set: class_day, class_night, room_night, room_lamp, room_morn."""
    room = m.startswith("room")
    for l_ in ROOM_LIGHTS:
        l_.hide_render = not room
    for l_ in CLASS_LIGHTS:
        l_.hide_render = room or m == "class_night"
    c_moon.data.energy = 60 if m == "class_night" else 0
    class_lamp_light.data.energy = 45 if m == "class_night" else 0
    bb.inputs["Emission Strength"].default_value = 25.0
    pb.inputs["Emission Strength"].default_value = 4.0 if m == "class_day" else 0.0
    if m == "class_night":
        skb.inputs["Emission Color"].default_value = (0.04, 0.08, 0.22, 1)
        skb.inputs["Emission Strength"].default_value = 1.0
    else:
        skb.inputs["Emission Color"].default_value = (0.75, 0.88, 1.0, 1)
        skb.inputs["Emission Strength"].default_value = 3.0
    room_lamp_light.data.energy = {"room_lamp": 45, "room_morn": 0}.get(m, 0)
    if m == "room_morn":
        nb.inputs["Emission Color"].default_value = (1.0, 0.8, 0.55, 1)
        nb.inputs["Emission Strength"].default_value = 6.0
        room_sun.data.energy = 260
        key.data.energy = 200
        rim.data.energy = 120
        fill.data.energy = 80
    else:
        nb.inputs["Emission Color"].default_value = (0.08, 0.16, 0.45, 1)
        nb.inputs["Emission Strength"].default_value = 1.2
        room_sun.data.energy = 0
        rim.data.energy = 160
        fill.data.energy = 30


def screens_state(t):
    """Bildschirme, Monitorlicht, Uhr, Kalender über die ganze Geschichte."""
    blink = int(t * 4) % 2
    if t < 9.7:
        n = 6 + min(8, int(max(0.0, t - 8.0) / 0.2))
        set_screen("monC", f"{'spagb' if blink else 'spag'}_{n:02d}.png")
    elif t < 10.55:
        set_screen("monC", f"{'spagb' if blink else 'spag'}_14.png")
    elif t < 11.45:
        set_screen("monC", "crash.png")
    elif t < 13.3:
        set_screen("monC", "off.png")
    elif t < 15.35:
        k = int(clamp((t - 13.45) / 1.7) * 40)
        set_screen("monC", f"clean_{k:02d}.png")
    else:
        set_screen("monC", "clean_40.png")
    if t < 11.45:
        s = int(t * 6) % 4
        set_screen("monL", f"side_{s}.png")
        set_screen("monR", f"side_{(s + 2) % 4}.png")
    else:
        set_screen("monL", "off.png")
        set_screen("monR", "off.png")
    if t < 11.45:
        col, e = (1.0, 0.22 + 0.08 * blink, 0.32), 26 + 8 * blink
    elif t < 13.3:
        col, e = (0.5, 0.6, 1.0), 2
    else:
        col, e = (0.85, 0.92, 1.0), 18
    mon_light.data.color = col
    mon_light.data.energy = e
    side_light.data.color = col
    side_light.data.energy = 18 if t < 11.45 else 0
    hand_s.rotation_euler = (0, 0, R(-6 * int(t + 20)))
    if t < 15.35:
        hand_h.rotation_euler = (0, 0, R(-60))
        hand_m.rotation_euler = (0, 0, R(40))
        set_cal(int(clamp((t - 8) / 5) * 3))
    else:
        hand_h.rotation_euler = (0, 0, R(-210))
        hand_m.rotation_euler = (0, 0, R(0))
        set_cal(3 + int(clamp((t - 15.5) / 1.9) * 17))


# ------------------------------------------------------------------ Posen
def milo_at_desk(t, mood="stress", look=(0, 0), lean=14, head=(0, 0, 0), mouse_hand=True, click=0.0, blink=0.0):
    place(milo, (0, 0.06, 0))
    chars.seated(milo, lean=lean, head=head)
    chars.face(milo, E(mood) if isinstance(mood, str) else mood, look=look, blink=blink)
    if mouse_hand:
        ik(milo, "R", (0.28, -0.6, 0.812 - 0.005 * click), Wd(milo, (1, 0.3, -1)), wr=(-15 - 10 * click, 0, 0))
    else:
        ik(milo, "R", W(milo, (0.12, -0.3, 0.68)), Wd(milo, (1, 0.2, -1)), wr=(-10, 0, 0))
    ik(milo, "L", (-0.12 + 0.02 * math.sin(t * 25), -0.6, 0.83), Wd(milo, (-1, 0.3, -1)), wr=(-15, 0, 0))


def student(c, seat, mood="neutral", look=(0, 0), head=(0, 0, 0), raise_r=0.0, lean=4, blink=0.0, t=0.0):
    x, y = SEATS[seat]
    place(c, C(x, y + 0.06, 0))
    chars.seated(c, lean=lean, head=head)
    chars.face(c, E(mood) if isinstance(mood, str) else mood, look=look, blink=blink)
    for side, sx in (("L", -1), ("R", 1)):
        rest = W(c, (sx * 0.13, -0.36, 0.79))
        if side == "R" and raise_r > 0:
            up = W(c, (0.2, -0.12, 1.62 + 0.015 * math.sin(t * 9)))
            tgt = lerp(tuple(rest), tuple(up), sm(raise_r))
            ik(c, "R", tgt, Wd(c, (1, 0.6, -0.3)), wr=(lerp(-15, 10, raise_r), 0, 0))
        else:
            ik(c, side, rest, Wd(c, (sx, 0.3, -1)), wr=(-15, 0, 0))


def classroom(t, skip=()):
    """Hintergrund-Schüler und Grundposen."""
    if "girl" not in skip:
        student(girl, "girl", "neutral", look=(0, 0), blink=blink_at(t, [0.7, 2.9]), t=t)
    if "boy" not in skip:
        student(boy, "boy", "neutral", look=(0, 0), blink=blink_at(t, [1.3, 3.1]), t=t)
    if "milo" not in skip:
        student(milo, "milo", "calm", blink=blink_at(t, [1.8]), t=t)
    student(ex1, "ex1", "neutral", blink=blink_at(t, [0.4, 2.2]), head=(0, 0, 6), t=t)
    student(ex2, "ex2", "calm", blink=blink_at(t, [1.0]), head=(0, 0, -5), t=t)


def teacher_stand(pos, rotz=R(180), mood="neutral", look=(0, 0), head=(0, 0, 0), lean=0, blink=0.0):
    place(teacher, pos, rotz)
    chars.standing(teacher, lean=lean, head=head)
    chars.face(teacher, E(mood) if isinstance(mood, str) else mood, look=look, blink=blink)
    for side, sx in (("L", -1), ("R", 1)):
        ik(teacher, side, W(teacher, (sx * 0.2, -0.05, 0.42)), Wd(teacher, (sx, 0.2, 0)), wr=(0, 0, 0),
           lens=(0.29, 0.32))


def props(book_on=False):
    hide_tree(book, not book_on)


def book_to(loc, face_cam=True, tilt=0.0, roll=0.0):
    book.location = loc
    bpy.context.view_layer.update()
    camv = (cam.location - V(loc)).normalized()
    q = (-camv).to_track_quat("Y", "Z")
    book.rotation_euler = q.to_euler()
    if tilt:
        book.rotation_euler.rotate_axis("X", R(tilt))
    if roll:
        book.rotation_euler.rotate_axis("Y", R(roll))


def hold_book(c, lens=(0.27, 0.30)):
    """Beide Hände an die Buchkanten."""
    bpy.context.view_layer.update()
    m = book.matrix_world
    for side, sx in (("L", -1), ("R", 1)):
        p = m @ V((sx * (BW / 2 + 0.01), 0.01, -0.02))
        ik(c, side, p, Wd(c, (sx, 0.4, -1)), wr=(-10, 0, R(sx * 20) * 0), lens=lens)


# ------------------------------------------------------------------ Szenen
SHOTS = []


def shot(t0, t1):
    def deco(fn):
        SHOTS.append((t0, t1, fn))
        return fn
    return deco


TPOS = C(1.35, -2.8, 0)


@shot(0.0, 2.3)
def s1_class(t, u):
    """Totale von hinten: Lehrer an der Tafel fragt nach Träumen."""
    mode("class_day")
    props()
    classroom(t)
    talk = 0.25 + 0.25 * abs(math.sin(t * 11))
    e = dict(E("calm"))
    e["open"] = talk if t < 2.0 else 0.0
    teacher_stand(TPOS, R(180) + R(10 * math.sin(t * 1.5)), e, head=(0, 0, 8 * math.sin(t * 2)),
                  blink=blink_at(t, [1.1]))
    # zeigt auf die Tafel
    ik(teacher, "R", lerp(C(0.95, -3.15, 1.75), C(0.85, -3.12, 1.68), sm(u)), Wd(teacher, (1, 0.0, -0.3)),
       wr=(0, 0, 0), lens=(0.29, 0.32))
    set_cam(lerp(C(0.25, 2.5, 2.05), C(0.3, 1.95, 1.9), sm(u)), C(0.45, -2.6, 1.3), 26, fstop=5.6,
            focus=C(1.35, -2.8, 1.6))


@shot(2.3, 3.35)
def s2_girl(t, u):
    """„Doctor.“ – Mädchen meldet sich."""
    mode("class_day")
    props()
    classroom(t, skip=("girl",))
    teacher_stand(TPOS)
    student(girl, "girl", E("calm", "happy", (t - 2.3) / 0.4), look=(8, 4), head=(-6, 0, 10),
            raise_r=clamp((t - 2.25) / 0.35), blink=blink_at(t, [3.05]), t=t)
    bpy.context.view_layer.update()
    hc = girl.hc.matrix_world.translation
    p = hc + V((0.55, -1.7, 0.0)) + V((-0.03, 0.12, 0)) * u
    set_cam(p, hc + V((0.1, 0, 0.12)), 38, fstop=2.4, focus=hc)


@shot(3.35, 4.35)
def s3_boy(t, u):
    """„Engineer.“ – Junge, stolz."""
    mode("class_day")
    props()
    classroom(t, skip=("boy",))
    teacher_stand(TPOS)
    student(boy, "boy", E("calm", "proud", (t - 3.35) / 0.3), look=(-8, 4), head=(-6, 0, -10),
            raise_r=clamp((t - 3.3) / 0.3), blink=blink_at(t, [4.0]), t=t)
    bpy.context.view_layer.update()
    hc = boy.hc.matrix_world.translation
    p = hc + V((-0.55, -1.7, 0.0)) + V((0.03, 0.12, 0)) * u
    set_cam(p, hc + V((-0.1, 0, 0.12)), 38, fstop=2.4, focus=hc)


@shot(4.35, 5.9)
def s4_milo(t, u):
    """„Then me. Trader.“ – Milo, selbstbewusst."""
    mode("class_day")
    props()
    classroom(t, skip=("milo",))
    teacher_stand(TPOS)
    say = 0.3 * abs(math.sin(t * 14)) if 5.0 < t < 5.5 else 0.0
    e = dict(E("calm", "proud", (t - 4.6) / 0.4))
    e["open"] = say
    student(milo, "milo", e, look=(-4, 2), head=(-8, 0, -6), raise_r=clamp((t - 4.85) / 0.3),
            blink=blink_at(t, [4.5]), t=t)
    bpy.context.view_layer.update()
    hc = milo.hc.matrix_world.translation
    d = lerp(1.9, 1.45, sm(u))
    p = hc + V((-0.2, -d, 0.0))
    set_cam(p, hc + V((0.03, 0, 0.08)), 40, fstop=2.4, focus=hc + V((0, -0.15, 0)))


@shot(5.9, 8.0)
def s5_teacher(t, u):
    """„He laughed. Trading is gambling.“ – Lehrer lacht, dann abfällig."""
    mode("class_day")
    props()
    classroom(t)
    lau = sm((t - 6.0) / 0.25) * (1 - sm((t - 7.0) / 0.3))
    e = E("laugh") if lau > 0.5 else E("skeptic")
    e = E("skeptic", "laugh", lau)
    if t > 7.0:
        e = dict(e)
        e["open"] = 0.2 * abs(math.sin(t * 12)) if t < 7.75 else 0.0
    teacher_stand(TPOS, R(180), e, head=(-12 * lau + 4 * math.sin(t * 22) * lau, 0, 6),
                  look=(-3, 0), blink=blink_at(t, [7.5]), lean=-4 * lau)
    ik(teacher, "R", W(teacher, (0.05, -0.2, 0.62)), Wd(teacher, (1, 0, 0)), wr=(0, 0, 0), lens=(0.29, 0.32))
    bpy.context.view_layer.update()
    hc = teacher.hc.matrix_world.translation
    p = hc + V((-0.35, 1.9, -0.3)) - V((0, 0.25, 0)) * sm(u)
    set_cam(p, hc + V((0.03, 0, -0.06)), 40, fstop=2.8, focus=hc)


@shot(8.0, 9.7)
def s6_alone(t, u):
    """„So I tried it alone.“ – Nacht, über die Schulter, rote Charts."""
    mode("room_night")
    props()
    look = (8 * math.sin(t * 4), 2)
    milo_at_desk(t, "stress", look=look, lean=14, click=abs(math.sin(t * 10)), blink=blink_at(t, [8.6]))
    set_cam(lerp((0.5, 0.42, 1.52), (0.42, 0.28, 1.47), sm(u)), (-0.04, -0.98, 1.06), 32, fstop=4.0,
            focus=(0, -0.98, 1.06))


@shot(9.7, 10.55)
def s7a_shock(t, u):
    """„And I lost.“ – Gesicht, Schock."""
    mode("room_night")
    props()
    milo_at_desk(t, E("stress", "shock", (t - 9.75) / 0.15), look=(0, 4), lean=lerp(14, 4, sm((t - 9.75) / 0.2)),
                 mouse_hand=True, head=(-6, 0, 0))
    bpy.context.view_layer.update()
    hc = milo.hc.matrix_world.translation
    fwd = Wd(milo, (0, -1, 0)).normalized()
    p = hc + fwd * lerp(1.05, 0.85, ease_out(u * 3)) + V((0.08, 0, 0.02))
    set_cam(p, hc + V((0.03, 0, -0.06)), 30, fstop=2.4, focus=hc + fwd * 0.17, roll=-5)


@shot(10.55, 11.45)
def s7b_crash(t, u):
    """„A lot.“ – Bildschirm: STOPPED OUT."""
    mode("room_night")
    props()
    milo_at_desk(t, "shock", mouse_hand=False)
    set_cam(lerp((-0.25, -0.52, 1.15), (-0.24, -0.57, 1.15), u), (-0.2, -0.98, 1.14), 24, fstop=5.6,
            focus=(-0.2, -0.98, 1.14), roll=-4)


@shot(11.45, 13.3)
def s8_book(t, u):
    """„Then I stopped guessing.“ – Lampe an, Monitore aus, Milo hält das Buch."""
    mode("room_lamp")
    props(book_on=True)
    milo_at_desk(t, E("calm", "focus", (t - 11.8) / 0.5), look=(0, -8), lean=10, head=(12, 0, 0), mouse_hand=False)
    set_cam(lerp((0.3, -0.7, 1.28), (0.27, -0.65, 1.26), sm(u)), (0.0, -0.15, 1.02), 20, fstop=3.2,
            focus=(0.0, -0.3, 1.0))
    lift = sm((t - 11.5) / 0.6)
    bl = lerp(W(milo, (0.0, -0.52, 0.8)), W(milo, (0.0, -0.4, 0.98)), lift)
    book_to(bl, tilt=lerp(-55, -6, lift))
    hold_book(milo)


@shot(13.3, 15.35)
def s9_plan(t, u):
    """„Structure. Risk. Patience.“ – saubere Linien statt Indikator-Chaos."""
    mode("room_lamp")
    props()
    milo_at_desk(t, "focus", mouse_hand=True)
    set_cam(lerp((0.3, -0.08, 1.32), (0.22, -0.22, 1.27), sm(u)), (0, -0.98, 1.08), 24, fstop=5.6,
            focus=(0, -0.98, 1.09))


@shot(15.35, 17.7)
def s10_days(t, u):
    """„One plan. Every single day.“ – Morgen, Kalender füllt sich mit Haken."""
    mode("room_morn")
    props()
    milo_at_desk(t, E("focus", "calm", (t - 16.4) / 0.4), look=(0, 0), lean=6, mouse_hand=True,
                 blink=blink_at(t, [16.0, 17.2]))
    set_cam(lerp((-0.32, -0.48, 1.46), (-0.28, -0.4, 1.45), sm(u)), (0.55, 1.9, 1.38), 26, fstop=4.0,
            focus=(0.1, 0.1, 1.2))


MILO_ST = C(0.05, -1.45, 0)
TPOS2 = C(0.05, -2.45, 0)


def milo_stand(mood="calm", look=(0, 0), head=(0, 0, 0), blink=0.0):
    place(milo, MILO_ST, 0.0)
    chars.standing(milo, lean=0, head=head)
    chars.face(milo, E(mood) if isinstance(mood, str) else mood, look=look, blink=blink)
    for side, sx in (("L", -1), ("R", 1)):
        ik(milo, side, W(milo, (sx * 0.2, -0.05, 0.42)), Wd(milo, (sx, 0.2, 0)), wr=(0, 0, 0))


@shot(17.7, 19.65)
def s11_how(t, u):
    """„Years later, he asked how.“ – Klassenzimmer, Lehrer fragt Milo."""
    mode("class_day")
    props()
    hide_tree(girl.root, True)
    hide_tree(boy.root, True)
    hide_tree(ex1.root, True)
    hide_tree(ex2.root, True)
    milo_stand("calm", head=(4, 0, 0))
    e = dict(E("skeptic", "amazed", 0.4))
    e["open"] = 0.25 * abs(math.sin(t * 11)) if 18.2 < t < 19.0 else 0.1
    teacher_stand(TPOS2, R(180), e, look=(0, -3), head=(-8, 0, 4), blink=blink_at(t, [18.0, 19.3]))
    bpy.context.view_layer.update()
    hc = teacher.hc.matrix_world.translation
    mh = milo.hc.matrix_world.translation
    p = mh + V((0.5, 0.75, 0.05)) + V((-0.04, -0.1, 0)) * sm(u)
    set_cam(p, hc + V((0, 0, -0.1)), 38, fstop=2.8, focus=hc)


@shot(19.65, 21.35)
def s12_give(t, u):
    """„I gave him the book.“ – Übergabe, Cover zur Kamera."""
    mode("class_day")
    props(book_on=True)
    for c_ in (girl, boy, ex1, ex2):
        hide_tree(c_.root, True)
    milo_stand("calm", head=(10, 0, 0))
    teacher_stand(TPOS2, R(180), E("skeptic", "amazed", (t - 20.4) / 0.4), look=(0, -8), head=(14, 0, 0))
    mid = V(C(0.05, -1.95, 1.12))
    reach = sm((t - 19.7) / 0.5)
    camp = lerp(C(1.85, -1.6, 1.42), C(1.72, -1.65, 1.38), sm(u))
    cam.location = camp
    bl = lerp(tuple(W(milo, (0.08, -0.25, 0.95))), tuple(mid), reach)
    book_to(bl, tilt=-8)
    bpy.context.view_layer.update()
    m = book.matrix_world
    ik(milo, "R", m @ V((0.0, 0.01, -BH / 2 - 0.005)), Wd(milo, (1, 0.3, -1)), wr=(-30, 0, 0))
    take = sm((t - 20.3) / 0.4)
    tr = lerp(tuple(W(teacher, (0.2, -0.05, 0.42))), tuple(m @ V((0.0, 0.01, BH / 2 + 0.005))), take)
    ik(teacher, "R", tr, Wd(teacher, (1, 0.2, -0.3)), wr=(-20, 0, 0), lens=(0.29, 0.32))
    set_cam(camp, tuple(mid + V((0, 0, 0.2))), 26, fstop=3.5, focus=tuple(mid))


@shot(21.35, 23.4)
def s13_secret(t, u):
    """„He's on chapter three.“ – Nachts liest der Lehrer heimlich."""
    mode("class_night")
    props(book_on=True)
    for c_ in (girl, boy, ex1, ex2, milo):
        hide_tree(c_.root, True)
    place(teacher, C(TD[0], TD[1] - 0.86, 0), R(180))
    chars.seated(teacher, lean=-14, head=(14, 0, 0))
    chars.face(teacher, E("read", "amazed", sm((t - 22.6) / 0.3) * 0.6), look=(0, 14), blink=blink_at(t, [21.9]))
    camp = lerp(C(TD[0] + 0.35, TD[1] + 0.95, 1.2), C(TD[0] + 0.28, TD[1] + 0.75, 1.17), sm(u))
    cam.location = camp
    bl = W(teacher, (0.0, -0.42, 0.98))
    book_to(bl, tilt=-12)
    hold_book(teacher, lens=(0.29, 0.32))
    bpy.context.view_layer.update()
    hc = teacher.hc.matrix_world.translation
    set_cam(camp, tuple(hc + V((0, 0, -0.18))), 34, fstop=3.2, focus=tuple(bl))


def apply(t):
    for t0, t1, fn in SHOTS:
        if t0 <= t < t1:
            for c_ in (milo, teacher, girl, boy, ex1, ex2):
                hide_tree(c_.root, False)
                for side in "LR":
                    c_.leg[side][1].rotation_euler = (R(90), 0, 0)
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
        print("shot", apply(t), tuple(round(x, 2) for x in cam.location), flush=True)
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

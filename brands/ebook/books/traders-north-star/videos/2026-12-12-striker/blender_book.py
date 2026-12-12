"""Buchpräsentation in Blender (Cycles): Paperback mit neuem Cover, Studiolicht, spiegelnder schwarzer Boden.

  python3 blender_book.py OUT_DIR [--frames 1-261] [--res 1.0] [--samples 32] [--engine CYCLES|EEVEE]

Schreibt PNG-Frames nach OUT_DIR (0001.png …). Danach mit ffmpeg zu bookshot.mp4.
Texturen: remotion/public/book/{cover,spine,back}.png
"""
import argparse
import math
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[6]
TEX = ROOT / "remotion/public/book"
FPS = 30
CTA_SEC = 4.4

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--frames", default="1-261")
ap.add_argument("--res", type=float, default=1.0)
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--engine", default="CYCLES")
a = ap.parse_args(sys.argv[1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
f0, f1 = (int(x) for x in a.frames.split("-"))
sc.frame_start, sc.frame_end = f0, f1
sc.render.resolution_x = int(1080 * a.res)
sc.render.resolution_y = int(1920 * a.res)
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
if a.engine == "CYCLES":
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.samples
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6
else:
    sc.render.engine = "BLENDER_EEVEE"

# Welt: fast schwarz, Hauch Blau (wie der Erd-Rand auf dem Cover)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.005, 0.008, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0


def img_mat(name, path, rough=0.45, coat=0.3, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(str(path))
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.25
    b.inputs["Specular IOR Level"].default_value = spec
    return m


def col_mat(name, rgb, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def box(name, size, loc, mats, uv_face_mat=None):
    """Quader mit eigenem Material pro Seite: mats = {'+x','-x','+y','-y','+z','-z'} → Material."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    order = []
    for k, m in mats.items():
        if m.name not in [x.name for x in o.data.materials]:
            o.data.materials.append(m)
        order.append(k)
    import mathutils
    for p in o.data.polygons:
        n = p.normal
        key = max([("+x", n.x), ("-x", -n.x), ("+y", n.y), ("-y", -n.y), ("+z", n.z), ("-z", -n.z)], key=lambda q: q[1])[0]
        p.material_index = [x.name for x in o.data.materials].index(mats[key].name)
    # UV: Projektion pro Seite auf 0..1 (Bild füllt die Fläche)
    me = o.data
    while me.uv_layers:  # Standard-UV des Würfels entfernen, sonst nutzt die Textur die falsche Abwicklung
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="uv")
    uv.active = True
    uv.active_render = True
    for p in me.polygons:
        n = p.normal
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if abs(n.y) > 0.5:  # Vorder-/Rückseite (Blender -y = zur Kamera)
                u = (v.x / size[0] + 0.5)
                if n.y > 0:
                    u = 1 - u
                uv.data[li].uv = (u, v.z / size[2] + 0.5)
            elif abs(n.x) > 0.5:  # Rücken / Schnitt
                u = (v.y / size[1] + 0.5)
                if n.x < 0:
                    u = 1 - u
                uv.data[li].uv = (u, v.z / size[2] + 0.5)
            else:
                uv.data[li].uv = (v.x / size[0] + 0.5, v.y / size[1] + 0.5)
    bev = o.modifiers.new("bev", "BEVEL")
    bev.width = 0.0035
    bev.segments = 3
    bev.harden_normals = True
    for poly in me.polygons:
        poly.use_smooth = True
    return o


W, H, D, B = 1.4, 2.1, 0.085, 0.006
cover = img_mat("cover", TEX / "cover.png", 0.5, 0.0, 0.25)
back = img_mat("back", TEX / "back.png", 0.5, 0.25)
spine = img_mat("spine", TEX / "spine.png", 0.5, 0.3)
edge = col_mat("edge", (0.012, 0.014, 0.018), 0.55)
paper = col_mat("paper", (0.80, 0.76, 0.68), 0.9)

book = bpy.data.objects.new("book", None)
sc.collection.objects.link(book)
parts = [
    # Buchblock
    box("pages", (W - 0.03, D - 2 * B, H - 0.03), (0, 0, 0),
        {"+x": paper, "-x": edge, "+y": paper, "-y": paper, "+z": paper, "-z": paper}),
    # Vorderer Umschlag (zur Kamera = -y)
    box("front", (W, B, H), (0, -(D / 2 - B / 2), 0),
        {"+x": edge, "-x": edge, "+y": edge, "-y": cover, "+z": edge, "-z": edge}),
    box("backc", (W, B, H), (0, (D / 2 - B / 2), 0),
        {"+x": edge, "-x": edge, "+y": back, "-y": edge, "+z": edge, "-z": edge}),
    box("spine", (B, D, H), (-W / 2 + B / 2, 0, 0),
        {"+x": edge, "-x": spine, "+y": edge, "-y": edge, "+z": edge, "-z": edge}),
]
for p in parts:
    p.parent = book
book.location = (0, 0, H / 2 + 0.001)

# Boden: schwarz, leicht spiegelnd (Kontaktschatten + Reflexion)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
floor = bpy.context.object
floor.data.materials.append(col_mat("floor", (0.008, 0.009, 0.011), 0.32))

# Licht: Softbox oben links (warm), kühles Gegenlicht hinten rechts (Erd-Rand), goldener Streif von unten rechts
def area(name, loc, rot, size, color, energy):
    d = bpy.data.lights.new(name, "AREA")
    d.size = size
    d.color = color
    d.energy = energy
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = rot
    sc.collection.objects.link(o)
    return d


def aim(o, target):
    import mathutils
    v = mathutils.Vector(target) - o.location
    o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()


key = area("key", (-4.5, -1.0, 5.5), (0, 0, 0), 2.2, (1.0, 0.98, 0.96), 500)
aim(bpy.data.objects["key"], (0, 0, 1.0))
rim = area("rim", (2.2, 4.5, 4.2), (0, 0, 0), 1.2, (0.72, 0.84, 1.0), 300)
aim(bpy.data.objects["rim"], (0, 0, 1.6))
# Light Linking: Gegenlicht trifft nur das Buch (sonst heller Fleck auf dem Boden vor der Kamera)
_rc = bpy.data.collections.new("rim_recv")
for _p in parts:
    _rc.objects.link(_p)
bpy.data.objects["rim"].light_linking.receiver_collection = _rc
gold = area("gold", (2.6, -1.4, 1.2), (0, 0, 0), 0.4, (1.0, 0.78, 0.45), 40)
aim(bpy.data.objects["gold"], (0, 0, 1.3))

cam_d = bpy.data.cameras.new("cam")
cam_d.sensor_fit = "VERTICAL"
cam_d.angle_y = math.radians(22)
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(p, q, t):
    return p + (q - p) * t


import mathutils


def pose(frame):
    t = (frame - 1) / FPS
    light = ease((t - 0.0) / 0.9)
    cta = smooth((t - (CTA_SEC - 0.2)) / 1.1)
    dolly = ease(t / (CTA_SEC + 4))
    dist = lerp(12.6, 11.4, dolly) + cta * 4.2
    ang = lerp(0.1, 0.03, dolly)
    cx, cz3 = math.sin(ang) * dist, math.cos(ang) * dist  # three.js x / z
    cy = 1.6 + cta * 0.3
    look_y = lerp(0.7, -0.2, cta)
    cam.location = (-cx, -cz3, cy)
    v = mathutils.Vector((0, 0, look_y + 0.0)) - cam.location
    cam.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
    book.rotation_euler = (0, 0, lerp(-0.78, -0.5, clamp(t / (CTA_SEC + 4))))
    key.energy = 500 * light
    rim.energy = 300 * light
    gold.energy = 40 * light * (0.6 + 0.4 * math.sin(t * 0.9))


out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
for fr in range(f0, f1 + 1):
    sc.frame_set(fr)
    pose(fr)
    sc.render.filepath = str(out / f"{fr:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("frame", fr, flush=True)

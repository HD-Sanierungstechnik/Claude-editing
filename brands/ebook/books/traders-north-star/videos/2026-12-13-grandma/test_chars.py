import sys, math
from pathlib import Path
import bpy, mathutils
sys.path.insert(0, str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
import chars
from chars import R
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = int(sys.argv[2]) if len(sys.argv) > 2 else 16; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.08, 1)
m = chars.build("milo", (-0.45, 0, 0)); o = chars.build("oma", (0.45, 0, 0))
for c, ex in ((m, "stress"), (o, "skeptic")):
    chars.seated(c); chars.face(c, chars.EXPR[ex])
    chars.arm(c, "L", (-40, 0, 0), -60); chars.arm(c, "R", (-40, 0, 0), -60)
def area(loc, e, col, size=1.5):
    d = bpy.data.lights.new("a", "AREA"); d.energy = e; d.color = col; d.size = size
    ob = bpy.data.objects.new("a", d); ob.location = loc; sc.collection.objects.link(ob)
    v = mathutils.Vector((0, 0, 1.0)) - ob.location; ob.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
area((-1.5, -2.5, 2.2), 300, (1, .9, .8)); area((2, 1.5, 2), 200, (.6, .7, 1)); area((0.5, -2, 0.5), 60, (1, .8, .7))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
mode = sys.argv[3] if len(sys.argv) > 3 else "both"
if mode == "both":
    cam.location = (0, -3.2, 1.25); tgt = (0, 0, 1.0); cam.data.lens = 40
else:
    x = -0.45 if mode == "milo" else 0.45
    cam.location = (x, -1.1, 1.25); tgt = (x, 0, 1.22); cam.data.lens = 60
v = mathutils.Vector(tgt) - cam.location; cam.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
sc.view_settings.exposure = float(sys.argv[4]) if len(sys.argv) > 4 else 0
sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)

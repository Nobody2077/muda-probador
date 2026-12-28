# Vista rápida. Uso: blender -b ARCHIVO.blend --python blender/mirar.py -- SALIDA.png PRENDAS(coma)
import sys, math, bpy
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; e = bpy.context.scene; e.frame_set(80)
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith('Cuerpo'):
        m = bpy.data.materials.new('T'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.62, .27, .06, 1) if o.name in ('polera', 'sinmangas', 'buzo') else (.05, .07, .16, 1); b.inputs['Roughness'].default_value = .85; b.inputs['Sheen Weight'].default_value = .3
        o.data.materials.clear(); o.data.materials.append(m); s = o.modifiers.new('g', 'SOLIDIFY'); s.thickness = .003; s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1
e.render.engine = 'BLENDER_EEVEE_NEXT'; e.eevee.use_shadows = True; e.world = bpy.data.worlds.new('W'); e.world.use_nodes = True; e.world.node_tree.nodes['Background'].inputs[0].default_value = (.35, .37, .42, 1); e.world.node_tree.nodes['Background'].inputs[1].default_value = .5
def luz(en, p, s): d = bpy.data.lights.new('L', 'AREA'); d.energy = en; d.size = s; o = bpy.data.objects.new('L', d); e.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector((0, 0, 1.2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
luz(170, (2, -2.4, 2.8), .5); luz(60, (-2.4, 1.6, 2.4), 1)
def foto(n, z, dist, mm, ang, w=560, h=1000):
    c = bpy.data.objects.new('C', bpy.data.cameras.new('C')); c.data.lens = mm; e.collection.objects.link(c); a = math.radians(ang)
    c.location = (math.sin(a) * dist, -math.cos(a) * dist, z); c.rotation_euler = (Vector((0, 0, z)) - c.location).to_track_quat('-Z', 'Y').to_euler(); e.camera = c
    e.render.resolution_x, e.render.resolution_y = w, h; e.view_settings.view_transform = 'AgX'; e.render.filepath = A[0] + n; bpy.ops.render.render(write_still=True)
foto('_a.png', .95, 5.2, 85, 0); foto('_b.png', .95, 5.2, 85, 40); foto('_c.png', .95, 5.2, 85, 180); foto('_d.png', 1.55, 1.9, 85, -18)

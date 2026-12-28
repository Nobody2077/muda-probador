# Junta persona, gorro y prendas en un solo .glb. Uso: blender -b pruebas/polera.blend --python blender/exportar.py -- CARPETA_PRUEBAS SALIDA.glb
import sys, os, bpy, bmesh, time
from mathutils import Vector
C, SAL = sys.argv[sys.argv.index('--') + 1:]; esc = bpy.context.scene; rig = bpy.data.objects['Rig']; H = 'mixamorig:'
ROPA = ['polera', 'sinmangas', 'buzo', 'recto', 'ancho', 'short']
for n in ROPA[1:] + ['gorro']:
    with bpy.data.libraries.load(f'{C}/{n}.blend') as (a, b): b.objects = [n]
    esc.collection.objects.link(b.objects[0])
esc.frame_set(80); g = bpy.data.objects['gorro']; g.modifiers.clear(); g.modifiers.new('Rig', 'ARMATURE').object = rig
for m in bpy.data.objects['Cuerpo'].modifiers: m.show_viewport = True
bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get()
mallas = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in ROPA and o.users_collection]
nuevas = {o: bpy.data.meshes.new_from_object(o.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep) for o in mallas}
for o, m in nuevas.items():
    mw = o.matrix_world.copy(); o.modifiers.clear(); o.shape_key_clear() if o.data.shape_keys else None; o.data = m
# la pose final pasa a ser la de reposo
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT'); rig.animation_data_clear(); esc.frame_set(1)
rig.name = 'Rig'
# cuerpo: fuera lo que siempre tapa la ropa
cu = bpy.data.objects['Cuerpo']; gn = {x.index: x.name.replace(H, '') for x in cu.vertex_groups}; bm = bmesh.new(); bm.from_mesh(cu.data); dl = bm.verts.layers.deform.active
def d(v): return max(((w, gn[i]) for i, w in v[dl].items() if i in gn and (H + gn[i]) in rig.data.bones), default=(0, ''))[1]
tapado = lambda v: (d(v) in ('Hips', 'Spine', 'Spine1') and v.co.z < 1.30) or (d(v) == 'Spine2' and v.co.z < 1.30 and abs(v.co.x) < .15) or ('UpLeg' in d(v) and v.co.z > .66)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if tapado(v)], context='VERTS'); bm.to_mesh(cu.data); bm.free()
# ojos separados, cada uno con su centro
ojos = next(o for o in mallas if 'high-poly' in o.name); lados = []
for s, n in ((1, 'ojoI'), (-1, 'ojoD')):
    bm = bmesh.new(); bm.from_mesh(ojos.data); bm.transform(ojos.matrix_world); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.x * s < 0], context='VERTS')
    c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); lo = Vector([min(v.co[i] for v in bm.verts) for i in range(3)]); hi = Vector([max(v.co[i] for v in bm.verts) for i in range(3)]); c = (lo + hi) / 2
    bm.transform(__import__('mathutils').Matrix.Translation(-c)); m = bpy.data.meshes.new(n); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(n, m); esc.collection.objects.link(o); o.location = c
    for p in m.polygons: p.use_smooth = True
    m.materials.append(ojos.data.materials[0]); lados.append(o); print('OJO', n, tuple(round(x, 4) for x in c), len(m.vertices), tuple(round(x, 4) for x in hi - lo))
bpy.data.objects.remove(ojos)
for o in list(bpy.data.objects):
    for a, b in (('eyebrow', 'cejas'), ('eyelash', 'pestanas'), ('shoes', 'zapatos')):
        if a in o.name: o.name = b
# ropa: dobladillo doblado hacia adentro
for n in ROPA:
    o = bpy.data.objects[n]; o.modifiers.clear(); me = o.data; gi = o.vertex_groups['dobladillo'].index; bm = bmesh.new(); bm.from_mesh(me); cap = bm.verts.layers.float_color.new('borde'); dl = bm.verts.layers.deform.active; ri = bm.faces.layers.int['rib'] if 'rib' in bm.faces.layers.int else None
    # plancha: quita el serruchado de la simulación, más fuerte en mangas y cuello
    bz = {i.index for i in o.vertex_groups if 'Arm' in i.name}; fz = {}
    for v in bm.verts: fz[v] = 9 if sum(w for i, w in v[dl].items() if i in bz) > .45 else 1
    if ri:
        for f in bm.faces:
            if f[ri]:
                for v in f.verts: fz[v] = 14
    for paso in range(14):
        nue = {}
        for v in bm.verts:
            if v.is_boundary:
                ve = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
                nue[v] = v.co.lerp(sum(ve, Vector()) / len(ve), .5)
            elif paso < fz[v]: nue[v] = v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), .5)
        for v, c in nue.items(): v.co = c
    bm.normal_update(); eje = Vector((0, 0, 0)); fuera = sum(1 if f.normal.x * f.calc_center_median().x + f.normal.y * f.calc_center_median().y > 0 else -1 for f in bm.faces if abs(f.calc_center_median().x) < .2)
    if n in ROPA[:3] and fuera < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); print('VOLTEADA', n)
    for v in bm.verts: v[cap] = (1, v[dl].get(gi, 0), 1 if ri and any(f[ri] for f in v.link_faces) else 0, 1)
    bm.normal_update(); nor = {v: v.normal.copy() for v in bm.verts}
    for paso, (dentro, sube) in enumerate(((.0028, .0004), (.0008, .012))):
        bo = [e for e in bm.edges if e.is_boundary]; dirs = {}
        for e in bo:
            f = e.link_faces[0]; cc = f.calc_center_median()
            for v in e.verts: dirs[v] = dirs.get(v, Vector()) + (cc - v.co)
        ex = bmesh.ops.extrude_edge_only(bm, edges=bo); 
        pares = {}
        for x in ex['geom']:
            if isinstance(x, bmesh.types.BMEdge): continue
            if isinstance(x, bmesh.types.BMVert): pares[x] = min(dirs, key=lambda q: (q.co - x.co).length_squared) if len(dirs) < 0 else None
        for x in pares:
            q = next((e.other_vert(x) for e in x.link_edges if e.other_vert(x) in dirs), None); nq = nor.get(q, q.normal); dv = dirs[q].normalized()
            x.co += -nq * dentro + (dv if paso == 0 else (dv - nq * dv.dot(nq)).normalized() * (1 if paso == 0 else -1)) * (sube if paso == 0 else -sube * -1 if False else sube) * (1 if paso == 0 else 1); nor[x] = nq; x[cap] = q[cap]
            if paso == 1: x.co = q.co - nq * dentro + dirs0[q0[q]] * sube
        if paso == 0:
            q0 = {}; dirs0 = {}
            for x in pares:
                q = next((e.other_vert(x) for e in x.link_edges if e.other_vert(x) in dirs), None); q0[x] = q; dv = dirs[q].normalized(); nq = nor[q]; dirs0[q] = (dv - nq * dv.dot(nq)).normalized()
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
# sombras de contacto (AO) guardadas en los puntos
esc.render.engine = 'CYCLES'; esc.cycles.device = 'CPU'; esc.cycles.samples = 48; esc.render.bake.target = 'VERTEX_COLORS'; esc.world = esc.world or bpy.data.worlds.new('W'); esc.world.light_settings.distance = .12
esc.render.threads_mode = 'FIXED'; esc.render.threads = 8; todo = [o for o in bpy.data.objects if o.type == 'MESH']; t0 = time.time()
liso = bpy.data.materials.new('ropa')
for n in ROPA + ['gorro']:
    o = bpy.data.objects[n]; o.data.materials.clear(); o.data.materials.append(liso)
    for x in todo: x.hide_render = x is not o and x.name != 'Cuerpo'
    ao = o.data.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = ao
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type='AO')
    bo = o.data.color_attributes.get('borde'); vv = [max(0, min(1, x.color[0])) for x in ao.data]
    # un suavizado corto quita el ruido
    vec = [[] for _ in o.data.vertices]
    for e in o.data.edges: a, b = e.vertices; vec[a].append(b); vec[b].append(a)
    for _ in range(2): vv = [(vv[i] * 2 + sum(vv[j] for j in vec[i])) / (2 + len(vec[i])) for i in range(len(vv))]
    for i, x in enumerate(ao.data): b = bo.data[i].color if bo else (1, 0, 0, 1); x.color = (vv[i], b[1], b[2], 1)
    if bo: o.data.color_attributes.remove(bo)
    print('AO', n, len(o.data.vertices), round(time.time() - t0, 1), 's', round(min(vv), 2), round(sum(vv) / len(vv), 2), flush=True)
for o in todo:
    o.hide_render = False
    if o.name not in ('ojoI', 'ojoD'):
        if o.name != 'gorro' and o.name not in ROPA:
            while o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes[0])
        o.modifiers.new('Rig', 'ARMATURE').object = rig; o.parent = rig
        hu = {x.index for x in o.vertex_groups if x.name in rig.data.bones}
        for x in [x for x in o.vertex_groups if x.name not in rig.data.bones]: o.vertex_groups.remove(x)
for o in lados:
    mw = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = H + 'Head'; bpy.context.view_layer.update(); o.matrix_world = mw
bpy.ops.export_scene.gltf(filepath=SAL, export_format='GLB', export_apply=False, export_skins=True, export_animations=False, export_image_format='NONE', export_vertex_color='ACTIVE', export_yup=True, export_tangents=False, export_influence_nb=4)
print('LISTO', os.path.getsize(SAL) // 1024, 'KB'); bpy.ops.wm.save_as_mainfile(filepath=C + '/junto.blend')

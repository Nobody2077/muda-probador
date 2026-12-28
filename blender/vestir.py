# Corta una prenda sobre el cuerpo y simula la tela mientras la persona baja los brazos.
# Uso: blender -b persona.blend --python blender/vestir.py -- PRENDA SALIDA.blend [subdivisiones]
import functools, builtins
print = functools.partial(builtins.print, flush=True)
import sys, math, bpy, bmesh, time
from mathutils import Vector, Quaternion, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; NOMBRE, SAL = A[0], A[1]; SUB = int(A[2]) if len(A) > 2 else 1
EXTRA = eval('dict(' + (A[3] if len(A) > 3 else '') + ')'); esc = bpy.context.scene; cu = bpy.data.objects['Cuerpo']; rig = bpy.data.objects['Rig']; H = lambda n: 'mixamorig:' + n
HB = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}

# crece = tela de más (hace arrugas) · aire = separación del cuerpo · manga/pierna = hasta dónde llega (0..1 del hueso)
# caja = medio ancho y medio fondo del tubo del torso · tubo = radio de cada pierna arriba y abajo
P = {
 'polera':   dict(z0=.925, manga=('Arm', .88), aire=.028, crece=.035, caja=(.215, .150), tubo_manga=.092, masa=.42, dobla=4.0, cuello=.018),
 'sinmangas':dict(z0=.935, manga=('Arm', .02), aire=.018, crece=.030, caja=(.210, .145), masa=.30, dobla=1.2, cuello=.016),
 'buzo':     dict(z0=.955, manga=('ForeArm', .95), aire=.028, crece=.060, caja=(.220, .155), tubo_manga=.092, masa=.50, dobla=7.0, cuello=.028, puño=.045),
 'recto':    dict(z1=1.070, pierna=('Leg', .97), aire=.016, crece=.04, tubo=(.115, .088), masa=.45, dobla=5.0),
 'ancho':    dict(z1=1.070, pierna=('Leg', .97), aire=.018, crece=.04, tubo=(.125, .128), masa=.40, dobla=2.5),
 'short':    dict(z1=1.070, pierna=('Leg', .02), aire=.018, crece=.03, tubo=(.122, .125), masa=.40, dobla=3.0),
}[NOMBRE]
P.update(EXTRA); arriba = 'z0' in P

def posar():
    """Brazos abajo, casi rectos, y piernas apenas abiertas. Clave 1 = reposo, 40 = pose."""
    d = {}
    for L, s in (('Left', 1), ('Right', -1)):
        d[L + 'Arm'] = (.17 * s, -.01, -1); d[L + 'ForeArm'] = (.10 * s, -.22, -1); d[L + 'Hand'] = (.02 * s, -.24, -1)
        d[L + 'UpLeg'] = (.055 * s, -.015, -1); d[L + 'Leg'] = (.035 * s, .035, -1)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.keyframe_insert('rotation_quaternion', frame=8)
    for n, v in d.items():
        pb = rig.pose.bones[H(n)]; bpy.context.view_layer.update()
        ahora = (pb.tail - pb.head).normalized(); q = ahora.rotation_difference(Vector(v).normalized())
        m = pb.matrix.copy(); cab = m.translation.copy(); pb.matrix = Matrix.Translation(cab) @ q.to_matrix().to_4x4() @ Matrix.Translation(-cab) @ m
        bpy.context.view_layer.update()
    # dedos relajados
    for L in ('Left', 'Right'):
        for f, g in (('Index', 14), ('Middle', 19), ('Ring', 23), ('Pinky', 26)):
            for k in (1, 2, 3):
                pb = rig.pose.bones.get(H(f'{L}Hand{f}{k}'))
                if pb: pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(g))
    for pb in rig.pose.bones: pb.keyframe_insert('rotation_quaternion', frame=46)
posar(); esc.frame_set(1)
for m in cu.modifiers:
    if m.name.startswith('Delete'): m.show_viewport = m.show_render = False

# ---------- patrón: copia de la zona del cuerpo ----------
g = {i.index: i.name for i in cu.vertex_groups}; hb = set(HB)
dep = bpy.context.evaluated_depsgraph_get(); src = cu.data
idx_body = cu.vertex_groups['body'].index
co = [v.co.copy() for v in cu.evaluated_get(dep).data.vertices] if False else None
key = src.shape_keys
base = [Vector() for _ in src.vertices]
if key:
    b0 = key.key_blocks[0].data; base = [k.co.copy() for k in b0]
    for kb in key.key_blocks[1:]:
        if kb.value and not kb.mute:
            for i, k in enumerate(kb.data):
                dv = k.co - b0[i].co
                if dv.length_squared: base[i] += dv * kb.value
else: base = [v.co.copy() for v in src.vertices]
pes = [{g[e.group]: e.weight for e in v.groups if g[e.group] in hb} for v in src.vertices]
esb = [any(e.group == idx_body for e in v.groups) for v in src.vertices]
dom = [max(p, key=p.get).split(':')[1] if p else '' for p in pes]
if arriba: ok = lambda n: n.startswith('Spine') or n in ('Hips', 'Neck', 'LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftUpLeg', 'RightUpLeg', 'LeftHand', 'RightHand')
else: ok = lambda n: n in ('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot')
def activa(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
from mathutils.bvhtree import BVHTree
caras = [tuple(f.vertices) for f in src.polygons if all(esb[i] for i in f.vertices)]
arbol = BVHTree.FromPolygons(base, caras)
ob = bpy.data.objects.new(NOMBRE, bpy.data.meshes.new(NOMBRE)); esc.collection.objects.link(ob)
# 1. volumen: cuerpo inflado + tubos sueltos, fundidos en una cuadrícula pareja
bm = bmesh.new(); mapa = {}
for f in src.polygons:
    if all(esb[i] and (ok(dom[i]) or (arriba and dom[i] in ('LeftLeg', 'RightLeg')) or dom[i] in ('Head',)) for i in f.vertices):
        for i in f.vertices:
            if i not in mapa: mapa[i] = bm.verts.new(base[i])
        bm.faces.new([mapa[i] for i in f.vertices])
bm.normal_update()
for _ in range(6): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update(); nor = {v: v.normal.copy() for v in bm.verts}
for v in bm.verts: v.co += nor[v] * (P['aire'] + .006)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
def tubo(puntos, radios, n=32):
    """Tubo cerrado que pasa por los puntos; radio = (rx, ry)."""
    an = []
    for k, (p, r) in enumerate(zip(puntos, radios)):
        d = (puntos[min(k + 1, len(puntos) - 1)] - puntos[max(k - 1, 0)]).normalized(); u = Vector((0, 1, 0)).cross(d).normalized(); w = d.cross(u)
        an.append([bm.verts.new(p + u * r[0] * math.cos(2 * math.pi * i / n) + w * r[1] * math.sin(2 * math.pi * i / n)) for i in range(n)])
    for a_, b_ in zip(an, an[1:]):
        for i in range(n): bm.faces.new((a_[i], a_[(i + 1) % n], b_[(i + 1) % n], b_[i]))
    bm.faces.new(an[0]); bm.faces.new(an[-1])
if arriba:
    cx, cy = P['caja']; pec = [base[i] for i in range(len(base)) if esb[i] and dom[i].startswith('Spine') and 1.2 < base[i].z < 1.35]; yc = (min(v.y for v in pec) + max(v.y for v in pec)) / 2 + .005
    tubo([Vector((0, yc, z)) for z in (.70, .85, 1.0, 1.15, 1.27, 1.34)], [(cx, cy)] * 4 + [(cx * .93, cy * .95), (cx * .72, cy * .72)])
    if 'tubo_manga' in P:
        for L in ('Left', 'Right'):
            a_, b_ = HB[H(L + 'Arm')]; c_ = HB[H(L + 'ForeArm')][1]; r = P['tubo_manga']; larga = P['manga'][0] == 'ForeArm'
            q_ = [a_.lerp(b_, .12), a_.lerp(b_, .5), b_] + ([b_.lerp(c_, .5), c_, c_ + (c_ - b_) * .2] if larga else [b_ + (b_ - a_) * .2])
            tubo(q_, [(r * .9, r)] + ([(r * .92, r * .92), (r * .82, r * .82), (r * .72, r * .72), (r * .60, r * .60), (r * .6, r * .6)] if larga else [(r, r)] * 3))
else:
    for L, s_ in (('Left', 1), ('Right', -1)):
        a_ = HB[H(L + 'UpLeg')][0]; r_ = HB[H(L + 'Leg')][0]; t_ = HB[H(L + 'Leg')][1]; r0, r1 = P['tubo']; d_ = Vector((.004 * s_, .012, 0))
        tubo([a_ + Vector((-.004 * s_, .012, -.06)), a_.lerp(r_, .5) + d_, r_ + d_, r_.lerp(t_, .5) + d_, t_ + d_, t_ + (t_ - r_) * .15 + d_],
             [(r0 * .94, r0 * 1.05), (r0, r0 * 1.03), (r0 * .5 + r1 * .5,) * 2, (r1, r1), (r1, r1), (r1, r1)])
bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
activa(ob); ob.data.remesh_voxel_size = (.0125 if SUB == 1 else .0095); ob.data.use_remesh_preserve_volume = False; bpy.ops.object.voxel_remesh()
bm = bmesh.new(); bm.from_mesh(ob.data); dl = bm.verts.layers.deform.verify(); rib = bm.faces.layers.int.new('rib')
for _ in range(8): bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
# 2. tijera
def brazo(p, s):
    q_ = [HB[H(s + 'Arm')][0], HB[H(s + 'Arm')][1], HB[H(s + 'ForeArm')][1], HB[H(s + 'ForeArm')][1] + (HB[H(s + 'ForeArm')][1] - HB[H(s + 'ForeArm')][0])]
    m_ = 9
    for a_, b_ in zip(q_, q_[1:]):
        t_ = max(0, min(1, (p - a_).dot(b_ - a_) / (b_ - a_).length_squared)); m_ = min(m_, (p - a_.lerp(b_, t_)).length)
    return m_
def corta(p, n, fuera=lambda c: True):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n, dist=1e-5) if fuera is None else None
    zona = [f for f in bm.faces if fuera(f.calc_center_median())]; geo = set(zona)
    for f in zona: geo.update(f.edges); geo.update(f.verts)
    bmesh.ops.bisect_plane(bm, geom=list(geo), plane_co=p, plane_no=n, dist=.0015)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if fuera(f.calc_center_median()) and (f.calc_center_median() - p).dot(n) > 0], context='FACES')
hue, t = P.get('manga') or P['pierna']
for L, s_ in (('Left', 1), ('Right', -1)):
    a_, b_ = HB[H(L + hue)]; p_ = a_.lerp(b_, t); n_ = (b_ - a_).normalized() if arriba else Vector((0, 0, -1))
    if NOMBRE == 'sinmangas': n_ = Vector((s_, 0, -.12)).normalized(); p_ = p_ + Vector((-.012 * s_, 0, 0)); corta(p_, n_, lambda c: c.x * s_ > .1 and c.z > 1.30)
    elif arriba: corta(p_, n_, lambda c: c.x * s_ > .15 and brazo(c, L) < .16)
    else: corta(p_, n_, lambda c: c.x * s_ > 0)
if arriba:
    corta(HB[H('Neck')][0] + Vector((0, 0, .026)), Vector((0, -.46, 1)).normalized(), lambda c: abs(c.x) < .16 and c.z > 1.48)
    corta(Vector((0, 0, P['z0'])), Vector((0, 0, -1)), lambda c: True)
else: corta(Vector((0, 0, P['z1'])), Vector((0, .05, 1)).normalized(), lambda c: True)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
vistos, islas = set(), []
for v in bm.verts:
    if v in vistos: continue
    pila, isla = [v], []; vistos.add(v)
    while pila:
        x_ = pila.pop(); isla.append(x_)
        for e in x_.link_edges:
            o_ = e.other_vert(x_)
            if o_ not in vistos: vistos.add(o_); pila.append(o_)
    islas.append(isla)
islas.sort(key=len, reverse=True); print('ISLAS', [len(i) for i in islas][:6])
for i in islas[1:]: bmesh.ops.delete(bm, geom=i, context='VERTS')
# 3. cuello, cintura y dobladillos
borde = [e for e in bm.edges if e.is_boundary]
alto = [e for e in borde if min(v.co.z for v in e.verts) > (1.5 if arriba else 1.04) and max(abs(v.co.x) for v in e.verts) < (.135 if arriba else 1)]
otros = {v for e in borde if e not in set(alto) for v in e.verts}
def pegar(v, d):
    q_, n_, *_ = arbol.find_nearest(v.co); v.co = q_ + n_ * d
if arriba:
    va = {v for e in alto for v in e.verts}
    for v in va: z_ = v.co.z; pegar(v, .010)
    ex = bmesh.ops.extrude_edge_only(bm, edges=alto); nv = [x for x in ex['geom'] if isinstance(x, bmesh.types.BMVert)]
    for v in nv: v.co += Vector((0, -.25, 1)).normalized() * P['cuello']; pegar(v, .009)
    for x in ex['geom']:
        if isinstance(x, bmesh.types.BMFace): x[rib] = 1
    fijos = set(nv) | va
else:
    fijos = {v for v in bm.verts if v.co.z > P['z1'] - .030}
    for v in fijos: pegar(v, .007)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
ids = {n: ob.vertex_groups.new(name=n).index for n in HB}; pin = ob.vertex_groups.new(name='fijo').index; dob = ob.vertex_groups.new(name='dobladillo').index
for v in bm.verts:   # pesos: los del cuerpo más cercano
    q_, n_, fi, _ = arbol.find_nearest(v.co); tot = {}
    for i in caras[fi]:
        w_ = 1 / ((base[i] - q_).length + 1e-4)
        for n, w in pes[i].items():
            if arriba and 'Leg' in n: n = H('Hips')
            tot[n] = tot.get(n, 0) + w * w_
    sm = sum(tot.values()) or 1
    for n, w in tot.items(): v[dl][ids[n]] = w / sm
for v in fijos: v[dl][pin] = 1
for v in otros:
    if v.is_valid: v[dl][dob] = 1
fr = set(otros)
for paso in (.9, .5):
    fr = {e.other_vert(v) for v in fr if v.is_valid for e in v.link_edges}
    for v in fr:
        if dob not in v[dl]: v[dl][dob] = paso
bm.to_mesh(ob.data); bm.free(); print('PATRON', len(ob.data.vertices))
m = ob.modifiers.new('Rig', 'ARMATURE'); m.object = rig
# ---------- choque con el cuerpo ----------
usa = ('Spine', 'Neck', 'Hips', 'Shoulder', 'Arm', 'UpLeg', 'LeftHand', 'RightHand') if arriba else ('Spine', 'Hips', 'UpLeg', 'Leg', 'Foot')
bm = bmesh.new(); dl = bm.verts.layers.deform.verify(); mapa = {}; ch = bpy.data.objects.new('Choque', bpy.data.meshes.new('Choque')); esc.collection.objects.link(ch)
idc = {n: ch.vertex_groups.new(name=n).index for n in HB}
for f in src.polygons:
    if all(esb[i] and any(u in dom[i] for u in usa) and not any(x in dom[i] for x in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')) for i in f.vertices):
        vs = []
        for i in f.vertices:
            if i not in mapa:
                v = bm.verts.new(base[i]); mapa[i] = v
                for n, w in pes[i].items(): v[dl][idc[n]] = w
            vs.append(mapa[i])
        bm.faces.new(vs)
if arriba:
    bm.normal_update(); nn = {v: v.normal.copy() for v in bm.verts}
    for i, v in mapa.items():
        if 'Arm' not in dom[i] and 'Hand' not in dom[i]: v.co += nn[v] * .020 * max(0, min(1, (1.16 - v.co.z) / .08))
bm.to_mesh(ch.data); bm.free(); print('CHOQUE', len(ch.data.vertices))
m = ch.modifiers.new('Rig', 'ARMATURE'); m.object = rig
ch.modifiers.new('Choque', 'COLLISION'); ch.collision.thickness_outer = .004; ch.collision.cloth_friction = 8; ch.collision.damping = .6
quietos = [o for o in bpy.data.objects if o.type == 'MESH' and o not in (ob, ch)]
for o in quietos:
    for m in o.modifiers: m.show_viewport = False
t = ob.modifiers.new('Tela', 'CLOTH'); q = t.settings; k = t.collision_settings
q.quality = 7 if NOMBRE == 'polera' else 5; q.mass = P['masa']; q.tension_stiffness = q.compression_stiffness = 18; q.shear_stiffness = 8; q.bending_stiffness = P['dobla']; q.air_damping = 2
q.vertex_group_mass = 'fijo'; q.pin_stiffness = 1; q.shrink_min = -P['crece']; q.shrink_max = -P['crece'] * .8; q.vertex_group_shrink = 'dobladillo'; q.vertex_group_bending = 'dobladillo'; q.bending_stiffness_max = P['dobla'] * 12; q.effector_weights.gravity = 1
k.collision_quality = 2; k.distance_min = .004; k.use_self_collision = P.get('roce', True); k.self_distance_min = .004; k.self_friction = 5; k.impulse_clamp = 30; k.self_impulse_clamp = 8
FIN = 80; t.point_cache.frame_start = 1; t.point_cache.frame_end = FIN; esc.frame_end = FIN
t0 = time.time()
for f in range(1, FIN + 1):
    esc.frame_set(f)
    if f % 4 == 0:
        zz = [v.co.z for v in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices]
        if max(zz) > 1.75 or min(zz) < -.05: print('EXPLOTA en cuadro', f, min(zz), max(zz)); sys.exit(4)
    if f % 10 == 0: print('cuadro', f, round(time.time() - t0, 1), flush=True)
print('SIMULADO', round(time.time() - t0), 's', len(ob.data.vertices))
# ---------- congela ----------
dep = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
ob.modifiers.clear(); ob.data = me; bpy.data.objects.remove(ch)
for o in quietos:
    for m in o.modifiers: m.show_viewport = True
for p in me.polygons: p.use_smooth = True
z = [v.co.z for v in me.vertices]; print('ALTO', min(z), max(z))
bpy.ops.wm.save_as_mainfile(filepath=SAL)

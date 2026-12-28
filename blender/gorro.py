# Teje el gorro sobre la cabeza. Uso: blender -b persona.blend --python blender/gorro.py -- SALIDA.blend
import sys, math, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SAL = sys.argv[sys.argv.index('--') + 1]; cu = bpy.data.objects['Cuerpo']; rig = bpy.data.objects['Rig']
dep = bpy.context.evaluated_depsgraph_get(); me = cu.evaluated_get(dep).to_mesh(); arbol = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
ojo = [cu.matrix_world.inverted() @ (o.matrix_world @ v.co) for o in bpy.data.objects if 'high-poly' in o.name for v in o.data.vertices]
oz = sum(v.z for v in ojo) / len(ojo); oy = min(v.y for v in ojo); top = max(v.co.z for v in me.vertices); c = Vector((0, oy + .105, oz + .035)); print('OJOS', oz, oy, 'ALTO', top)
N, M = 240, 48; ZF, ZB = oz + .050, oz - .012   # altura del borde adelante y atrás
def radio(d):
    h = arbol.ray_cast(c + d * .4, -d); return (h[0] - c).length if h[0] else .1
filas = []
for j in range(M + 1):
    f = []
    for i in range(N):
        a = 2 * math.pi * i / N; ca, sa = math.sin(a), -math.cos(a); zb = (ZF + ZB) / 2 + (ZF - ZB) / 2 * math.cos(a) - c.z
        el0 = math.atan2(zb, .095); el = el0 + (math.pi / 2 - el0) * (j / M); d = Vector((ca * math.cos(el), sa * math.cos(el), math.sin(el))); f.append([d, radio(d), a, el])
    filas.append(f)
R = [[x[1] for x in f] for f in filas]
for _ in range(14):   # suaviza orejas y cráneo
    R = [[(R[max(j - 1, 0)][i] + R[min(j + 1, M)][i] + R[j][i - 1] + R[j][(i + 1) % N] + R[j][i]) / 5 for i in range(N)] for j in range(M + 1)]
bm = bmesh.new(); rejilla = []
VUELTA = 15   # filas que ocupa la vuelta del gorro
for j in range(M + 1):
    f = []
    for i in range(N):
        d, r0, a, el = filas[j][i]; t = j / M; r = max(R[j][i], r0) + .006
        cord = abs(math.sin(a * 40)); sube = max(0, (t - .55) / .45); r += .010 * sube   # la copa queda un poco floja
        if j < VUELTA: s = min(1, j / 2.5, (VUELTA - j) / 2.5); r += .0055 * s + .0022 * cord * s
        else: r += .0016 * cord * (1 - sube ** 3)
        f.append(bm.verts.new(c + d * r + Vector((0, .006 * sube, .004 * sube))))
    rejilla.append(f)
for j in range(M):
    for i in range(N): bm.faces.new((rejilla[j][i], rejilla[j][(i + 1) % N], rejilla[j + 1][(i + 1) % N], rejilla[j + 1][i]))
# borde de abajo metido hacia la cabeza
ab = [bm.verts.new(v.co + (c - v.co).normalized() * .008) for v in rejilla[0]]
for i in range(N): bm.faces.new((ab[i], ab[(i + 1) % N], rejilla[0][(i + 1) % N], rejilla[0][i]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
m = bpy.data.meshes.new('gorro'); bm.to_mesh(m); o = bpy.data.objects.new('gorro', m); bpy.context.scene.collection.objects.link(o)
for p in m.polygons: p.use_smooth = True
o.vertex_groups.new(name='mixamorig:Head').add(range(len(m.vertices)), 1, 'REPLACE'); o.modifiers.new('Rig', 'ARMATURE').object = rig; print('GORRO', len(m.vertices))
bpy.ops.wm.save_as_mainfile(filepath=SAL)

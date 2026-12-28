# Crea a la persona con MPFB (MakeHuman, CC0) y la deja lista para vestirla.
# Uso: blender -b --python blender/persona.py -- SALIDA.blend
import os, sys, math, bpy
from mathutils import Vector
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService
from bl_ext.blender_org.mpfb.services.locationservice import LocationService
SAL = sys.argv[sys.argv.index('--') + 1]
D = LocationService.get_user_data(); r = lambda *p: os.path.join(D, *p)
bpy.ops.wm.read_factory_settings(use_empty=True)
c = HumanService.create_human(macro_detail_dict={
    'gender': 1.0, 'age': .5, 'muscle': .62, 'weight': .42, 'proportions': .8, 'height': .62, 'cupsize': .5, 'firmness': .5,
    'race': {'asian': .42, 'caucasian': .48, 'african': .10}})
c.name = 'Cuerpo'
# rasgos propios: mandíbula marcada, pómulos altos, labios algo más finos
rasgos = {'head-rectangular': .35, 'chin-width-incr': .25, 'chin-bones-incr': .35, 'chin-prominent-incr': .25, 'nose-scale-depth-incr': .3,
          'nose-hump-incr': .3, 'mouth-scale-vert-decr': .15, 'l-cheek-bones-incr': .5, 'r-cheek-bones-incr': .5,
          'l-cheek-volume-decr': .5, 'r-cheek-volume-decr': .5, 'eyebrows-trans-down': .35, 'neck-scale-horiz-incr': .2}
for n, v in rasgos.items():
    f = TargetService.target_full_path(n)
    if f: TargetService.load_target(c, f, weight=v)
    else: print('SIN RASGO', n)
rig = HumanService.add_builtin_rig(c, 'mixamo'); rig.name = 'Rig'
HumanService.set_character_skin(r('skins', 'toigo_light_skin_male_bronze', next(f for f in os.listdir(r('skins', 'toigo_light_skin_male_bronze')) if f.endswith('.mhmat'))), c, skin_type='GAMEENGINE')
for p, t in [(('eyes', 'high-poly', 'high-poly.mhclo'), 'Eyes'), (('eyebrows', 'eyebrow001', 'eyebrow001.mhclo'), 'Eyebrows'),
             (('eyelashes', 'eyelashes01', 'eyelashes01.mhclo'), 'Eyelashes'), (('clothes', 'shoes02', 'shoes02.mhclo'), 'Clothes')]:
    HumanService.add_mhclo_asset(r(*p), c, asset_type=t, subdiv_levels=0, material_type='GAMEENGINE')
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else '', [m.name + ':' + m.type for m in o.modifiers], [m.name for m in o.data.materials] if o.type == 'MESH' else '')
print('HUESOS', [b.name for b in rig.data.bones][:30]); print('GRUPOS', [g.name for g in c.vertex_groups if 'mixamo' not in g.name])
for b in ('Hips', 'Neck', 'Head', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftUpLeg', 'LeftLeg', 'LeftFoot'):
    b = rig.data.bones['mixamorig:' + b]; print(b.name, tuple(round(x, 3) for x in b.head_local), tuple(round(x, 3) for x in b.tail_local))
bpy.ops.wm.save_as_mainfile(filepath=SAL)

# Prepara las texturas de MakeHuman (CC0) para la web. Uso: py herramientas/texturas.py
import os
from PIL import Image, ImageOps, ImageEnhance
D = os.path.expandvars(r'%APPDATA%\Blender Foundation\Blender\4.5\extensions\.user\blender_org\mpfb\data'); S = 'sitio/img/'
def g(f, n, t, q=84): i = f if isinstance(f, Image.Image) else Image.open(D + f); i.thumbnail((t, t), Image.LANCZOS); i.save(S + n, quality=q, method=6); print(n, i.size, i.mode, os.path.getsize(S + n) // 1024, 'KB')
pl = Image.open(D + '/skins/toigo_light_skin_male_bronze/young_lightskinned_male_diffuse_Bronze.png').convert('RGB'); g(ImageEnhance.Contrast(ImageEnhance.Color(pl).enhance(.66)).enhance(1.08), 'piel.webp', 2048, 88)
g('/eyes/materials/brown_eye.png', 'ojo.webp', 512, 90); g('/eyebrows/eyebrow001/eyebrow001.png', 'ceja.webp', 512, 90); g('/eyelashes/eyelashes01/eyelashes01.png', 'pestana.webp', 512, 90)
z = Image.open(D + '/clothes/shoes02/shoes02_diffuse.png').convert('L'); z = ImageOps.autocontrast(z, cutoff=2); g(z.convert('RGB'), 'zapato.webp', 1024)

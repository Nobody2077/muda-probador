# Uso: bash blender/probar.sh PRENDA [detalle 1|2]  → blender/pruebas/PRENDA.png
B=/g/Desarrollo/Herramientas/Blender/blender-4.5.15-windows-x64/blender.exe; cd "$(dirname "$0")/.."; R=$(cygpath -m "$PWD")
$B -b -t 3 $R/blender/persona.blend --python-exit-code 3 --python blender/vestir.py -- $1 $R/blender/pruebas/$1.blend ${2:-1} 2>&1 | grep -v INFO | grep -E 'ISLAS|PATRON|SIMUL|ALTO|cuadro [48]0|Error|line ' | sed "s/^/$1 /"
$B -b $R/blender/pruebas/$1.blend --python-exit-code 3 --python blender/mirar.py -- $R/blender/pruebas/$1 2>&1 | grep -v INFO | grep -E 'Error|line '
py herramientas/hoja.py blender/pruebas/$1.png blender/pruebas/$1_{a,b,c,d}.png

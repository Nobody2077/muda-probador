# Exporta el modelo, prueba en PC y celular y arma dos hojas de capturas en pruebas/
cd "$(dirname "$0")/.."; R=$(cygpath -m "$PWD"); B=/g/Desarrollo/Herramientas/Blender/blender-4.5.15-windows-x64/blender.exe
[ "$1" = web ] || timeout 60 $B -b $R/blender/pruebas/polera.blend --python-exit-code 3 --python blender/exportar.py -- $R/blender/pruebas $R/sitio/modelos/persona.glb 2>&1 | grep -E '^(VOLT|LISTO)|Error|line ' | grep -v INFO
export PLAYWRIGHT=G:/Desarrollo/Proyectos/aula-daemon/node_modules/playwright-core GPU=1
timeout 100 node herramientas/ver.cjs pc 1440 900 pruebas uso & timeout 100 node herramientas/ver.cjs cel 390 844 pruebas uso & wait
cd pruebas; py -c "
from PIL import Image
c=Image.new('RGB',(1680,2100))
for i in range(8): c.paste(Image.open(f'pc-{i}.png').convert('RGB').resize((840,525)),(i%2*840,i//2*525))
c.save('pc.png')
c=Image.new('RGB',(8*300,650))
for i in range(8): c.paste(Image.open(f'cel-{i}.png').convert('RGB').resize((298,645)),(i*300,0))
c.save('cel.png')"

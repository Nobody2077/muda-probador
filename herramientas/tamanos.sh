# Revisa cinco tamaños de pantalla. WEB=direccion prueba la publicada. Resultado: pruebas/web/hoja.png
cd "$(dirname "$0")/.."; mkdir -p pruebas/web; export GPU=1 PLAYWRIGHT=G:/Desarrollo/Proyectos/aula-daemon/node_modules/playwright-core
v(){ timeout 80 node herramientas/ver.cjs $1 $2 $3 pruebas/web $4 | grep -v ANGLE; }
v cel 390 844 uso & v chico 360 640 & v tableta 820 1180 & wait; v acostado 844 390 & v pc 1440 900 uso & wait
cd pruebas/web; py -c "
from PIL import Image
L=['cel-0','cel-1','chico-0','chico-1','tableta-0','tableta-1','acostado-0','acostado-1']; I=[Image.open(n+'.png').convert('RGB') for n in L]; I=[i.resize((round(i.width*(600 if i.height>i.width else 380)/i.height),600 if i.height>i.width else 380)) for i in I]
c=Image.new('RGB',(sum(i.width+8 for i in I[:6]),990),'white');x=0
for i in I[:6]: c.paste(i,(x,0)); x+=i.width+8
x=0
for i in I[6:]: c.paste(i,(x,608)); x+=i.width+8
c.save('hoja.png')"

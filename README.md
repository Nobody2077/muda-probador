# MUDA · Arma tu muda de ropa

**[Ver la demo en vivo →](https://nobody2077.github.io/muda-probador/)**

Probador de ropa de una marca **inventada**. Una persona en 3D se pone lo que eliges: 3 prendas de arriba, 3 de abajo y 6 telas, 54 combinaciones.

![La página en computadora con cinco telas distintas](docs/capturas/pc.jpg)

![La página en celular](docs/capturas/celular.jpg)

## Qué hace
- Te sigue con la mirada, respira y gira al arrastrarla o con «Dar la vuelta».
- Al cambiar de tela, un corte de tijera en zigzag cruza la pantalla.
- «Otra muda» combina al azar.
- «Pedir esta muda» abre WhatsApp con la combinación escrita.
- Se adapta a celular y computadora, y respeta «reducir movimiento».

## Cómo está hecho
HTML, CSS y JavaScript, sin compilar. Three.js, GSAP + ScrollTrigger y Lenis van incluidos.

1. **Persona:** MPFB (MakeHuman para Blender).
2. **Ropa:** un volumen suelto alrededor del cuerpo se corta con planos, y Blender simula la tela mientras la persona baja los brazos. De ahí salen las arrugas.
3. **Web:** una sola tela neutra se tiñe con un shader. El tejido y el dobladillo se dibujan por código.

| Archivo | Para qué |
|---|---|
| `blender/persona.py`, `gorro.py`, `vestir.py` | Persona, gorro y prendas |
| `blender/exportar.py` | Junta todo en `sitio/modelos/persona.glb` |
| `sitio/js/main.js` | Escena, telas, prendas y pedido. Las telas se cambian al principio del archivo |
| `herramientas/ver.cjs` | Pruebas con Playwright |

Para verla en tu computadora: `VER.bat`, o `python -m http.server` dentro de `sitio`.

## Créditos
Cuerpo, piel, ojos y zapatos de la comunidad [MakeHuman](http://www.makehumancommunity.org), licencia CC0. Letra Bricolage Grotesque, licencia OFL.

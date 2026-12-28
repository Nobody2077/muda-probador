import * as THREE from 'three';
import { GLTFLoader } from './vendor/loaders/GLTFLoader.js';
/* ---------- lo que se puede cambiar ---------- */
const WHATSAPP = '59168093701';
const TELAS = [   // boton/sobre = botón de pedir y su texto
  { id: 'adobe',   nombre: 'Adobe',   tela: '#E3280F', pared: '#FFB800', letra: '#FF8F00', tinta: '#3A0B00', gorro: '#1440E0', boton: '#D3210A', sobre: '#FFFFFF' },
  { id: 'quinua',  nombre: 'Quinua',  tela: '#FFAE00', pared: '#5B16C9', letra: '#7F3BF0', tinta: '#FFFFFF', gorro: '#FF2E7E', boton: '#FFB800', sobre: '#2B0066' },
  { id: 'airampo', nombre: 'Airampo', tela: '#D6006C', pared: '#FF5CA3', letra: '#FF3388', tinta: '#33001A', gorro: '#FFB800', boton: '#C40062', sobre: '#FFFFFF' },
  { id: 'totora',  nombre: 'Totora',  tela: '#00873A', pared: '#B4EE1F', letra: '#8AD600', tinta: '#062B12', gorro: '#FF4A12', boton: '#007A34', sobre: '#FFFFFF' },
  { id: 'salar',   nombre: 'Salar',   tela: '#FFFFFF', pared: '#0A5CF0', letra: '#3F8BFF', tinta: '#FFFFFF', gorro: '#FFB800', boton: '#FFFFFF', sobre: '#0A46C4' },
  { id: 'noche',   nombre: 'Noche',   tela: '#1B1F7A', pared: '#FF4A12', letra: '#FF7A3D', tinta: '#240600', gorro: '#FFD23F', boton: '#1B1F7A', sobre: '#FFFFFF' }];
const ARRIBA = [['polera', 'Polera'], ['sinmangas', 'Sin mangas'], ['buzo', 'Buzo']];
const ABAJO = [['recto', 'Recto'], ['ancho', 'Ancho'], ['short', 'Corto']];
/* --------------------------------------------- */
const $ = s => document.querySelector(s), quieto = matchMedia('(prefers-reduced-motion:reduce)').matches;
const estado = { tela: TELAS[0], arriba: 'polera', abajo: 'recto' };
const fila = (d, n, l) => { $(d).innerHTML = l.map(([id, t], i) => `<label><input type="radio" name="${n}" value="${id}"${i ? '' : ' checked'}><span>${t}</span></label>`).join(''); };
fila('#arriba', 'arriba', ARRIBA); fila('#abajo', 'abajo', ABAJO);
$('#telas').innerHTML = TELAS.map((t, i) => `<label title="${t.nombre}"><input type="radio" name="tela" value="${t.id}" aria-label="${t.nombre}"${i ? '' : ' checked'}><span style="--c:${t.tela}"></span></label>`).join('');
function interfaz() {
  const t = estado.tela, r = document.documentElement.style;
  r.setProperty('--pared', t.pared); r.setProperty('--tinta', t.tinta); r.setProperty('--boton', t.boton); r.setProperty('--sobre', t.sobre);
  $('#nombreTela').textContent = t.nombre; $('meta[name=theme-color]').content = t.pared;
}
interfaz();
function pedir(e) {
  e?.preventDefault(); const n = (l, id) => l.find(x => x[0] === id)[1].toLowerCase();
  window.open(`https://wa.me/${WHATSAPP}?text=${encodeURIComponent(`Hola, quiero esta muda: ${n(ARRIBA, estado.arriba)} y pantalón ${n(ABAJO, estado.abajo)}, tela ${estado.tela.nombre}.`)}`, '_blank', 'noopener');
}
$('#taller').addEventListener('submit', pedir); $('#pedidoTop').addEventListener('click', pedir);

/* ---------- escena ---------- */
const lienzo = $('#lienzo'), rend = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, powerPreference: 'high-performance' });
rend.shadowMap.enabled = true; rend.shadowMap.type = THREE.PCFSoftShadowMap; rend.toneMapping = THREE.NoToneMapping;
const esc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, .1, 30), col = c => new THREE.Color(c);
/* entorno: un estudio de tres cajas de luz, hecho por código */
{ const e = new THREE.Scene(), p = (c, i, x, y, z, w, h) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col(c).multiplyScalar(i), side: 2 })); m.position.set(x, y, z); m.lookAt(0, 0, 0); e.add(m); };
  e.background = col('#6a6664'); p('#fff1de', 7, -4, 3, 4, 3, 4); p('#dfeaff', 2.2, 5, 1, 1, 2, 5); p('#ffffff', 3, 0, 6, 0, 5, 3); const g = new THREE.PMREMGenerator(rend); esc.environment = g.fromScene(e, .03).texture; esc.environmentIntensity = .5; }
const sol = new THREE.DirectionalLight('#fff8ee', 3.3); sol.position.set(-2.6, 3.6, 4.2); sol.target.position.set(0, .95, 0); sol.castShadow = true;
sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -1.7, right: 1.7, top: 1.5, bottom: -1.4, near: 1, far: 9 }); sol.shadow.radius = 5; sol.shadow.bias = -.0004; sol.shadow.normalBias = .012; esc.add(sol, sol.target);
const borde = new THREE.DirectionalLight('#dbe6ff', .9); borde.position.set(3, 2.5, -1.5); esc.add(borde);

/* tijera: una diagonal en zigzag cruza la pantalla y deja detrás el color nuevo */
const U = { uT: { value: 1 }, uRes: { value: new THREE.Vector2(1, 1) } };
const TIJERA = `uniform float uT;uniform vec2 uRes;
float tijera(){vec2 p=gl_FragCoord.xy/uRes.y;float a=uRes.x/uRes.y;vec2 d=normalize(vec2(.55,1.));float l=dot(p,d),q=dot(p,vec2(d.y,-d.x));
 float z=abs(fract(q*17.)-.5)*.05;float fin=dot(vec2(a,1.),d)+.06;return l+z-uT*fin;}`;
const tenibles = [];
function tenir(mat, clave, extra) {   // el color va de A a B con la tijera
  const u = { cA: { value: col(TELAS[0][clave]) }, cB: { value: col(TELAS[0][clave]) }, ...extra?.u }; mat.userData.u = u; tenibles.push([u, clave]);
  mat.onBeforeCompile = s => { Object.assign(s.uniforms, U, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRep;varying vec3 vNor0;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRep=position;vNor0=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vRep;varying vec3 vNor0;uniform vec3 cA,cB;${TIJERA}\n${extra?.cab || ''}`)
      .replace('#include <color_fragment>', `float tj=tijera();vec3 tinte=tj<0.?cB:cA;float hilo=uT>0.&&uT<1.?smoothstep(.007,.004,abs(tj+.004)):0.;diffuseColor.rgb*=mix(tinte,min(tinte+.25,vec3(1.)),hilo);\n${extra?.color || ''}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${extra?.normal || ''}`); };
  if (extra?.plano) { const o = mat.onBeforeCompile; mat.onBeforeCompile = (s, r) => { o(s, r); s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `
    vec3 cp=diffuseColor.rgb;float luz=smoothstep(.04,.36,dot(reflectedLight.directDiffuse,vec3(.3333))/max(.001,dot(cp,vec3(.3333))));
    vec3 som=pow(cp,vec3(1.25))*.34;outgoingLight=mix(som,cp,luz);
    #include <opaque_fragment>`); }; }
  mat.customProgramCacheKey = () => 'muda-' + (extra?.id || 'liso'); return mat;
}
/* pared y piso en una sola curva */
{ const pts = []; for (let z = 5; z > -.3; z -= .4) pts.push([z, 0]); for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI / 2; pts.push([-.3 - Math.sin(a) * .5, .5 - Math.cos(a) * .5]); } pts.push([-.8, 7]);
  const g = new THREE.BufferGeometry(), v = [], ix = []; pts.forEach(([z, y]) => v.push(-9, y, z, 9, y, z)); for (let i = 0; i < pts.length - 1; i++) { const a = i * 2; ix.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix); g.computeVertexNormals();
  const m = new THREE.Mesh(g, tenir(new THREE.MeshStandardMaterial({ roughness: 1, side: 2 }), 'pared', { id: 'pared', plano: 1 })); m.receiveShadow = true; esc.add(m); }
/* letras pegadas a la pared */
const letras = [];
document.fonts.load('800 100px Bricolage').then(() => {
  [...'MUDA'].forEach((l, i) => { const c = document.createElement('canvas'), x = c.getContext('2d'); x.font = '800 700px Bricolage'; const w = x.measureText(l).width; c.width = Math.ceil(w) + 20; c.height = 540; x.font = '800 700px Bricolage'; x.fillStyle = '#fff'; x.fillText(l, 10, 515);
    const t = new THREE.CanvasTexture(c); t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(c.width / 540, 1), tenir(new THREE.MeshStandardMaterial({ alphaMap: t, transparent: true, roughness: 1, depthWrite: false }), 'letra', { id: 'letra', plano: 1 }));
    m.receiveShadow = true; m.userData.w = c.width / 540; m.renderOrder = 1; esc.add(m); letras.push(m); }); medir();
});

/* ---------- ropa ---------- */
const TEJIDO = `uniform float uCorte,uLado,uTope;
float trama(vec3 p,vec3 n){vec3 a=abs(n);vec2 q=a.z>a.x&&a.z>a.y?p.xy:(a.x>a.y?p.zy:p.xz);q*=620.;return (sin(q.x)*sin(q.y+3.1416*step(0.,sin(q.x*.5))))*.5+.5;}
vec3 relieve(vec3 n,float h,float f){vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);vec3 r1=cross(dy,n),r2=cross(n,dx);float d=dot(dx,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);return normalize(abs(d)*n-f*g);}`;
function tela(prenda) {
  const u = { uCorte: { value: prenda.abajo ? -1 : -1 }, uLado: { value: 1 }, uTope: { value: 9 } };
  return tenir(new THREE.MeshPhysicalMaterial({ roughness: .72, sheen: .08, sheenRoughness: .5, specularIntensity: .7, side: 2, vertexColors: true }), prenda.clave, { id: prenda.gorro ? 'gorro' : 'tela', u, cab: TEJIDO,
    color: `float zz=abs(fract(atan(vRep.x,vRep.z)*14.)-.5)*.03;if((vRep.y+zz-uCorte)*uLado<0.||vRep.y>uTope)discard;
      float lejos=smoothstep(.0011,.0004,length(fwidth(vRep)));float costura=smoothstep(.09,.05,abs(vCosido-.62))*step(.02,vCosido);
      diffuseColor.rgb*=mix(.45,1.,vSombra)*(1.-.22*costura);${prenda.gorro ? '' : 'float rb=vCuello*(.5+.5*sin(atan(vRep.x,vRep.z-.0)*420.));diffuseColor.rgb*=1.-.16*rb;'}`,
    normal: 'float tr=trama(vRep,vNor0);normal=relieve(normal,tr*lejos,.00022);' });
}
/* el color por punto trae datos: sombra, costura y cuello; no debe pintar */
const datos = m => { const o = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { o(s, r); s.vertexShader = s.vertexShader.replace('vRep=position;', 'vRep=position;transformed-=objectNormal*.022*smoothstep(uTope-.075,uTope-.02,position.y);').replace('#include <color_vertex>', 'vSombra=color.r;vCosido=color.g;vCuello=color.b;').replace('#include <common>', '#include <common>\nuniform float uTope;varying float vSombra,vCosido,vCuello;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vSombra,vCosido,vCuello;'); }; return m; };
const P = {}, H = {}, base = new Map(); let persona, ojos = [];
const tex = (f, srgb = true) => { const t = new THREE.TextureLoader().load('img/' + f); t.flipY = false; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
new GLTFLoader().load('modelos/persona.glb', g => {
  persona = new THREE.Group(); persona.add(g.scene); esc.add(persona);
  const piel = new THREE.MeshPhysicalMaterial({ map: tex('piel.webp'), roughness: .56, sheen: .5, sheenRoughness: .5, sheenColor: col('#5a2a1c'), specularIntensity: .5, color: '#efe2da' });
  const pelo = f => new THREE.MeshStandardMaterial({ map: tex(f), color: '#4a3a32', transparent: true, alphaTest: .12, roughness: .9, side: 2, depthWrite: false });
  g.scene.traverse(o => {
    if (o.isBone) { H[o.name.replace('mixamorig', '').replace(':', '')] = o; }
    if (!o.isMesh) return; o.frustumCulled = false; o.castShadow = o.receiveShadow = true; const n = o.name;
    if (n === 'Cuerpo') o.material = piel;
    else if (n === 'cejas' || n === 'pestanas') { o.material = pelo(n === 'cejas' ? 'ceja.webp' : 'pestana.webp'); o.castShadow = false; }
    else if (n.startsWith('ojo')) { o.material = new THREE.MeshPhysicalMaterial({ map: tex('ojo.webp'), roughness: .12, transparent: true, alphaTest: .05 }); o.castShadow = false; ojos.push(o); }
    else if (n === 'zapatos') o.material = new THREE.MeshStandardMaterial({ map: tex('zapato.webp'), color: '#d9d4cb', roughness: .75 });
    else { const go = n === 'gorro', ab = ABAJO.some(x => x[0] === n); o.material = datos(tela({ clave: go ? 'gorro' : 'tela', gorro: go, abajo: ab })); o.visible = go; o.geometry.computeBoundingBox(); P[n] = o; }
  });
  g.scene.updateMatrixWorld(true);
  for (const b of Object.values(H)) { const q = new THREE.Quaternion(); b.parent.getWorldQuaternion(q); base.set(b, { q: b.quaternion.clone(), p: q, i: q.clone().invert() }); }
  ojos.forEach(o => { const q = new THREE.Quaternion(); o.parent.getWorldQuaternion(q); base.set(o, { q: o.quaternion.clone(), p: q, i: q.clone().invert() }); });
  P[estado.arriba].visible = P[estado.abajo].visible = true; tope(); medir();
  THREE.DefaultLoadingManager.onLoad = () => document.body.classList.add('listo');
}, undefined, e => { console.error(e); $('#carga').textContent = 'No se pudo cargar el modelo. Recarga la página.'; });
const bajo = n => P[n].geometry.boundingBox.min.y;
function tope(otro) { const y = Math.max(bajo(estado.arriba), otro ? bajo(otro) : 0) + .028; ABAJO.forEach(([n]) => P[n].material.userData.u.uTope.value = y); }

/* ---------- cambios ---------- */
const foco = { v: 0, y: 0 }; let anTela, anRopa = {};
function ponerTela(id) {
  const t = TELAS.find(x => x.id === id); if (!t || t === estado.tela) return; estado.tela = t; $(`[name=tela][value=${id}]`).checked = true;
  tenibles.forEach(([u, k]) => { u.cA.value.copy(u.cB.value); u.cB.value.set(t[k]); }); anTela?.kill();
  if (quieto) { U.uT.value = 1; interfaz(); return; }
  U.uT.value = 0; anTela = gsap.to(U.uT, { value: 1, duration: 1.15, ease: 'power2.inOut' }); setTimeout(interfaz, 330);
}
function ponerPrenda(zona, id) {
  const viejo = estado[zona]; if (viejo === id || !P[id]) return; $(`[name=${zona}][value=${id}]`).checked = true; anRopa[zona]?.progress(1); estado[zona] = id;
  const a = P[estado[zona]], b = P[viejo], ua = a.material.userData.u, ub = b.material.userData.u, y1 = zona === 'arriba' ? 1.72 : 1.12, y0 = zona === 'arriba' ? .8 : -.06, c = { y: y1 };
  a.visible = true; ua.uLado.value = 1; ub.uLado.value = -1; a.castShadow = false; if (zona === 'arriba') tope(viejo);
  const pon = () => { ua.uCorte.value = ub.uCorte.value = c.y; if (c.y < (y1 + y0) / 2) { a.castShadow = true; b.castShadow = false; } };
  const fin = () => { b.visible = false; b.castShadow = a.castShadow = true; ua.uCorte.value = ub.uCorte.value = -1; ub.uLado.value = 1; if (zona === 'arriba') tope(); }; pon();
  if (quieto) return fin();
  anRopa[zona] = gsap.to(c, { y: y0, duration: .85, ease: 'power2.inOut', onUpdate: pon, onComplete: fin });
  gsap.timeline({ overwrite: true }).to(foco, { v: 1, y: zona === 'arriba' ? (movil ? .16 : .32) : (movil ? -.1 : -.28), duration: .6, ease: 'power2.out', overwrite: true }).to(foco, { v: 0, y: 0, duration: 1.1, ease: 'power2.inOut' }, '+=.9');
}
$('#taller').addEventListener('change', e => e.target.name === 'tela' ? ponerTela(e.target.value) : ponerPrenda(e.target.name, e.target.value));
const otro = (l, a) => { const r = l.filter(x => x !== a); return r[Math.random() * r.length | 0]; };
$('#azar').addEventListener('click', () => { ponerTela(otro(TELAS.map(t => t.id), estado.tela.id)); ponerPrenda('arriba', otro(ARRIBA.map(x => x[0]), estado.arriba)); setTimeout(() => ponerPrenda('abajo', otro(ABAJO.map(x => x[0]), estado.abajo)), 180); });
/* girar: botón o arrastre con inercia */
const giro = { y: 0, meta: 0 }; let agarre = null;
$('#vuelta').addEventListener('click', () => { giro.meta = Math.round(giro.meta / (Math.PI * 2)) * Math.PI * 2; gsap.to(giro, { meta: giro.meta + Math.PI * 2, duration: quieto ? 0 : 2.6, ease: 'power1.inOut' }); });
lienzo.addEventListener('pointerdown', e => { agarre = { x: e.clientX, g: giro.meta }; lienzo.setPointerCapture(e.pointerId); gsap.killTweensOf(giro); });
lienzo.addEventListener('pointermove', e => { if (agarre) giro.meta = agarre.g + (e.clientX - agarre.x) / innerWidth * (innerWidth < 760 ? 6 : 5); });
['pointerup', 'pointercancel'].forEach(n => lienzo.addEventListener(n, () => { agarre = null; }));
const mira = { x: -.25, y: .05, X: 0, Y: 0 }; let ultimo = -9;
addEventListener('pointermove', e => { if (e.pointerType === 'mouse' || agarre) { mira.x = e.clientX / innerWidth * 2 - 1; mira.y = 1 - e.clientY / innerHeight * 2; ultimo = reloj; } }, { passive: true });

/* ---------- cámara y scroll ---------- */
let e1 = 0, ancho = 1, alto = 1, movil = false; const suave = t => t * t * (3 - 2 * t), mez = (a, b, t) => a + (b - a) * t;
function medir() { ancho = lienzo.clientWidth; alto = lienzo.clientHeight; movil = ancho < alto; const dpr = Math.min(devicePixelRatio, Math.min(ancho, alto) < 760 ? 1.75 : 2); rend.setPixelRatio(dpr); rend.setSize(ancho, alto, false); U.uRes.value.set(ancho * dpr, alto * dpr); cam.aspect = ancho / alto; cam.updateProjectionMatrix(); }
addEventListener('resize', medir); medir(); gsap.registerPlugin(ScrollTrigger);
const lenis = quieto ? null : new Lenis({ lerp: .11 }); if (lenis) { lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0); }
ScrollTrigger.create({ trigger: '.pista', start: 'top top', end: 'bottom bottom', onUpdate: s => { e1 = Math.min(1, s.progress / .8); document.body.dataset.paso = e1 > .55 ? 'cuerpo' : 'cara'; }, onRefresh: s => { e1 = Math.min(1, s.progress / .8); document.body.dataset.paso = e1 > .55 ? 'cuerpo' : 'cara'; } });
const bajar = () => { const y = document.documentElement.scrollHeight - innerHeight; lenis ? lenis.scrollTo(y, { duration: 1.6 }) : scrollTo(0, y); }; $('#empezar').addEventListener('click', bajar);
$('.marca').addEventListener('click', e => { e.preventDefault(); lenis ? lenis.scrollTo(0) : scrollTo(0, 0); });

const qa = new THREE.Quaternion(), eu = new THREE.Euler();
function gira(b, x, y, z) { const r = base.get(b); if (!r) return; qa.setFromEuler(eu.set(x, y, z, 'YXZ')); b.quaternion.copy(r.i).multiply(qa).multiply(r.p).multiply(r.q); }
let reloj = 0, e2 = 0, antes = performance.now();
function cuadro(ahora) {
  const dt = Math.min(.05, (ahora - antes) / 1000); antes = ahora; reloj += dt; const k = 1 - Math.exp(-dt * 7), t = quieto ? 0 : reloj;
  e2 += (e1 - e2) * (quieto ? 1 : 1 - Math.exp(-dt * 9)); const e = suave(e2);
  if (persona) {
    giro.y += (giro.meta - giro.y) * (1 - Math.exp(-dt * 9)); persona.rotation.y = giro.y;
    if (reloj - ultimo > 4) { mira.x = Math.sin(t * .45) * .45; mira.y = Math.sin(t * .31) * .15; }
    let y = mira.x * mez(.75, .9, e) - Math.atan2(Math.sin(giro.y), Math.cos(giro.y)); if (Math.abs(y) > 1.35) y = 0; y = Math.max(-.85, Math.min(.85, y)); const p = -(mira.y - mez(.1, .55, e)) * .32;
    mira.X += (y - mira.X) * k * .7; mira.Y += (p - mira.Y) * k * .7; const r = Math.sin(t * 1.5), s = Math.sin(t * .6);
    gira(H.Spine1, r * .004, mira.X * .05, s * .006); gira(H.Spine2, -r * .008, mira.X * .05, s * .004); gira(H.Neck, mira.Y * .35, mira.X * .33, -s * .008); gira(H.Head, mira.Y * .65, mira.X * .45, mira.X * -.04);
    gira(H.LeftArm, r * .008, 0, .008 + r * .006); gira(H.RightArm, r * .008, 0, -.008 - r * .006); ojos.forEach(o => gira(o, mira.Y * .35, (y - mira.X) * .5 + mira.X * .16, 0));
  }
  /* cara → cuerpo entero */
  const lejos = movil ? 6.7 : 5.35, y0 = movil ? 1.5 : 1.6, y1 = movil ? .60 : .90; cam.position.set(mez(movil ? 0 : -.22, 0, e), mez(y0, y1 + .12, e) + foco.y * e, mez(movil ? 2.35 : 1.95, lejos - foco.v * .9, e)); cam.lookAt(cam.position.x, mez(y0 - .01, y1, e) + foco.y * e, 0);
  const n = letras.length; if (n) { const total = letras.reduce((a, l) => a + l.userData.w, 0) + .06 * 3, vis = 2 * Math.tan(cam.fov * Math.PI / 360) * (lejos + .8) * cam.aspect, h1 = Math.min(1.15, vis * (movil ? .94 : .80) / total); let x = -total * h1 / 2;
    letras.forEach((l, i) => { const w = l.userData.w, fx = x + w * h1 / 2; x += (w + .06) * h1; const q = suave(Math.max(0, Math.min(1, e2 * 1.6 - i * .15))), vis0 = 2 * Math.tan(cam.fov * Math.PI / 360) * ((movil ? 2.35 : 1.95) + .785) * cam.aspect, h0 = Math.min(.56, vis0 * .93 / total), ix = (movil ? 0 : -.22) + (fx / h1) * h0, iy = movil ? 1.86 : 1.76;
      l.scale.setScalar(mez(h0, h1, q)); l.position.set(mez(ix, fx, q), mez(iy, movil ? 1.33 : 1.28, q) + Math.sin(q * Math.PI) * .12, -.785); }); }
  rend.render(esc, cam); requestAnimationFrame(cuadro);
}
requestAnimationFrame(cuadro);
if (location.hostname === '127.0.0.1') window.MUDA = { estado, giro, foco, U, ponerTela, ponerPrenda };

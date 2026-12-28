// Capturas y pruebas con Edge: node herramientas/ver.cjs NOMBRE ANCHO ALTO CARPETA [uso|quieto]   (PLAYWRIGHT = ruta de playwright-core)
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright-core');
const http = require('http'), fs = require('fs'), path = require('path');
const [, , n, w, h, sal, op] = process.argv, raiz = path.join(__dirname, '../sitio'), T = { html: 'text/html', js: 'text/javascript', css: 'text/css', webp: 'image/webp', woff2: 'font/woff2', glb: 'model/gltf-binary' };
const s = http.createServer((q, r) => { const u = q.url.split('?')[0], f = path.join(raiz, u === '/' ? 'index.html' : u); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': T[f.split('.').pop()] || 'text/plain' }); r.end(d || ''); }); });
s.listen(0, '127.0.0.1', async () => {
  const b = await chromium.launch({ channel: 'msedge', args: process.env.GPU ? ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: +w, height: +h }, isMobile: +w < 760, hasTouch: +w < 760, reducedMotion: op === 'quieto' ? 'reduce' : 'no-preference' });
  p.on('console', m => m.type() === 'error' && console.log(n, 'ERROR', m.text().slice(0, 900))); p.on('pageerror', e => console.log(n, 'EXCEPCION', e.message));
  await p.goto(process.env.WEB || `http://127.0.0.1:${s.address().port}/`); await p.waitForSelector('body.listo', { timeout: 30000 }).catch(() => console.log(n, 'NO CARGÓ')); await p.waitForTimeout(1500);
  const f = async k => p.screenshot({ path: `${sal}/${n}-${k}.png` }); await f(0);
  console.log(n, await p.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'), x = g.getExtension('WEBGL_debug_renderer_info'); return g.getParameter(x.UNMASKED_RENDERER_WEBGL); }));
  await p.click('#empezar'); await p.waitForFunction(() => document.body.dataset.paso === 'cuerpo' && scrollY > document.documentElement.scrollHeight - innerHeight - 3, null, { timeout: 15000 }); await p.waitForTimeout(1500); await f(1);
  console.log(n, 'desborde:', await p.evaluate(() => document.documentElement.scrollWidth - innerWidth));
  if (op) {
    await p.click('[name=tela][value=quinua]+span'); await p.waitForTimeout(450); await f(2);
    await p.waitForTimeout(900); await p.click('[name=arriba][value=buzo]+span'); await p.waitForTimeout(420); await f(3);
    await p.click('[name=abajo][value=ancho]+span'); await p.waitForTimeout(3200); await f(4);
    await p.click('[name=arriba][value=sinmangas]+span'); await p.click('[name=abajo][value=short]+span'); await p.click('[name=tela][value=salar]+span'); await p.waitForTimeout(3400); await f(5);
    await p.click('#vuelta'); await p.waitForTimeout(1350); await f(6);
    for (const t of ['airampo', 'totora', 'noche']) { await p.click(`[name=tela][value=${t}]+span`); await p.waitForTimeout(1500); await f(t); }
    await p.click('[name=tela][value=salar]+span'); await p.waitForTimeout(1300);
    await p.evaluate(() => { window.open = u => console.log('ABRE'), window.open = u => { window.__u = u; }; }); await p.click('.pedir'); console.log(n, decodeURIComponent(await p.evaluate(() => window.__u)));
    await p.click('#azar'); await p.waitForTimeout(3300); await f(7);
    console.log(n, 'cuadros por segundo:', await p.evaluate(() => new Promise(r => { let c = 0, t = performance.now(); const g = () => { c++; performance.now() - t < 2000 ? requestAnimationFrame(g) : r(Math.round(c / 2)); }; g(); })));
  }
  await b.close(); s.close();
});

// Prueba la página en Chromium sin pantalla, con clics, toques y teclas reales, y saca capturas.
// Todo es EMULADO: no hay teléfono ni tableta físicos. Solo usa Node y el Chromium del sistema.
//
//   python3 -I -m http.server 8750 --bind 127.0.0.1 --directory lab/l4-corporativo
//   node lab/l4-corporativo/sitio/herramientas/prueba.mjs http://127.0.0.1:8750/sitio/ [carpeta de capturas]
import { spawn } from 'node:child_process';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { gzipSync } from 'node:zlib';

const [base = 'http://127.0.0.1:8750/sitio/', capturas] = process.argv.slice(2);
const leer = async (r) => JSON.parse(await fs.readFile(new URL(`../${r}`, import.meta.url), 'utf8'));
const visibles = (await leer('catalogo.json')).entradas.filter((e) => e.mostrar !== false);
const pausa = (ms) => new Promise((r) => setTimeout(r, ms));

const perfil = await fs.mkdtemp(path.join(os.tmpdir(), 'prueba-chromium-'));
const nav = spawn('/usr/bin/chromium', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${perfil}`, '--no-first-run',
  '--disable-extensions', '--hide-scrollbars', '--mute-audio', '--use-angle=gl', '--enable-gpu', '--ignore-gpu-blocklist', 'about:blank'],
{ stdio: ['ignore', 'ignore', 'pipe'] });

let fallos = 0;
const comprobar = (bien, que, detalle = '') => {
  if (!bien) fallos++;
  console.log(`${bien ? 'ok   ' : 'FALLA'} ${que}${!bien && detalle ? ` → ${detalle}` : ''}`);
};

try {
  const wsUrl = await new Promise((ok, mal) => {
    let r = '';
    const t = setTimeout(() => mal(new Error('Chromium no arrancó')), 30000);
    nav.stderr.on('data', (d) => { r += d; const m = /DevTools listening on (ws:\/\/\S+)/.exec(r); if (m) { clearTimeout(t); ok(m[1]); } });
  });
  const ws = new WebSocket(wsUrl);
  await new Promise((ok) => ws.addEventListener('open', ok, { once: true }));
  let id = 0, sesion;
  const pendientes = new Map();
  const errores = [];
  const peticiones = new Map();
  const enviar = (method, params = {}, sessionId = sesion) => new Promise((ok, mal) => {
    const n = ++id;
    pendientes.set(n, { ok, mal });
    ws.send(JSON.stringify({ id: n, method, params, ...(sessionId ? { sessionId } : {}) }));
  });
  ws.addEventListener('message', (e) => {
    const m = JSON.parse(e.data);
    if (m.id !== undefined) {
      const p = pendientes.get(m.id);
      pendientes.delete(m.id);
      if (m.error) p?.mal(new Error(m.error.message)); else p?.ok(m.result);
      return;
    }
    const p = m.params;
    if (m.method === 'Runtime.exceptionThrown') errores.push(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text);
    else if (m.method === 'Runtime.consoleAPICalled' && (p.type === 'error' || p.type === 'warning')) errores.push(p.args.map((a) => a.value ?? a.description).join(' '));
    else if (m.method === 'Network.requestWillBeSent') peticiones.set(p.requestId, { url: p.request.url, bytes: 0 });
    else if (m.method === 'Network.responseReceived' && p.response.status >= 400) errores.push(`HTTP ${p.response.status} ${p.response.url}`);
    else if (m.method === 'Network.loadingFinished' && peticiones.has(p.requestId)) peticiones.get(p.requestId).bytes = p.encodedDataLength;
  });
  const { targetId } = await enviar('Target.createTarget', { url: 'about:blank' }, null);
  ({ sessionId: sesion } = await enviar('Target.attachToTarget', { targetId, flatten: true }, null));
  await enviar('Page.enable');
  await enviar('Runtime.enable');
  await enviar('Network.enable');
  await enviar('Network.setCacheDisabled', { cacheDisabled: true });

  const evaluar = async (expresion) => {
    const r = await enviar('Runtime.evaluate', { expression: expresion, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  const esperar = async (expresion, ms = 20000) => {
    const fin = Date.now() + ms;
    while (Date.now() < fin) {
      if (await evaluar(`Boolean(${expresion})`).catch(() => false)) return true;
      await pausa(150);
    }
    return false;
  };
  const estado = () => evaluar('window.__estado()');
  const enMomento = (i) => esperar(`window.__estado && Math.abs(window.__estado().s - ${i}) < 0.02`);

  async function pantalla(ancho, alto, tactil, dpr = 1) {
    await enviar('Emulation.setDeviceMetricsOverride', { width: ancho, height: alto, deviceScaleFactor: dpr, mobile: tactil });
    await enviar('Emulation.setTouchEmulationEnabled', { enabled: tactil });
  }
  async function abrir(ruta) {
    await enviar('Page.navigate', { url: 'about:blank' });
    await pausa(200);
    await enviar('Page.navigate', { url: base + ruta });
    if (!(await esperar('window.__estado'))) throw new Error(`La página no terminó de cargar: ${ruta}`);
    await pausa(900);
  }
  /** Centro de un elemento; en un mundo, un punto sobre el lugar y no sobre su nombre. */
  const punto = (selector, altura = 0.5) => evaluar(`(() => {
    const e = document.querySelector(${JSON.stringify(selector)});
    const r = e.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height * ${altura};
    return { x, y, libre: e.contains(document.elementFromPoint(x, y)) };
  })()`);
  async function clic(selector, altura) {
    const p = await punto(selector, altura);
    for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) {
      await enviar('Input.dispatchMouseEvent', { type, x: p.x, y: p.y, button: type === 'mouseMoved' ? 'none' : 'left', clickCount: 1 });
    }
    await pausa(250);
    return p;
  }
  async function toque(selector, altura) {
    const p = await punto(selector, altura);
    await enviar('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: p.x, y: p.y }] });
    await pausa(60);
    await enviar('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await pausa(350);
    return p;
  }
  const TECLAS = { Tab: 9, Enter: 13, Escape: 27, ArrowLeft: 37, ArrowRight: 39 };
  async function tecla(key) {
    const comun = { key, code: key, windowsVirtualKeyCode: TECLAS[key] };
    await enviar('Input.dispatchKeyEvent', { type: 'keyDown', ...comun, ...(key === 'Enter' ? { text: '\r' } : {}) });
    await enviar('Input.dispatchKeyEvent', { type: 'keyUp', ...comun });
    await pausa(120);
  }
  const activo = () => evaluar(`(() => { const e = document.activeElement; return { mundo: e?.dataset?.id ?? null, id: e?.id ?? '', texto: (e?.textContent ?? '').trim() }; })()`);
  const ficha = () => evaluar(`(() => {
    const f = document.getElementById('ficha'), a = f.querySelector('.conocer');
    return { abierta: !f.hidden, nombre: f.querySelector('h3').textContent, estado: f.querySelector('.estado').textContent,
             clase: f.querySelector('.clase').textContent, accion: a.textContent, href: a.getAttribute('href') };
  })()`);

  // ---------- primera carga ----------
  await pantalla(1440, 900, false);
  peticiones.clear();
  await abrir('');
  await pausa(2500);
  const primera = [...peticiones.values()].filter((p) => p.url.startsWith('http'));
  let crudo = 0, comprimido = 0;
  for (const p of primera) {
    crudo += p.bytes;
    if (/\.(js|json|css|html)$|\/$/.test(new URL(p.url).pathname)) {
      comprimido += gzipSync(Buffer.from(await (await fetch(p.url)).arrayBuffer())).length;
    } else comprimido += p.bytes;
  }
  console.log(`\nPRIMERA CARGA medida (escritorio 1440×900, sin caché): ${primera.length} peticiones · ${(crudo / 1e6).toFixed(2)} MB sin comprimir · ${(comprimido / 1e6).toFixed(2)} MB si el servidor usa gzip`);
  for (const p of primera.sort((a, b) => b.bytes - a.bytes).slice(0, 5)) console.log(`      ${(p.bytes / 1000).toFixed(0).padStart(5)} KB  ${p.url.replace(base, '')}`);
  comprobar(primera.every((p) => new URL(p.url).host === new URL(base).host), 'ninguna petición sale a otro servidor');
  comprobar(await evaluar(`document.querySelector('meta[name=robots]').content === 'noindex'`), 'lleva noindex');
  const e0 = await estado();
  comprobar(e0.gl && e0.entradas === visibles.length, `se dibujan las ${visibles.length} entradas visibles del catálogo`, JSON.stringify(e0));

  // ---------- salto entre momentos ----------
  console.log('\nSalto entre momentos (clic)');
  for (const [hash, i] of [['ecosistema', 2], ['proposito', 3], ['descubrir', 0], ['filosofia', 1], ['proposito', 3], ['ecosistema', 2]]) {
    await clic(`#momentos a[href="#${hash}"]`);
    const llego = await enMomento(i);
    comprobar(llego && (await evaluar('location.hash')) === `#${hash}`, `clic en «${hash}» lleva al momento ${i}`, JSON.stringify(await estado()));
  }

  // ---------- clic en un mundo ----------
  console.log('\nClic en un mundo');
  await pausa(1200);
  const conEnlace = visibles.find((e) => e.url);
  const sinEnlace = visibles.find((e) => !e.url);
  const p1 = await clic(`.mundo[data-id="${conEnlace.id}"]`, 0.35);
  let f = await ficha();
  comprobar(p1.libre, 'el mundo no está tapado por otra cosa');
  comprobar(f.abierta && f.nombre === conEnlace.nombre && (await estado()).elegido === conEnlace.id, `se enfoca ${conEnlace.nombre}`, JSON.stringify(f));
  comprobar(f.accion === `Conocer ${conEnlace.nombre}` && f.href.replace(/\/$/, '') === conEnlace.url.replace(/\/$/, ''), 'con URL: «Conocer…» va a su dirección', f.href);
  comprobar(Boolean(f.estado) && Boolean(f.clase), 'la ficha dice qué es y en qué estado está', `${f.clase} · ${f.estado}`);
  await pausa(1500);
  await clic('#ficha .despues');
  comprobar((await ficha()).nombre !== conEnlace.nombre, 'la flecha pasa al siguiente sin cerrar');
  await clic('#ficha .cerrar');
  comprobar(!(await ficha()).abierta, '«Ver todos» cierra la ficha');
  await pausa(1800);
  await clic(`.mundo[data-id="${sinEnlace.id}"]`, 0.35);
  f = await ficha();
  comprobar(f.accion === `Preguntar por ${sinEnlace.nombre}` && f.href.startsWith('https://wa.me/') && f.href.endsWith(encodeURIComponent(sinEnlace.nombre)),
    'sin URL: no hay botón «Conocer»; se pregunta por WhatsApp', `${f.accion} ${f.href}`);
  await tecla('Escape');
  comprobar(!(await ficha()).abierta, 'Escape cierra la ficha');

  // ---------- teclado ----------
  console.log('\nTeclado');
  await abrir('');
  let pasos = 0;
  while (pasos < 30 && !(await activo()).mundo) { await tecla('Tab'); pasos++; }
  const primero = (await activo()).mundo;
  comprobar(Boolean(primero), `con Tab desde el inicio se llega a un mundo (${pasos} pulsaciones)`);
  comprobar(await enMomento(2), 'al enfocarlo la cámara va sola al ecosistema', JSON.stringify(await estado()));
  await tecla('Enter');
  comprobar((await estado()).elegido === primero && (await activo()).id === 'ficha-nombre', 'Enter abre su ficha y el foco entra en ella', JSON.stringify(await activo()));
  await tecla('ArrowRight');
  comprobar((await estado()).elegido === visibles.filter((e) => e.tipo !== 'capacidad')[1].id, 'flecha derecha: siguiente');
  await tecla('ArrowLeft');
  await tecla('Escape');
  comprobar((await estado()).elegido === null && (await activo()).mundo === primero, 'Escape cierra y devuelve el foco al mundo', JSON.stringify(await activo()));
  await tecla('ArrowRight');
  comprobar((await activo()).mundo !== primero, 'las flechas recorren los mundos');

  // ---------- rueda y enlace directo ----------
  console.log('\nRueda y enlace directo');
  await abrir(`#ecosistema/${conEnlace.id}`);
  comprobar((await estado()).elegido === conEnlace.id && (await enMomento(2)), 'un enlace directo abre ese producto');
  await pausa(500);
  for (let i = 0; i < 6; i++) { await enviar('Input.dispatchMouseEvent', { type: 'mouseWheel', x: 1200, y: 450, deltaX: 0, deltaY: 500 }); await pausa(120); }
  comprobar(await esperar('window.__estado().s > 2.6 && window.__estado().elegido === null'), 'al seguir de largo con la rueda la ficha se cierra sola', JSON.stringify(await estado()));

  // ---------- toque ----------
  console.log('\nToque (teléfono emulado 390×844)');
  await pantalla(390, 844, true, 2);
  await abrir('#ecosistema');
  await pausa(800);
  const t1 = await toque(`.mundo[data-id="${visibles[1].id}"]`, 0.35);
  comprobar(t1.libre && (await estado()).elegido === visibles[1].id, `tocar un mundo lo enfoca (${visibles[1].nombre})`, JSON.stringify(await estado()));
  await pausa(900);
  await toque('#ficha .cerrar');
  comprobar((await estado()).elegido === null, 'tocar «Ver todos» vuelve');
  await toque('#momentos a[href="#proposito"]');
  comprobar(await enMomento(3), 'tocar «Contacto» salta al final');

  // ---------- cualquier cantidad de entradas ----------
  const medirMundos = () => evaluar(`(() => {
    const cajas = [...document.querySelectorAll('.rotulo-mundo')].map((e) => ({ n: e.textContent, r: e.getBoundingClientRect() }));
    const fuera = cajas.filter(({ r }) => r.left < -1 || r.right > innerWidth + 1 || r.top < 0 || r.bottom > innerHeight + 1).map((c) => c.n);
    const encima = [];
    cajas.forEach((a, i) => cajas.slice(i + 1).forEach((b) => {
      if (a.r.left < b.r.right - 1 && b.r.left < a.r.right - 1 && a.r.top < b.r.bottom - 1 && b.r.top < a.r.bottom - 1) encima.push(a.n + ' / ' + b.n);
    }));
    const sinEstado = cajas.filter((_, i) => !document.querySelectorAll('.rotulo-mundo')[i].querySelector('.estado')).map((c) => c.n);
    return { total: cajas.length, fuera, encima, sinEstado };
  })()`);
  console.log('\nDisposición en tres pantallas emuladas, catálogo real y catálogo de prueba de 9');
  for (const [nombre, ancho, alto, tactil] of [['escritorio', 1440, 900, false], ['tableta', 820, 1180, true], ['teléfono', 390, 844, true]]) {
    await pantalla(ancho, alto, tactil, tactil ? 2 : 1);
    for (const [ruta, n] of [['#ecosistema', visibles.length], ['?catalogo=9#ecosistema', 9]]) {
      await abrir(ruta);
      await pausa(1200);
      const m = await medirMundos();
      comprobar(m.total === n && !m.fuera.length && !m.encima.length && !m.sinEstado.length,
        `${nombre} ${ancho}×${alto}: ${n} mundos, todos dentro, con estado y sin nombres encimados`, JSON.stringify(m));
    }
  }
  await pantalla(1440, 900, false);
  await abrir('?catalogo=9#ecosistema/p1');
  comprobar((await ficha()).href === 'https://example.com/uno', 'catálogo de prueba: la entrada con URL comprobada enlaza');
  await abrir('?catalogo=9#ecosistema/p3');
  comprobar((await ficha()).accion === 'Preguntar por Prueba 3', 'catálogo de prueba: una URL sin comprobar no se enlaza');

  // ---------- varios ----------
  console.log('\nVarios');
  await abrir('?descripcion=a');
  comprobar(await evaluar(`[...document.querySelectorAll('[data-descripcion]')].filter((p) => !p.hidden).map((p) => p.dataset.descripcion).join() === 'a'`), '?descripcion=a muestra la del fundador');
  await abrir('?medir=1');
  comprobar(await esperar(`!document.getElementById('medidor').hidden && /cuadros\\/s/.test(document.getElementById('medidor').textContent)`), '?medir=1 muestra el medidor');
  comprobar(!errores.length, 'sin errores ni avisos de consola', [...new Set(errores)].slice(0, 6).join(' | '));

  // ---------- capturas ----------
  if (capturas) {
    await fs.mkdir(capturas, { recursive: true });
    for (const [nombre, ancho, alto, tactil, dpr] of [['escritorio', 1440, 900, false, 1], ['tableta', 820, 1180, true, 1.5], ['telefono', 390, 844, true, 2]]) {
      await pantalla(ancho, alto, tactil, dpr);
      for (const [momento, ruta] of [['1-inicio', ''], ['2-como-pensamos', '#filosofia'], ['3-productos', '#ecosistema'], ['4-producto-elegido', '#ecosistema/gastro'], ['5-contacto', '#proposito']]) {
        await abrir(ruta);
        await pausa(3800);
        await evaluar(`(() => { const p = document.createElement('p'); p.textContent = 'EMULADO ${ancho}×${alto}';
          p.style.cssText = 'position:fixed;left:50%;bottom:2px;transform:translateX(-50%);z-index:9;font:600 10px system-ui;color:#fff;background:#000a;padding:2px 8px;border-radius:6px;white-space:nowrap';
          document.body.append(p); })()`);
        const { data } = await enviar('Page.captureScreenshot', { format: 'jpeg', quality: 86 });
        await fs.writeFile(path.join(capturas, `${nombre}-${ancho}x${alto}-emulado-${momento}.jpg`), Buffer.from(data, 'base64'));
      }
    }
    console.log(`\nCapturas emuladas en ${capturas}`);
  }

  // ---------- sin WebGL ----------
  console.log('\nSin WebGL (simulado)');
  await enviar('Page.addScriptToEvaluateOnNewDocument', { source: `const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, ...r) { return /webgl/.test(t) ? null : g.call(this, t, ...r); };` });
  await pantalla(390, 844, true, 2);
  await abrir('#ecosistema');
  await toque(`.mundo[data-id="${visibles[0].id}"]`);
  const s = await estado();
  comprobar(!s.gl && s.entradas === visibles.length && s.elegido === visibles[0].id, 'la lista y la ficha funcionan igual', JSON.stringify(s));

  console.log(`\n${fallos ? `${fallos} comprobaciones FALLAN` : 'Todas las comprobaciones pasan'}`);
  ws.close();
} finally {
  nav.kill('SIGKILL');
  await pausa(500);
  await fs.rm(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  process.exitCode = fallos ? 1 : 0;
}

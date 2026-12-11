// Prueba la página en Chromium sin pantalla, con clics, toques, rueda y teclas reales, y saca capturas.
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
const ORDEN = { producto: 0, capacidad: 1, plataforma: 2, experimental: 3 };
const visibles = (await leer('catalogo.json')).entradas.filter((e) => e.mostrar !== false).sort((a, b) => ORDEN[a.tipo] - ORDEN[b.tipo]);
const conEnlace = visibles.find((e) => e.url && e.url_comprobada);
const sinEnlace = visibles.find((e) => !(e.url && e.url_comprobada));
const pausa = (ms) => new Promise((r) => setTimeout(r, ms));

const perfil = await fs.mkdtemp(path.join(os.tmpdir(), 'prueba-chromium-'));
const nav = spawn('/usr/bin/chromium', ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${perfil}`, '--no-first-run',
  '--disable-extensions', '--hide-scrollbars', '--mute-audio', '--use-angle=gl', '--enable-gpu', '--ignore-gpu-blocklist', 'about:blank'],
{ stdio: ['ignore', 'ignore', 'pipe'] });

let fallos = 0;
let total = 0;
const comprobar = (bien, que, detalle = '') => {
  total++;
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
  const esperar = async (expresion, ms = 15000) => {
    const fin = Date.now() + ms;
    while (Date.now() < fin) {
      if (await evaluar(`Boolean(${expresion})`).catch(() => false)) return true;
      await pausa(150);
    }
    return false;
  };
  const estado = () => evaluar('window.__estado()');
  const verEstado = async () => JSON.stringify(await estado());
  /** La cámara descansa en el ancla i. */
  const enMomento = (i) => esperar(`window.__estado && window.__estado().enReposo && Math.abs(window.__estado().s - ${i}) < 0.002`);
  const elegido = async () => (await estado()).elegido;

  async function pantalla(ancho, alto, tactil, dpr = 1) {
    await enviar('Emulation.setDeviceMetricsOverride', { width: ancho, height: alto, deviceScaleFactor: dpr, mobile: tactil });
    await enviar('Emulation.setTouchEmulationEnabled', { enabled: tactil });
  }
  async function abrir(ruta, espera = 1600) {
    await enviar('Page.navigate', { url: 'about:blank' });
    await pausa(200);
    await enviar('Page.navigate', { url: base + ruta });
    if (!(await esperar('window.__estado', 30000))) throw new Error(`La página no terminó de cargar: ${ruta}`);
    await pausa(espera);
  }
  /** Centro de un elemento; en un lugar, un punto sobre la cúpula y no sobre su nombre. */
  const punto = (selector, altura = 0.5) => evaluar(`(() => {
    const e = document.querySelector(${JSON.stringify(selector)});
    const r = e.getBoundingClientRect();
    const x = r.left + r.width / 2, y = r.top + r.height * ${altura};
    return { x, y, libre: e.contains(document.elementFromPoint(x, y)) };
  })()`);
  async function clicEn(x, y) {
    for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) {
      await enviar('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' ? 'none' : 'left', clickCount: 1 });
    }
    await pausa(300);
  }
  async function clic(selector, altura) {
    const p = await punto(selector, altura);
    await clicEn(p.x, p.y);
    return p;
  }
  async function toqueEn(x, y) {
    await enviar('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
    await pausa(60);
    await enviar('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await pausa(400);
  }
  async function toque(selector, altura) {
    const p = await punto(selector, altura);
    await toqueEn(p.x, p.y);
    return p;
  }
  async function deslizar([x0, y0], [x1, y1], ms = 300) {
    await enviar('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: x0, y: y0 }] });
    for (let i = 1; i <= 10; i++) {
      await pausa(ms / 10);
      await enviar('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x0 + (x1 - x0) * i / 10, y: y0 + (y1 - y0) * i / 10 }] });
    }
    await enviar('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await pausa(300);
  }
  async function rueda(pasos, x, y, cada = 40) {
    for (const deltaY of pasos) {
      await enviar('Input.dispatchMouseEvent', { type: 'mouseWheel', x, y, deltaX: 0, deltaY });
      await pausa(cada);
    }
  }
  const TECLAS = { Tab: 9, Enter: 13, Escape: 27, PageDown: 34, ArrowLeft: 37, ArrowUp: 38, ArrowRight: 39, ArrowDown: 40 };
  async function tecla(key) {
    const comun = { key, code: key, windowsVirtualKeyCode: TECLAS[key] };
    await enviar('Input.dispatchKeyEvent', { type: 'keyDown', ...comun, ...(key === 'Enter' ? { text: '\r' } : {}) });
    await enviar('Input.dispatchKeyEvent', { type: 'keyUp', ...comun });
    await pausa(150);
  }
  async function tabHasta(selector, maximo = 20) {
    for (let i = 1; i <= maximo; i++) {
      await tecla('Tab');
      if (await evaluar(`Boolean(document.activeElement?.matches(${JSON.stringify(selector)}))`)) return i;
    }
    return 0;
  }
  const activo = () => evaluar(`(() => { const e = document.activeElement; return { lugar: e?.classList?.contains('lugar') ? e.dataset.id : null, id: e?.id ?? '', texto: (e?.textContent ?? '').trim() }; })()`);
  const ficha = () => evaluar(`(() => {
    const f = document.getElementById('ficha'), a = f.querySelector('.conocer');
    return { abierta: !f.hidden, nombre: f.querySelector('#ficha-nombre').textContent, estado: f.querySelector('.estado').textContent,
             clase: f.querySelector('.clase').textContent, accion: a.textContent, href: a.getAttribute('href'), sinPagina: !f.querySelector('.sin-pagina').hidden };
  })()`);
  const lugar = (e) => `.lugar[data-id="${e.id}"]`;

  // ---------- primera carga ----------
  await pantalla(1440, 900, false);
  peticiones.clear();
  await abrir('', 4000);
  const primera = [...peticiones.values()].filter((p) => p.url.startsWith('http'));
  const sumar = async (lista) => {
    let crudo = 0, comprimido = 0;
    for (const p of lista) {
      crudo += p.bytes;
      if (/\.(js|json|css|html|svg)$|\/$/.test(new URL(p.url).pathname)) {
        comprimido += gzipSync(Buffer.from(await (await fetch(p.url)).arrayBuffer())).length;
      } else comprimido += p.bytes;
    }
    return `${lista.length} peticiones · ${(crudo / 1e6).toFixed(2)} MB sin comprimir · ${(comprimido / 1e6).toFixed(2)} MB si el servidor usa gzip`;
  };
  // lo pedido antes de que la portada estuviera a la vista (la página deja una marca)
  const antesDeVerse = new Set(await evaluar(`(() => { const t = performance.getEntriesByName('a-la-vista')[0].startTime;
    return [location.href, ...performance.getEntriesByType('resource').filter((r) => r.startTime < t).map((r) => r.name)]; })()`));
  console.log('Carga medida (escritorio 1440×900, sin caché)');
  console.log(`  hasta ver la portada: ${await sumar(primera.filter((p) => antesDeVerse.has(p.url)))}`);
  console.log(`  con todo lo que se trae por adelantado: ${await sumar(primera)}`);
  for (const p of [...primera].sort((a, b) => b.bytes - a.bytes).slice(0, 6)) console.log(`      ${(p.bytes / 1000).toFixed(0).padStart(5)} KB  ${p.url.replace(base, '')}`);
  comprobar(primera.every((p) => new URL(p.url).host === new URL(base).host), 'ninguna petición sale a otro servidor');
  comprobar(await evaluar(`document.querySelector('meta[name=robots]').content === 'noindex'`), 'lleva noindex');
  const e0 = await estado();
  comprobar(e0.gl && e0.entradas === visibles.length, `se dibujan las ${visibles.length} entradas visibles del catálogo`, JSON.stringify(e0));
  comprobar(await evaluar(`getComputedStyle(document.documentElement).scrollSnapType === 'none' && document.scrollingElement.scrollHeight <= innerHeight + 1`), 'sin scroll-snap ni scroll de página');

  // ---------- la cámara ----------
  console.log('\nCámara: un gesto, un viaje');
  await rueda([60, 100, 130, 110, 90, 70, 50, 35, 22, 14, 8, 4], 900, 400, 25);
  comprobar(await enMomento(1), 'un gesto largo de trackpad avanza un solo momento y se queda en el ancla', await verEstado());
  await pausa(600);
  await rueda([100], 900, 400);
  comprobar(await enMomento(2), 'el siguiente gesto llega al ecosistema', await verEstado());
  await pausa(900);
  await rueda([100, 100], 1200, 300, 90);
  await pausa(1600);
  comprobar(await enMomento(2), 'en el ecosistema, un roce de rueda (dos muescas) no saca de ahí', await verEstado());
  await rueda([100, 100, 100], 1200, 300, 90);
  comprobar(await enMomento(3), 'un gesto claro (tres muescas) sí', await verEstado());

  console.log('\nSalto directo (menú)');
  for (const [selector, i, hash] of [['.menu a[href="#ecosistema"]', 2, '#ecosistema'], ['.marca', 0, '#descubrir'], ['.menu a[href="#proposito"]', 3, '#proposito'], ['.menu a[href="#filosofia"]', 1, '#filosofia'], ['.menu a[href="#ecosistema"]', 2, '#ecosistema']]) {
    await clic(selector);
    comprobar((await enMomento(i)) && (await evaluar('location.hash')) === hash, `clic en ${hash} lleva al momento ${i}`, await verEstado());
  }

  // ---------- clic en un lugar ----------
  console.log('\nClic en una cúpula');
  await pausa(900);
  const p1 = await clic(lugar(conEnlace), 0.35);
  let f = await ficha();
  comprobar(p1.libre, 'la cúpula no está tapada por otra cosa');
  comprobar(f.abierta && f.nombre === conEnlace.nombre && (await elegido()) === conEnlace.id, `se abre ${conEnlace.nombre}`, JSON.stringify(f));
  comprobar(f.accion === `Conocer ${conEnlace.nombre}` && !f.sinPagina && f.href.replace(/\/$/, '') === conEnlace.url.replace(/\/$/, ''), 'con URL comprobada: «Conocer…» va a su dirección', f.href);
  comprobar(Boolean(f.estado) && Boolean(f.clase), 'la ficha dice qué es y en qué estado está', `${f.clase} · ${f.estado}`);
  await pausa(1200);
  await clic('#ficha .vecinos [data-paso="1"]');
  comprobar((await ficha()).nombre === visibles[(visibles.indexOf(conEnlace) + 1) % visibles.length].nombre, '«siguiente» pasa de uno a otro sin cerrar');
  await pausa(500);
  await evaluar('history.back()');
  await pausa(500);
  comprobar(!(await ficha()).abierta && (await enMomento(2)), 'Atrás del navegador cierra la ficha y deja en el ecosistema', await verEstado());
  comprobar(Boolean((await activo()).lugar), 'y el foco vuelve a la cúpula', JSON.stringify(await activo()));
  await pausa(1400);
  await clic(lugar(sinEnlace), 0.35);
  f = await ficha();
  comprobar(f.sinPagina && f.accion === `Preguntar por ${sinEnlace.nombre}` && f.href.startsWith('https://wa.me/') && f.href.endsWith(encodeURIComponent(sinEnlace.nombre)),
    `sin página propia (${sinEnlace.nombre}): se dice y se pregunta por WhatsApp; no hay botón «Conocer»`, `${f.accion} ${f.href}`);
  await pausa(900);
  await clic('#ficha .volver');
  await pausa(500);
  comprobar((await elegido()) === null, '«Todo el ecosistema» cierra la ficha', await verEstado());
  await pausa(1200);
  await clic(lugar(conEnlace), 0.35);
  await pausa(1200);
  await clicEn(1100, 260);
  await pausa(500);
  comprobar((await elegido()) === null, 'clic sobre la imagen abierta también vuelve');
  await pausa(1200);
  await clic(lugar(conEnlace), 0.35);
  await pausa(1200);
  await rueda([100, 100, 100], 1100, 260, 90);
  await pausa(900);
  comprobar((await elegido()) === null && (await enMomento(2)), 'con un lugar abierto, un gesto claro lo cierra sin salir del ecosistema', await verEstado());
  await pausa(1200);
  await clic(lugar(conEnlace), 0.35);
  await clic('.menu a[href="#proposito"]');
  comprobar((await elegido()) === null && (await enMomento(3)), 'desde un lugar abierto, el menú lleva a otro momento', await verEstado());

  // ---------- botón Productos ----------
  console.log('\nBotón «Productos»');
  await abrir('');
  await clic('#b-productos');
  const panel = await evaluar(`(() => { const p = document.getElementById('productos'); const li = [...p.querySelectorAll('li')];
    return { abierto: !p.hidden, filas: li.length, conEstado: li.filter((x) => x.querySelector('.estado')).length, paginas: p.querySelectorAll('a.ir').length }; })()`);
  comprobar(panel.abierto && panel.filas === visibles.length && panel.conEstado === visibles.length, 'está en el inicio y lista todo con su estado', JSON.stringify(panel));
  comprobar(panel.paginas === visibles.filter((e) => e.url && e.url_comprobada).length, '«Ir a la página» solo donde hay página comprobada', JSON.stringify(panel));
  await tecla('Escape');
  comprobar(await evaluar(`document.getElementById('productos').hidden && document.activeElement.id === 'b-productos'`), 'Escape lo cierra y devuelve el foco al botón');
  await clic('#b-productos');
  await clic(`#productos a.ver[href="#ecosistema/${sinEnlace.id}"]`);
  comprobar((await elegido()) === sinEnlace.id && (await enMomento(2)), '«Ver» lleva la cámara al ecosistema y abre ese lugar', await verEstado());
  await evaluar('history.back()');
  await pausa(600);
  comprobar((await elegido()) === null && (await enMomento(2)), 'Atrás: queda en el ecosistema', await verEstado());
  await evaluar('history.back()');
  comprobar(await enMomento(0), 'Atrás otra vez: vuelve al inicio, de donde se vino', await verEstado());

  // ---------- teclado ----------
  console.log('\nTeclado');
  await abrir('');
  comprobar(Boolean(await tabHasta('.menu a[href="#ecosistema"]')), 'con Tab se llega al menú');
  await tecla('Enter');
  comprobar((await enMomento(2)) && (await activo()).id === 't-ecosistema', 'Enter viaja al ecosistema y el foco va a su título', JSON.stringify(await activo()));
  await pausa(600);
  comprobar(Boolean(await tabHasta('.lugar', 4)), 'el siguiente Tab entra en las cúpulas');
  const primero = (await activo()).lugar;
  await pausa(300);
  comprobar(await evaluar(`Number(getComputedStyle(document.activeElement.querySelector('.frase-corta')).opacity) > 0.8`), 'la cúpula con foco enseña su frase');
  await tecla('ArrowUp');
  const arriba = (await activo()).lugar;
  comprobar(Boolean(arriba) && arriba !== primero && (await enMomento(2)), 'las flechas van a la cúpula que está en esa dirección, sin mover la cámara', `${primero} → ${arriba}`);
  await tecla('Enter');
  await pausa(200);
  comprobar((await elegido()) === arriba && (await activo()).id === 'ficha-nombre', 'Enter la abre y el foco entra en la ficha', JSON.stringify(await activo()));
  await tecla('ArrowRight');
  comprobar((await elegido()) === visibles[(visibles.findIndex((e) => e.id === arriba) + 1) % visibles.length].id, 'flecha derecha: siguiente');
  await tecla('Escape');
  await pausa(500);
  comprobar((await elegido()) === null && Boolean((await activo()).lugar), 'Escape cierra y el foco vuelve a una cúpula', JSON.stringify(await activo()));
  await tecla('PageDown');
  comprobar(await enMomento(3), 'Av Pág sale del ecosistema', await verEstado());

  console.log('\nEnlace directo');
  await abrir(`#ecosistema/${conEnlace.id}`);
  comprobar((await elegido()) === conEnlace.id && (await enMomento(2)), 'abre ese lugar');

  // ---------- toque ----------
  console.log('\nToque (teléfono emulado 390×844)');
  await pantalla(390, 844, true, 2);
  await abrir('#ecosistema', 2200);
  const t1 = await toque(lugar(visibles[1]), 0.35);
  comprobar(t1.libre && (await elegido()) === visibles[1].id, `tocar una cúpula la abre (${visibles[1].nombre})`, await verEstado());
  await pausa(900);
  await toque('#ficha .volver');
  await pausa(400);
  comprobar((await elegido()) === null, 'tocar «Todo el ecosistema» vuelve');
  await pausa(1300);
  await deslizar([196, 600], [196, 505]);
  await pausa(1500);
  comprobar(await enMomento(2), 'un deslizamiento corto no saca del ecosistema', await verEstado());
  await deslizar([196, 700], [196, 340]);
  comprobar(await enMomento(3), 'uno claro sí', await verEstado());
  await pausa(300);
  await deslizar([196, 380], [196, 600], 250);
  comprobar(await enMomento(2), 'fuera del ecosistema basta un deslizamiento normal para cambiar de momento', await verEstado());
  await toque('.barra a[href="#proposito"]');
  comprobar(await enMomento(3), 'la barra de abajo salta a «Contacto»', await verEstado());
  await toque('.barra a[href="#descubrir"]');
  comprobar(await enMomento(0), 'y a «Inicio»', await verEstado());

  // ---------- cualquier cantidad de entradas ----------
  const medirLugares = () => evaluar(`(() => {
    const todos = [...document.querySelectorAll('.lugar')];
    const vistos = todos.filter((a) => Number(a.style.opacity) > 0.5);
    const cajas = vistos.flatMap((a) => [a.querySelector('.nombre'), a.querySelector('.datos')].map((e) => ({ de: a.dataset.id, r: e.getBoundingClientRect() })));
    const barra = document.querySelector('.barra').offsetHeight;
    const choca = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
    const fuera = cajas.filter(({ r }) => r.left < -1 || r.right > innerWidth + 1 || r.top < 0 || r.bottom > innerHeight - barra + 1).map((c) => c.de);
    const encima = [];
    cajas.forEach((a, i) => cajas.slice(i + 1).forEach((b) => { if (a.de !== b.de && choca(a.r, b.r)) encima.push(a.de + '/' + b.de); }));
    const fijos = [...document.querySelectorAll('header a, header button, #ecosistema h2, #paginas:not([hidden]) button')].map((e) => e.getBoundingClientRect()).filter((r) => r.width);
    const tapa = cajas.filter((c) => fijos.some((r) => choca(c.r, r))).map((c) => c.de);
    const sinEstado = vistos.filter((a) => !a.querySelector('.estado')).map((a) => a.dataset.id);
    return { total: todos.length, vistos: vistos.length, fuera, encima, tapa, sinEstado };
  })()`);
  const limpio = (m) => !m.fuera.length && !m.encima.length && !m.tapa.length && !m.sinEstado.length;
  console.log('\nCualquier cantidad de entradas (8 reales, 9 y 24 de prueba; pantallas emuladas)');
  for (const [nombre, ancho, alto, tactil] of [['escritorio', 1440, 900, false], ['tableta', 820, 1180, true], ['teléfono', 390, 844, true], ['teléfono acostado', 844, 390, true]]) {
    await pantalla(ancho, alto, tactil, tactil ? 2 : 1);
    for (const [ruta, n] of [['#ecosistema', visibles.length], ['?catalogo=9#ecosistema', 9], ['?catalogo=24#ecosistema', 24]]) {
      await abrir(ruta, 1500);
      let e = await estado();
      let m = await medirLugares();
      let vistos = m.vistos;
      let bien = m.total === n && limpio(m);
      let detalle = JSON.stringify(m);
      for (let p = 1; p < e.paginas; p++) {
        await (tactil ? toque : clic)('#paginas [data-paso="1"]');
        await pausa(1100);
        m = await medirLugares();
        vistos += m.vistos;
        if (!limpio(m)) { bien = false; detalle = `página ${p + 1}: ${JSON.stringify(m)}`; }
      }
      comprobar(bien && vistos === n, `${nombre} ${ancho}×${alto}: ${n} entradas en ${e.paginas} página(s), todas visibles, con estado y sin encimarse`, `${vistos}/${n} ${detalle}`);
    }
  }
  for (const [nombre, ancho, alto] of [['teléfono', 390, 844], ['teléfono acostado', 844, 390]]) {
    await pantalla(ancho, alto, true, 2);
    await abrir(`#ecosistema/${sinEnlace.id}`);
    const caja = await evaluar(`(() => { const f = document.getElementById('ficha'), r = f.getBoundingClientRect();
      return { sobra: f.scrollHeight - f.clientHeight, arriba: r.top, abajo: r.bottom, alto: innerHeight }; })()`);
    comprobar(caja.sobra <= 1 && caja.arriba >= 0 && caja.abajo <= caja.alto + 1, `${nombre}: la ficha más larga cabe entera`, JSON.stringify(caja));
  }
  await pantalla(390, 844, true, 2);
  await abrir('?catalogo=24#ecosistema', 1500);
  await deslizar([330, 520], [60, 530], 220);
  await pausa(900);
  comprobar((await estado()).pagina === 1 && (await elegido()) === null && (await enMomento(2)), 'deslizar de lado pasa de página sin abrir nada ni mover la cámara', await verEstado());
  await pantalla(1440, 900, false);
  await abrir('?catalogo=24#ecosistema');
  await evaluar(`document.querySelector('.lugar[data-id="q23"]').focus()`);
  await pausa(900);
  comprobar((await estado()).pagina > 0, 'al llevar el foco a una de otra página, la página cambia sola', await verEstado());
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
  console.log(`      medidor en esta máquina, sin pantalla (no es un aparato real): ${await evaluar(`document.getElementById('medidor').textContent`)}`);
  await enviar('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
  await abrir('');
  await clic('.menu a[href="#ecosistema"]');
  const quieto = await estado();
  comprobar(quieto.enReposo && quieto.s === 2, 'con «reducir movimiento» no hay viaje: cambia de golpe', JSON.stringify(quieto));
  await enviar('Emulation.setEmulatedMedia', { features: [] });
  comprobar(!errores.length, 'sin errores ni avisos de consola', [...new Set(errores)].slice(0, 6).join(' | '));

  // ---------- capturas ----------
  if (capturas) {
    await fs.mkdir(capturas, { recursive: true });
    const foto = async (nombre, ancho, alto) => {
      await evaluar(`(() => { document.getElementById('rotulo-prueba')?.remove(); const p = document.createElement('p'); p.id = 'rotulo-prueba'; p.textContent = 'EMULADO ${ancho}×${alto}';
        p.style.cssText = 'position:fixed;left:50%;top:2px;transform:translateX(-50%);z-index:9;font:600 10px system-ui;color:#fff;background:#000a;padding:2px 8px;border-radius:6px;white-space:nowrap';
        document.body.append(p); })()`);
      const { data } = await enviar('Page.captureScreenshot', { format: 'jpeg', quality: 86 });
      await fs.writeFile(path.join(capturas, `${nombre}.jpg`), Buffer.from(data, 'base64'));
    };
    for (const [aparato, ancho, alto, tactil, dpr] of [['escritorio', 1440, 900, false, 1], ['tableta', 820, 1180, true, 1.5], ['telefono', 390, 844, true, 2]]) {
      await pantalla(ancho, alto, tactil, dpr);
      const nombre = (m) => `${aparato}-${ancho}x${alto}-emulado-${m}`;
      for (const [m, ruta] of [['1-inicio', ''], ['2-como-pensamos', '#filosofia'], ['3-ecosistema', '#ecosistema'], ['4-lugar-con-mundo', '#ecosistema/gastro'], ['5-lugar-sin-mundo', '#ecosistema/citas'], ['7-contacto', '#proposito']]) {
        await abrir(ruta, 4500);
        await foto(nombre(m), ancho, alto);
      }
      await abrir('#ecosistema', 3000);
      await (tactil ? toque : clic)('#b-productos');
      await pausa(600);
      await foto(nombre('6-boton-productos'), ancho, alto);
    }
    await pantalla(1440, 900, false);
    await abrir('?catalogo=9#ecosistema', 3500);
    await foto('escritorio-1440x900-emulado-catalogo-de-prueba-9', 1440, 900);
    await abrir('?catalogo=24#ecosistema', 3500);
    await foto('escritorio-1440x900-emulado-catalogo-de-prueba-24', 1440, 900);
    // a mitad de los viajes: que nunca quede la pantalla vacía
    await abrir('#filosofia', 3500);
    await clic('.menu a[href="#ecosistema"]');
    await pausa(500);
    await foto('viaje-hacia-el-ecosistema-a', 1440, 900);
    await pausa(300);
    await foto('viaje-hacia-el-ecosistema-b', 1440, 900);
    await enMomento(2);
    await pausa(300);
    await clic('.menu a[href="#proposito"]');
    await pausa(300);
    await foto('viaje-hacia-contacto', 1440, 900);
    await abrir('#ecosistema', 3000);
    await clic(lugar(conEnlace), 0.35);
    await foto('abriendose-un-lugar', 1440, 900);
    console.log(`\nCapturas emuladas en ${capturas}`);
  }

  // ---------- sin WebGL ----------
  console.log('\nSin WebGL (simulado)');
  const antes = errores.length;
  await enviar('Page.addScriptToEvaluateOnNewDocument', { source: `const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, ...r) { return /webgl/.test(t) ? null : g.call(this, t, ...r); };` });
  await pantalla(390, 844, true, 2);
  await abrir('#ecosistema');
  await evaluar(`document.querySelector('${lugar(visibles[0])}').scrollIntoView({ block: 'center' })`);
  await pausa(300);
  await toque(lugar(visibles[0]));
  const s = await estado();
  comprobar(!s.gl && s.entradas === visibles.length && s.elegido === visibles[0].id, 'la lista y la ficha funcionan igual', JSON.stringify(s));
  comprobar(await evaluar('document.scrollingElement.scrollHeight > innerHeight * 2'), 'y la página vuelve a tener scroll normal');
  errores.length = antes; // el aviso de que no hay WebGL es el esperado

  console.log(`\n${fallos ? `${fallos} de ${total} comprobaciones FALLAN` : `Todas las comprobaciones pasan (${total})`}`);
  ws.close();
} finally {
  nav.kill('SIGKILL');
  await pausa(500);
  await fs.rm(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  process.exitCode = fallos ? 1 : 0;
}

#!/usr/bin/env node
// Captura genérica de prototipos web locales (Three.js u otros) en Chromium sin pantalla.
// Node 22, sin dependencias: servidor estático en 127.0.0.1, /usr/bin/chromium y el protocolo
// de depuración por el WebSocket global de Node. Derivado de lab/l1-colibri/visor/medir.mjs (ES-0021).
//
//   node capturar.mjs --raiz <dir> --pagina <ruta[?parametros]> --salida <dir> [opciones]
//
// Contrato opcional con la página:
//   window.__listo === true   la página está lista para capturar (se espera hasta 20 s)
//   window.__irA(p)           lleva la página al paso p (0…1); puede devolver una promesa
//   window.__medidas          objeto JSON libre que se copia al informe (con --medir)
//
// Qué escribe: solo PNG y JSON en --salida, que debe estar DENTRO de --raiz (si no, código 2).
// Además crea un perfil temporal del navegador en el directorio temporal del sistema
// (capturar-chromium-*), a propósito fuera del repositorio para que nunca se versione; se borra
// al terminar, también si falla o llega una señal.
//
// IMPORTANTE: nada de lo que mide este guion es un equipo real ni un móvil real.

import { spawn } from 'node:child_process';
import { createReadStream } from 'node:fs';
import fs from 'node:fs/promises';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';

const CHROMIUM = '/usr/bin/chromium';
// --con-pantalla: Google Chrome con ventana visible en la sesión gráfica de este equipo (perfil temporal).
const CHROME_CON_PANTALLA = '/usr/bin/google-chrome';
const TOPE_LISTO_MS = 20000;
const MEDICION_MS = 3000;
const NOTA_EQUIPO = 'Nada de lo que mide este guion es un equipo real ni un móvil real';

const PERFILES = {
  escritorio: { ancho: 1440, alto: 900, dpr: 1, movil: false, cpu: 1, descripcion: 'Escritorio 1440×900, relación de píxeles 1, sin ralentizar' },
  movil: { ancho: 390, alto: 844, dpr: 3, movil: true, cpu: 4, descripcion: 'Móvil EMULADO 390×844, relación de píxeles 3, táctil, CPU ralentizada ×4' },
};
const TIPOS = {
  '.html': 'text/html; charset=utf-8', '.htm': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
  '.map': 'application/json; charset=utf-8', '.txt': 'text/plain; charset=utf-8', '.svg': 'image/svg+xml',
  '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream', '.wasm': 'application/wasm',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif',
  '.gif': 'image/gif', '.ico': 'image/x-icon', '.ktx2': 'image/ktx2', '.hdr': 'image/vnd.radiance', '.exr': 'image/x-exr',
  '.woff': 'font/woff', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf',
  '.mp4': 'video/mp4', '.webm': 'video/webm', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav',
  '.glsl': 'text/plain; charset=utf-8', '.vert': 'text/plain; charset=utf-8', '.frag': 'text/plain; charset=utf-8',
};

// ───────────────────────────── argumentos ─────────────────────────────

const args = process.argv.slice(2);
const tiene = (nombre) => args.includes(`--${nombre}`);
const valor = (nombre, defecto) => {
  const i = args.indexOf(`--${nombre}`);
  return i >= 0 && args[i + 1] !== undefined && !args[i + 1].startsWith('--') ? args[i + 1] : defecto;
};
const lista = (nombre, defecto) => valor(nombre, defecto).split(',').map((s) => s.trim()).filter(Boolean);

const USO = `Uso: node capturar.mjs --raiz <dir> --pagina <ruta> --salida <dir> [opciones]

Obligatorias:
  --raiz dir               carpeta que se sirve (solo en 127.0.0.1, puerto libre)
  --pagina ruta            ruta relativa a la raíz; puede llevar ?parametros
  --salida dir             carpeta donde se escriben los PNG y el JSON

Opciones:
  --perfiles escritorio,movil   (por defecto: escritorio,movil)
  --pasos 0,0.25,0.5,0.75,1     pasos p entre 0 y 1 (por defecto: 0,0.25,0.5,0.75,1)
  --espera-ms 1500              espera tras cada paso antes de capturar
  --etiqueta texto              prefijo de los archivos de salida (letras, cifras, . _ -)
  --gpu                         Chromium sin pantalla con la GPU física (sigue sin ser «equipo real»)
  --medir                       mide 3 s por paso con requestAnimationFrame y lee window.__medidas
  --movimiento-reducido         emula prefers-reduced-motion: reduce
  --chromium-arg=--bandera      bandera extra para Chromium (repetible)
  --con-pantalla                Google Chrome con ventana visible en este equipo (única categoría «equipo real», y solo el perfil escritorio)
  --sin-sandbox                 lanza Chromium con --no-sandbox
  --help, -h                    muestra esta ayuda y sale

La página puede definir window.__listo (true cuando está lista), window.__irA(p) (ir al paso p;
si no existe se desplaza con scrollTo) y window.__medidas (objeto JSON libre).

Salida: [etiqueta-]perfil-pNNN.png por captura y [etiqueta-]capturas.json.
Código de salida: 0 bien · 1 errores de consola, excepciones o peticiones externas · 2 uso incorrecto.

${NOTA_EQUIPO}.`;

const CON_VALOR = ['raiz', 'pagina', 'salida', 'perfiles', 'pasos', 'espera-ms', 'etiqueta'];
const SIN_VALOR = ['con-pantalla', 'gpu', 'medir', 'movimiento-reducido', 'sin-sandbox', 'help'];

/** Una opción desconocida o sin su valor es un error: nunca se lanza una captura por un despiste. */
function validarArgumentos() {
  const errores = [];
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === '-h' || a.startsWith('--chromium-arg=')) continue;
    const nombre = a.startsWith('--') ? a.slice(2) : null;
    if (nombre && SIN_VALOR.includes(nombre)) continue;
    if (nombre && CON_VALOR.includes(nombre)) {
      if (args[i + 1] === undefined || args[i + 1].startsWith('--')) errores.push(`--${nombre} necesita un valor`);
      else i++;
      continue;
    }
    errores.push(`opción desconocida: ${a}`);
  }
  if (errores.length) return errores;
  for (const obligatoria of ['raiz', 'pagina', 'salida']) if (!valor(obligatoria)) errores.push(`falta --${obligatoria}`);
  for (const p of lista('perfiles', 'escritorio,movil')) if (!PERFILES[p]) errores.push(`perfil desconocido: ${p} (válidos: ${Object.keys(PERFILES).join(', ')})`);
  if (!lista('perfiles', 'escritorio,movil').length) errores.push('--perfiles está vacío');
  const pasos = lista('pasos', '0,0.25,0.5,0.75,1');
  if (!pasos.length) errores.push('--pasos está vacío');
  for (const p of pasos) if (!/^\d*\.?\d+$/.test(p) || Number(p) < 0 || Number(p) > 1) errores.push(`paso no válido: ${p} (número entre 0 y 1)`);
  if (!/^\d+$/.test(valor('espera-ms', '1500'))) errores.push(`--espera-ms no válido: ${valor('espera-ms')}`);
  if (!/^[\w.-]*$/.test(valor('etiqueta', ''))) errores.push(`--etiqueta solo admite letras, cifras, punto, guion y guion bajo: ${valor('etiqueta')}`);
  const pagina = valor('pagina', '');
  if (/^[a-z][a-z0-9+.-]*:/i.test(pagina) || pagina.startsWith('//')) errores.push(`--pagina debe ser una ruta relativa a la raíz, no una URL: ${pagina}`);
  return errores;
}

const pausa = (ms) => new Promise((r) => setTimeout(r, ms));
const redondear = (x, cifras = 2) => Math.round(x * 10 ** cifras) / 10 ** cifras;

// ───────────────────────────── servidor ─────────────────────────────

async function levantarServidor(raiz) {
  // Se compara siempre la ruta REAL (enlaces simbólicos resueltos) con la carpeta real servida:
  // un enlace dentro de la carpeta que apunte fuera se rechaza igual que un «..».
  const raizReal = await fs.realpath(raiz);
  const servidor = http.createServer(async (pet, res) => {
    try {
      if (pet.method !== 'GET' && pet.method !== 'HEAD') { res.writeHead(405).end(); return; }
      let ruta = decodeURIComponent(new URL(pet.url, 'http://127.0.0.1').pathname);
      if (ruta.endsWith('/')) ruta += 'index.html';
      const pedido = path.join(raiz, ruta);
      if (!pedido.startsWith(raiz + path.sep)) { res.writeHead(403, { 'Content-Type': 'text/plain' }).end('fuera de la carpeta'); return; }
      const fichero = await fs.realpath(pedido).catch(() => null);
      if (!fichero) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('no encontrado'); return; }
      if (!fichero.startsWith(raizReal + path.sep)) { res.writeHead(403, { 'Content-Type': 'text/plain' }).end('fuera de la carpeta'); return; }
      const info = await fs.stat(fichero).catch(() => null);
      if (!info?.isFile()) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('no encontrado'); return; }
      res.writeHead(200, {
        'Content-Type': TIPOS[path.extname(fichero).toLowerCase()] ?? 'application/octet-stream',
        'Content-Length': info.size,
        'Cache-Control': 'no-store',
      });
      if (pet.method === 'HEAD') { res.end(); return; }
      createReadStream(fichero).pipe(res);
    } catch (error) {
      if (!res.headersSent) res.writeHead(error instanceof URIError ? 400 : 500);
      res.end(String(error));
    }
  });
  return new Promise((resolver, rechazar) => {
    servidor.once('error', rechazar);
    servidor.listen(0, '127.0.0.1', () => resolver({
      origen: `http://127.0.0.1:${servidor.address().port}`,
      cerrar: () => new Promise((r) => { servidor.closeAllConnections?.(); servidor.close(() => r()); }),
    }));
  });
}

// ───────────────────────────── Chromium y protocolo ─────────────────────────────

class Protocolo {
  constructor(url) {
    this.ws = new WebSocket(url);
    this.id = 0;
    this.pendientes = new Map();
    this.oyentes = new Set();
    this.ws.addEventListener('message', (e) => {
      const m = JSON.parse(e.data);
      if (m.id !== undefined) {
        const p = this.pendientes.get(m.id);
        if (!p) return;
        this.pendientes.delete(m.id);
        if (m.error) p.rechazar(new Error(`${p.metodo}: ${m.error.message}`)); else p.resolver(m.result);
      } else {
        for (const o of this.oyentes) o(m);
      }
    });
    // Si el navegador muere, nadie se queda esperando una respuesta que no llegará.
    this.ws.addEventListener('close', () => {
      for (const p of this.pendientes.values()) p.rechazar(new Error(`${p.metodo}: se cerró la conexión con Chromium`));
      this.pendientes.clear();
    });
  }

  abierto() {
    return new Promise((resolver, rechazar) => {
      this.ws.addEventListener('open', () => resolver(), { once: true });
      this.ws.addEventListener('error', () => rechazar(new Error('no se pudo abrir el WebSocket de depuración')), { once: true });
    });
  }

  enviar(metodo, params = {}, sessionId) {
    const id = ++this.id;
    return new Promise((resolver, rechazar) => {
      if (this.ws.readyState !== WebSocket.OPEN) { rechazar(new Error(`${metodo}: sin conexión con Chromium`)); return; }
      this.pendientes.set(id, { resolver, rechazar, metodo });
      this.ws.send(JSON.stringify({ id, method: metodo, params, ...(sessionId ? { sessionId } : {}) }));
    });
  }
}

/** Limpiezas pendientes: también se ejecutan si llega SIGINT o SIGTERM a mitad de una captura. */
const limpiezas = new Set();

async function lanzarChromium() {
  const perfil = await fs.mkdtemp(path.join(os.tmpdir(), 'capturar-chromium-'));
  const argumentos = [
    ...(tiene('con-pantalla') ? ['--window-size=1500,1000', '--window-position=40,40'] : ['--headless=new']), '--remote-debugging-port=0', `--user-data-dir=${perfil}`,
    '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync',
    '--disable-background-networking', '--disable-component-update', '--disable-default-apps',
    '--no-pings', '--mute-audio', '--hide-scrollbars',
    // Solo se resuelve 127.0.0.1: el navegador no puede salir a la red.
    '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1',
    ...(tiene('sin-sandbox') ? ['--no-sandbox'] : []),
    // --gpu: el Chromium sin pantalla usa la GPU física del equipo en vez de SwiftShader.
    ...(tiene('gpu') ? ['--use-angle=gl', '--enable-gpu', '--ignore-gpu-blocklist'] : []),
    ...args.filter((a) => a.startsWith('--chromium-arg=')).map((a) => a.slice('--chromium-arg='.length)),
    'about:blank',
  ];
  const proceso = spawn(tiene('con-pantalla') ? CHROME_CON_PANTALLA : CHROMIUM, argumentos, { stdio: ['ignore', 'ignore', 'pipe'] });
  const salio = new Promise((r) => {
    proceso.once('exit', r);
    proceso.once('error', r); // el binario no existe o no se pudo lanzar
  });
  const terminado = () => proceso.exitCode !== null || proceso.signalCode !== null || proceso.pid === undefined;
  let cdp = null;
  let cierre = null;
  // Limpieza única, válida en cualquier punto: cierre amable si hay conexión, SIGKILL si no basta,
  // esperar SIEMPRE a que el proceso haya salido y solo entonces borrar el perfil temporal.
  const cerrar = () => (cierre ??= (async () => {
    if (!terminado()) {
      if (cdp?.ws.readyState === WebSocket.OPEN) {
        cdp.enviar('Browser.close').catch(() => {});
        await Promise.race([salio, pausa(5000)]);
      }
      if (!terminado()) proceso.kill('SIGKILL');
      await Promise.race([salio, pausa(10000)]);
    }
    try { cdp?.ws.close(); } catch { /* ya cerrado */ }
    await fs.rm(perfil, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
    limpiezas.delete(cerrar);
  })());
  limpiezas.add(cerrar);
  try {
    let registro = '';
    const url = await new Promise((resolver, rechazar) => {
      const tope = setTimeout(() => rechazar(new Error(`Chromium no abrió el puerto de depuración en 30 s.\n${registro}`)), 30000);
      proceso.stderr.on('data', (d) => {
        registro += d;
        const m = /DevTools listening on (ws:\/\/\S+)/.exec(registro);
        if (m) { clearTimeout(tope); resolver(m[1]); }
      });
      salio.then((codigo) => { clearTimeout(tope); rechazar(new Error(`Chromium terminó antes de tiempo (${codigo?.message ?? `código ${codigo}`}).\n${registro}`)); });
    });
    cdp = new Protocolo(url);
    await cdp.abierto();
    const version = await cdp.enviar('Browser.getVersion');
    return {
      cdp, cerrar,
      info: { producto: version.product, agente: version.userAgent, binario: CHROMIUM, argumentos: argumentos.filter((a) => !a.startsWith('--user-data-dir')) },
    };
  } catch (error) {
    await cerrar();
    throw error;
  }
}

/** Abre una pestaña con el perfil dado. Devuelve utilidades para evaluar, esperar, capturar y cerrar. */
async function abrirPagina(cdp, perfil, { movimientoReducido = false } = {}) {
  const { targetId } = await cdp.enviar('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.enviar('Target.attachToTarget', { targetId, flatten: true });
  const s = (metodo, params) => cdp.enviar(metodo, params, sessionId);
  const consola = { errores: [], avisos: [] };
  const excepciones = [];
  const peticionesExternas = []; // cualquier petición http(s)/ws(s) que no vaya a 127.0.0.1
  const oyente = (m) => {
    if (m.sessionId !== sessionId) return;
    const p = m.params;
    if (m.method === 'Network.requestWillBeSent' || m.method === 'Network.webSocketCreated') {
      const u = p.request?.url ?? p.url;
      if (/^(https?|wss?):/i.test(u) && !/^(https?|wss?):\/\/127\.0\.0\.1[:/]/i.test(u)) peticionesExternas.push(u);
    } else if (m.method === 'Runtime.exceptionThrown') {
      excepciones.push(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text);
    } else if (m.method === 'Runtime.consoleAPICalled' && ['error', 'assert', 'warning'].includes(p.type)) {
      const texto = p.args.map((a) => a.value ?? a.description ?? a.type).join(' ');
      (p.type === 'warning' ? consola.avisos : consola.errores).push(`console.${p.type}: ${texto}`);
    } else if (m.method === 'Log.entryAdded' && ['error', 'warning'].includes(p.entry.level)) {
      const texto = `${p.entry.source}: ${p.entry.text}${p.entry.url ? ` (${p.entry.url})` : ''}`;
      (p.entry.level === 'warning' ? consola.avisos : consola.errores).push(texto);
    }
  };
  cdp.oyentes.add(oyente);
  await s('Page.enable');
  await s('Runtime.enable');
  await s('Log.enable');
  await s('Network.enable');
  await s('Network.setCacheDisabled', { cacheDisabled: true });
  await s('Emulation.setDeviceMetricsOverride', { width: perfil.ancho, height: perfil.alto, deviceScaleFactor: perfil.dpr, mobile: perfil.movil });
  if (perfil.movil) await s('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  if (perfil.cpu > 1) await s('Emulation.setCPUThrottlingRate', { rate: perfil.cpu });
  if (movimientoReducido) await s('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });

  const evaluar = async (expresion) => {
    const r = await s('Runtime.evaluate', { expression: expresion, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(`al evaluar en la página: ${r.exceptionDetails.exception?.description ?? r.exceptionDetails.text}`);
    return r.result.value;
  };
  return {
    consola,
    excepciones,
    peticionesExternas,
    evaluar,
    async ir(url) {
      const r = await s('Page.navigate', { url });
      if (r.errorText) throw new Error(`no se pudo abrir ${url}: ${r.errorText}`);
    },
    async esperar(expresion, topeMs) {
      const fin = Date.now() + topeMs;
      while (Date.now() < fin) {
        if (await evaluar(expresion).catch(() => false)) return true;
        await pausa(200);
      }
      return false;
    },
    /** Captura el área visible (sin recorte: respeta el desplazamiento) en píxeles de dispositivo. */
    async capturar(fichero) {
      const r = await s('Page.captureScreenshot', { format: 'png' });
      const datos = Buffer.from(r.data, 'base64');
      await fs.writeFile(fichero, datos);
      return { fichero: path.basename(fichero), bytes: datos.length, ancho: datos.readUInt32BE(16), alto: datos.readUInt32BE(20) };
    },
    async cerrar() {
      cdp.oyentes.delete(oyente);
      await cdp.enviar('Target.closeTarget', { targetId }).catch(() => {});
    },
  };
}

// ───────────────────────────── expresiones que corren en la página ─────────────────────────────

const IR_A = (p) => `(async () => {
  if (typeof window.__irA === 'function') { await window.__irA(${p}); return { metodo: '__irA' }; }
  const e = document.scrollingElement ?? document.documentElement;
  const recorrido = Math.max(0, e.scrollHeight - window.innerHeight);
  window.scrollTo({ left: 0, top: ${p} * recorrido, behavior: 'instant' });
  return { metodo: 'scrollTo', recorrido_px: recorrido, scroll_y: Math.round(window.scrollY) };
})()`;

const MEDIR_CUADROS = `new Promise((resolver) => {
  const intervalos = [];
  let anterior;
  let hecho = false;
  const inicio = performance.now();
  const terminar = (cortado) => {
    if (hecho) return;
    hecho = true;
    const r2 = (x) => Math.round(x * 100) / 100;
    if (!intervalos.length) { resolver({ duracion_ms: Math.round(performance.now() - inicio), cuadros: 0, cuadros_por_segundo: 0, cuadro_ms: null, nota: 'requestAnimationFrame no entregó cuadros' }); return; }
    const total = intervalos.reduce((a, b) => a + b, 0);
    const orden = [...intervalos].sort((a, b) => a - b);
    const p95 = orden[Math.min(orden.length - 1, Math.ceil(orden.length * 0.95) - 1)];
    resolver({
      duracion_ms: Math.round(total), cuadros: intervalos.length,
      cuadros_por_segundo: r2(intervalos.length / (total / 1000)),
      cuadro_ms: { media: r2(total / intervalos.length), p95: r2(p95), max: r2(orden[orden.length - 1]) },
      ...(cortado ? { nota: 'medición cortada por tiempo: los cuadros llegaban demasiado despacio' } : {}),
    });
  };
  const cuadro = (ahora) => {
    if (hecho) return;
    if (anterior !== undefined) intervalos.push(ahora - anterior);
    anterior = ahora;
    if (performance.now() - inicio < ${MEDICION_MS}) requestAnimationFrame(cuadro); else terminar(false);
  };
  requestAnimationFrame(cuadro);
  setTimeout(() => terminar(true), ${MEDICION_MS * 3});
})`;

const LEER_MEDIDAS = `(() => {
  if (window.__medidas === undefined) return null;
  try { return JSON.parse(JSON.stringify(window.__medidas)) ?? null; } catch (e) { return { error_al_leer: String(e) }; }
})()`;

const LEER_WEBGL = `(() => {
  const lienzo = document.createElement('canvas');
  const version = lienzo.getContext('webgl2') ? 2 : 1;
  const gl = version === 2 ? lienzo.getContext('webgl2') : (lienzo.getContext('webgl') ?? lienzo.getContext('experimental-webgl'));
  if (!gl) return { disponible: false, renderizador: null, fabricante: null };
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  const r = {
    disponible: true, version,
    renderizador: ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER),
    fabricante: ext ? gl.getParameter(ext.UNMASKED_VENDOR_WEBGL) : gl.getParameter(gl.VENDOR),
    sin_enmascarar: Boolean(ext),
    version_gl: gl.getParameter(gl.VERSION),
    textura_max: gl.getParameter(gl.MAX_TEXTURE_SIZE),
  };
  gl.getExtension('WEBGL_lose_context')?.loseContext();
  return r;
})()`;

// ───────────────────────────── captura ─────────────────────────────

function carga() {
  return { loadavg_1_5_15_min: os.loadavg().map((x) => redondear(x)), nucleos_logicos: os.cpus().length };
}

async function capturarPerfil({ cdp, origen, nombrePerfil, opciones }) {
  const perfil = PERFILES[nombrePerfil];
  const pagina = await abrirPagina(cdp, perfil, { movimientoReducido: opciones.movimientoReducido });
  const inicio = Date.now();
  const resultado = { perfil: nombrePerfil, perfil_detalle: perfil, url: `/${opciones.pagina}`, capturas: [] };
  try {
    await pagina.ir(`${origen}/${opciones.pagina}`);
    const listo = await pagina.esperar('window.__listo === true', TOPE_LISTO_MS);
    resultado.listo = listo;
    resultado.listo_ms = Date.now() - inicio;
    if (!listo) {
      resultado.listo_nota = `window.__listo no llegó a true en ${TOPE_LISTO_MS / 1000} s; se siguió tras esperar ${opciones.esperaMs} ms`;
      console.log(`${nombrePerfil}: AVISO · ${resultado.listo_nota}`);
      await pausa(opciones.esperaMs);
    }
    resultado.webgl = await pagina.evaluar(LEER_WEBGL).catch((e) => ({ disponible: false, error: e.message }));
    for (const p of opciones.pasos) {
      const nnn = String(Math.round(p * 100)).padStart(3, '0');
      const nombre = `${opciones.prefijo}${nombrePerfil}-p${nnn}.png`;
      const paso = { paso: p };
      const errores0 = pagina.consola.errores.length + pagina.excepciones.length;
      try {
        paso.desplazamiento = await pagina.evaluar(IR_A(p));
      } catch (error) {
        paso.desplazamiento = { error: error.message };
        pagina.consola.errores.push(`capturar.mjs: fallo al ir al paso ${p}: ${error.message}`);
      }
      await pausa(opciones.esperaMs);
      Object.assign(paso, await pagina.capturar(path.join(opciones.salida, nombre)));
      if (opciones.medir) {
        paso.rendimiento = await pagina.evaluar(MEDIR_CUADROS);
        paso.medidas_de_la_pagina = await pagina.evaluar(LEER_MEDIDAS);
        paso.carga_del_sistema = carga().loadavg_1_5_15_min;
      }
      paso.errores_nuevos = pagina.consola.errores.length + pagina.excepciones.length - errores0;
      resultado.capturas.push(paso);
      const r = paso.rendimiento;
      console.log(`${nombrePerfil} p${nnn}: ${paso.fichero} ${paso.ancho}×${paso.alto} ${paso.bytes} B · ${paso.desplazamiento.metodo ?? 'ERROR al desplazar'}`
        + (r ? ` · ${r.cuadros_por_segundo} c/s, cuadro ${r.cuadro_ms?.media ?? '–'} ms (p95 ${r.cuadro_ms?.p95 ?? '–'})` : '')
        + ` · errores ${pagina.consola.errores.length + pagina.excepciones.length}, avisos ${pagina.consola.avisos.length}, externas ${pagina.peticionesExternas.length}`);
    }
  } finally {
    resultado.duracion_ms = Date.now() - inicio;
    resultado.consola = pagina.consola;
    resultado.excepciones = pagina.excepciones;
    resultado.peticiones_externas = pagina.peticionesExternas;
    await pagina.cerrar();
  }
  return resultado;
}

async function principal() {
  const opciones = {
    raiz: path.resolve(valor('raiz')),
    pagina: valor('pagina').replace(/^(\.?\/)+/, ''),
    salida: path.resolve(valor('salida')),
    perfiles: lista('perfiles', 'escritorio,movil'),
    pasos: lista('pasos', '0,0.25,0.5,0.75,1').map(Number),
    esperaMs: Number(valor('espera-ms', '1500')),
    etiqueta: valor('etiqueta', ''),
    medir: tiene('medir'),
    movimientoReducido: tiene('movimiento-reducido'),
  };
  opciones.prefijo = opciones.etiqueta ? `${opciones.etiqueta}-` : '';

  const infoRaiz = await fs.stat(opciones.raiz).catch(() => null);
  if (!infoRaiz?.isDirectory()) { console.error(`--raiz no es una carpeta: ${opciones.raiz}`); process.exitCode = 2; return; }
  const ficheroPagina = path.join(opciones.raiz, decodeURIComponent(opciones.pagina.split(/[?#]/)[0]) || 'index.html');
  if (!(await fs.stat(ficheroPagina).catch(() => null))) { console.error(`--pagina no existe dentro de la raíz: ${ficheroPagina}`); process.exitCode = 2; return; }
  {
    // La salida no puede caer fuera de la raíz servida: se compara la ruta real del ancestro existente.
    const raizReal = await fs.realpath(opciones.raiz);
    let anc = opciones.salida;
    for (;;) { try { await fs.access(anc); break; } catch { const sup = path.dirname(anc); if (sup === anc) break; anc = sup; } }
    const real = path.join(await fs.realpath(anc), path.relative(anc, opciones.salida));
    const rel = path.relative(raizReal, real);
    if (rel.startsWith('..') || path.isAbsolute(rel)) { console.error(`--salida debe estar dentro de --raiz (${raizReal}): ${opciones.salida}`); process.exit(2); }
  }
  await fs.mkdir(opciones.salida, { recursive: true });

  const cargaInicial = carga();
  const servidor = await levantarServidor(opciones.raiz);
  limpiezas.add(servidor.cerrar);
  const perfiles = [];
  let navegador;
  let fallo = null;
  try {
    navegador = await lanzarChromium();
    for (const nombrePerfil of opciones.perfiles) {
      perfiles.push(await capturarPerfil({ cdp: navegador.cdp, origen: servidor.origen, nombrePerfil, opciones }));
    }
  } catch (error) {
    fallo = error;
  } finally {
    await navegador?.cerrar().catch((e) => console.error('al cerrar Chromium:', e.message));
    await servidor.cerrar();
    limpiezas.delete(servidor.cerrar);
  }

  const webgl = perfiles.find((p) => p.webgl?.renderizador)?.webgl ?? perfiles[0]?.webgl ?? null;
  const software = /swiftshader|llvmpipe/i.test(webgl?.renderizador ?? '');
  const errores = perfiles.reduce((n, p) => n + p.consola.errores.length + p.excepciones.length, 0);
  const avisos = perfiles.reduce((n, p) => n + p.consola.avisos.length, 0);
  const externas = perfiles.flatMap((p) => p.peticiones_externas);
  const informe = {
    herramienta: 'capturar.mjs',
    fecha: new Date().toISOString(),
    categoria: tiene('con-pantalla') ? (software ? 'con pantalla, software' : 'con pantalla, GPU física (escritorio real; el perfil movil sigue siendo emulación)') : (webgl?.renderizador ? (software ? 'sin pantalla, software' : 'sin pantalla, GPU física') : 'sin pantalla, renderizador WebGL desconocido'),
    equipo_real: tiene('con-pantalla') && !software ? 'solo el perfil escritorio, en este equipo' : false,
    nota: NOTA_EQUIPO,
    notas: [
      'Chromium sin pantalla: no hay pantalla, sesión de usuario ni refresco real.',
      'El perfil «movil» es emulación en Chromium de escritorio (tamaño, relación de píxeles, táctil y CPU ×4); la GPU no se emula.',
      'Descarga desde 127.0.0.1 con la caché desactivada: no representa una red.',
      'cuadro_ms sale de requestAnimationFrame y está limitado por el refresco; las capturas están en píxeles de dispositivo.',
    ],
    opciones: {
      raiz: opciones.raiz, pagina: opciones.pagina, salida: opciones.salida, perfiles: opciones.perfiles, pasos: opciones.pasos,
      espera_ms: opciones.esperaMs, etiqueta: opciones.etiqueta || null, gpu: tiene('gpu'), medir: opciones.medir,
      movimiento_reducido: opciones.movimientoReducido, medicion_ms: opciones.medir ? MEDICION_MS : null,
    },
    webgl,
    navegador: navegador?.info ?? null,
    carga_del_sistema: { al_empezar: cargaInicial, al_escribir: carga(), nota: 'os.loadavg(): por encima del número de núcleos el equipo está saturado.' },
    resumen: {
      capturas: perfiles.reduce((n, p) => n + p.capturas.length, 0),
      errores_de_consola_y_excepciones: errores,
      avisos_de_consola: avisos,
      peticiones_externas: externas.length,
      perfiles_sin_listo: perfiles.filter((p) => p.listo === false).map((p) => p.perfil),
      fallo: fallo ? String(fallo.message ?? fallo) : null,
    },
    peticiones_externas: externas,
    perfiles,
  };
  const ficheroJson = path.join(opciones.salida, `${opciones.prefijo}capturas.json`);
  await fs.writeFile(ficheroJson, `${JSON.stringify(informe, null, 1)}\n`);
  console.log(`escrito ${ficheroJson}`);
  console.log(`${informe.categoria} · WebGL: ${webgl?.renderizador ?? 'no disponible'} · ${informe.resumen.capturas} capturas · ${errores} errores, ${avisos} avisos, ${externas.length} peticiones externas · equipo real: no`);
  for (const p of perfiles) {
    for (const e of [...p.excepciones.map((x) => `excepción: ${x}`), ...p.consola.errores]) console.error(`  [${p.perfil}] ${e}`);
    for (const u of p.peticiones_externas) console.error(`  [${p.perfil}] petición externa: ${u}`);
  }
  if (fallo) throw fallo;
  if (errores || externas.length) process.exitCode = 1;
}

// ───────────────────────────── principal ─────────────────────────────

for (const senal of ['SIGINT', 'SIGTERM', 'SIGHUP']) {
  process.once(senal, async () => {
    console.error(`${senal}: limpiando…`);
    await Promise.allSettled([...limpiezas].map((f) => f()));
    process.exit(senal === 'SIGINT' ? 130 : 143);
  });
}

const erroresDeUso = validarArgumentos();
if (tiene('help') || args.includes('-h')) {
  console.log(USO);
} else if (erroresDeUso.length) {
  console.error(`${erroresDeUso.join('\n')}\n\n${USO}`);
  process.exitCode = 2;
} else try {
  await principal();
} catch (error) {
  console.error(error.stack ?? error);
  process.exitCode = 1;
}

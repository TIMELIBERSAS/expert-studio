#!/usr/bin/env node
// ES-0021 · medición automática del visor del laboratorio.
// Node 22, sin dependencias: servidor estático en 127.0.0.1, Chromium sin pantalla y el
// protocolo de depuración por el WebSocket global de Node.
//
//   node lab/l1-colibri/visor/medir.mjs                 matriz modelo × calidad × perfil
//   node lab/l1-colibri/visor/medir.mjs --manifiesto    regenera modelos.json leyendo modelos/*.glb
//   node lab/l1-colibri/visor/medir.mjs --estatico      captura la imagen de la alternativa estática
//   node lab/l1-colibri/visor/medir.mjs --color         compara el plano héroe con el render de Blender
//   node lab/l1-colibri/visor/medir.mjs --comprobar     alternativa estática, movimiento reducido, teclado, consola
//
// Opciones de la matriz: --modelos a,b  --calidades alto,medio,bajo  --perfiles escritorio,movil
//   --materiales auto,glb,laca,cristal,hibrido  --etiqueta texto  --capturas naturales|todas|ninguna
// Generales: --borrador (escribe en borrador/, no versionado)  --param clave=valor (se añade a la URL)
//   --chromium-arg=--bandera  --sin-sandbox
//
// IMPORTANTE: nada de lo que mide este guion es un equipo real. Es Chromium sin pantalla
// (categoría c) y, en el perfil «movil», además emulación (categoría b).

import { spawn } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import { createReadStream } from 'node:fs';
import fs from 'node:fs/promises';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const RAIZ = path.dirname(fileURLToPath(import.meta.url));
const CHROMIUM = '/usr/bin/chromium';
const REFERENCIA_BLENDER = path.join(RAIZ, '..', 'renders', 'malla-apariencia', 'heroes-medidas-16x9.json');

const PERFILES = {
  escritorio: { ancho: 1440, alto: 900, dpr: 1, movil: false, cpu: 1, descripcion: 'Escritorio 1440×900, relación de píxeles 1, sin ralentizar' },
  movil: { ancho: 390, alto: 844, dpr: 3, movil: true, cpu: 4, descripcion: 'Móvil EMULADO 390×844, relación de píxeles 3, CPU ralentizada ×4' },
};
const NIVEL_NATURAL = { alto: 'heroe', medio: 'movil', bajo: 'lejano' };
const TIPOS = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.glb': 'model/gltf-binary',
  '.wasm': 'application/wasm', '.png': 'image/png',
};

// ───────────────────────────── argumentos ─────────────────────────────

const args = process.argv.slice(2);
const tiene = (nombre) => args.includes(`--${nombre}`);
const valor = (nombre, defecto) => {
  const i = args.indexOf(`--${nombre}`);
  return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : defecto;
};
const lista = (nombre, defecto) => valor(nombre, defecto).split(',').map((s) => s.trim()).filter(Boolean);
const repetidos = (nombre) => args.flatMap((a, i) => (a === `--${nombre}` && args[i + 1] ? [args[i + 1]] : []));

const USO = `Uso: node lab/l1-colibri/visor/medir.mjs [modo] [opciones]

Modos (uno; sin modo se mide la matriz modelo × calidad × perfil):
  --manifiesto   regenera modelos.json leyendo modelos/*.glb (no abre el navegador)
  --estatico     captura estatico/colibri.png
  --color        compara el plano héroe con el render de Blender
  --comprobar    alternativa estática, movimiento reducido, teclado, GLB externos, servidor, limpieza
  --laminas a,b|todas   captura las láminas comparativas de laminas.js y mide la imagen de cada celda
                        (--param gris=1 las saca en escala de grises)
  --servir       sirve el visor en 127.0.0.1:8137 (--puerto n) y guarda en medidas/ lo que envíe con
                 ?enviar=1; no abre navegador: es para medir en un equipo real
  --inspeccionar nombre   imprime nodos, mallas y materiales de un GLB de modelos/
  --help, -h     muestra esta ayuda y sale

Opciones de la matriz:
  --modelos a,b            nombres de GLB sin extensión; «auto» deja que el visor elija según nivel y material
  --calidades alto,medio,bajo
  --perfiles escritorio,movil
  --materiales auto,glb,n,laca,nucleo,laca-v1,cristal,hibrido
  --capturas naturales|todas|ninguna
  --etiqueta texto         sufijo de los archivos de salida

Opciones de --color:
  --modelo nombre  --entornos estudio,sala  --tonos ninguno,aces,agx,neutral
  --materiales glb,laca  --capturar entorno:tono[,…]  --etiqueta texto

Generales:
  --gpu                    Chromium sin pantalla con la GPU física (sigue sin ser «equipo real»)
  --borrador               escribe en borrador/ (no versionado)
  --param clave=valor      parámetro añadido a la URL del visor (repetible)
  --chromium-arg=--bandera bandera extra para Chromium (repetible)
  --sin-sandbox            lanza Chromium con --no-sandbox

Nada de lo que mide este guion es un equipo real.`;

const CON_VALOR = ['inspeccionar', 'laminas', 'puerto', 'modelos', 'calidades', 'perfiles', 'materiales', 'capturas', 'etiqueta', 'modelo', 'entornos', 'tonos', 'capturar', 'param'];
const SIN_VALOR = ['manifiesto', 'estatico', 'color', 'comprobar', 'servir', 'help', 'gpu', 'borrador', 'sin-sandbox'];

/** Una opción desconocida o sin su valor es un error: nunca se lanza una medición por un despiste. */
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
  const modos = ['manifiesto', 'inspeccionar', 'laminas', 'servir', 'estatico', 'color', 'comprobar'].filter(tiene);
  if (modos.length > 1) errores.push(`solo un modo a la vez (recibidos: ${modos.map((m) => `--${m}`).join(', ')})`);
  return errores;
}

const SALIDA = tiene('borrador') ? path.join(RAIZ, 'borrador') : RAIZ;
const PARAMETROS_EXTRA = Object.fromEntries(repetidos('param').map((p) => p.split('=')));
const hoy = () => {
  const d = new Date();
  const dos = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${dos(d.getMonth() + 1)}-${dos(d.getDate())}`;
};
const pausa = (ms) => new Promise((r) => setTimeout(r, ms));

// ───────────────────────────── manifiesto ─────────────────────────────

async function leerJsonDeGlb(ruta) {
  const b = await fs.readFile(ruta);
  if (b.toString('latin1', 0, 4) !== 'glTF') throw new Error(`${ruta}: no es un GLB`);
  const largo = b.readUInt32LE(12);
  if (b.readUInt32LE(16) !== 0x4e4f534a) throw new Error(`${ruta}: el primer bloque no es JSON`);
  return { json: JSON.parse(b.toString('utf8', 20, 20 + largo)), bytes: b.length };
}

function triangulosDe(json) {
  const acc = json.accessors ?? [];
  const deMalla = (json.meshes ?? []).map((m) => m.primitives.reduce((s, p) => {
    if ((p.mode ?? 4) !== 4) return s;
    const n = p.indices !== undefined ? acc[p.indices].count : acc[p.attributes.POSITION].count;
    return s + n / 3;
  }, 0));
  let dibujados = 0;
  for (const nodo of json.nodes ?? []) {
    if (nodo.mesh === undefined) continue;
    const inst = nodo.extensions?.EXT_mesh_gpu_instancing?.attributes;
    const copias = inst ? acc[Object.values(inst)[0]].count : 1;
    dibujados += deMalla[nodo.mesh] * copias;
  }
  return { triangulos: Math.round(dibujados), triangulos_unicos: Math.round(deMalla.reduce((s, v) => s + v, 0)) };
}

async function generarManifiesto() {
  const carpeta = path.join(RAIZ, 'modelos');
  const archivos = (await fs.readdir(carpeta)).filter((a) => a.endsWith('.glb')).sort();
  const modelos = [];
  for (const archivo of archivos) {
    const { json, bytes } = await leerJsonDeGlb(path.join(carpeta, archivo));
    const base = archivo.replace(/\.glb$/, '');
    const m = /^colibri_([A-Za-z0-9]+)_(heroe|movil|lejano)(?:_(.+))?$/.exec(base.replace(/_draco$/, ''));
    modelos.push({
      archivo,
      familia: m ? m[1] : null,
      nivel: m ? m[2] : null,
      variante: m ? (m[3] ?? '') : base,
      draco: base.endsWith('_draco') || (json.extensionsUsed ?? []).includes('KHR_draco_mesh_compression'),
      bytes,
      ...triangulosDe(json),
      mallas: (json.meshes ?? []).length,
      extensiones: json.extensionsUsed ?? [],
      materiales: (json.materials ?? []).map((x) => x.name ?? null),
      generador: json.asset?.generator ?? null,
    });
  }
  const orden = { heroe: 0, movil: 1, lejano: 2 };
  modelos.sort((a, b) => (a.familia ?? 'z').localeCompare(b.familia ?? 'z')
    || (orden[a.nivel] ?? 9) - (orden[b.nivel] ?? 9) || a.archivo.localeCompare(b.archivo));
  const manifiesto = {
    nota: 'Lista de GLB de modelos/ (carpeta no versionada). Se regenera con: node lab/l1-colibri/visor/medir.mjs --manifiesto',
    generado: hoy(),
    modelos,
  };
  await fs.writeFile(path.join(RAIZ, 'modelos.json'), `${JSON.stringify(manifiesto, null, 1)}\n`);
  console.log(`modelos.json: ${modelos.length} modelos`);
  for (const x of modelos) console.log(`  ${x.archivo}  ${x.bytes} bytes  ${x.triangulos} tri  [${x.extensiones.join(', ')}]`);
}

/** Imprime nodos, mallas, materiales y animaciones de un GLB de modelos/ (no abre el navegador). */
async function inspeccionar(nombre) {
  const { json, bytes } = await leerJsonDeGlb(path.join(RAIZ, 'modelos', `${nombre.replace(/\.glb$/, '')}.glb`));
  const acc = json.accessors ?? [];
  console.log(`${nombre}: ${bytes} bytes · extensiones [${(json.extensionsUsed ?? []).join(', ')}]`);
  for (const [i, n] of (json.nodes ?? []).entries()) {
    console.log(`nodo ${i} «${n.name}» malla=${n.mesh ?? '—'} piel=${n.skin ?? '—'} hijos=[${(n.children ?? []).join(',')}] t=${JSON.stringify(n.translation ?? null)} r=${JSON.stringify(n.rotation ?? null)} s=${JSON.stringify(n.scale ?? null)}`);
  }
  for (const [i, m] of (json.meshes ?? []).entries()) {
    for (const p of m.primitives) {
      const pos = acc[p.attributes.POSITION];
      console.log(`malla ${i} «${m.name}» material=${json.materials?.[p.material]?.name ?? p.material} vértices=${pos.count} tri=${(p.indices !== undefined ? acc[p.indices].count : pos.count) / 3} atributos=[${Object.keys(p.attributes).join(',')}] min=${JSON.stringify(pos.min)} max=${JSON.stringify(pos.max)}`);
    }
  }
  for (const [i, m] of (json.materials ?? []).entries()) console.log(`material ${i} ${JSON.stringify(m)}`);
  console.log(`animaciones: ${(json.animations ?? []).map((a) => a.name).join(', ') || 'ninguna'}`);
}

// ───────────────────────────── servidor ─────────────────────────────

/**
 * Recibe un resultado enviado por el visor (?enviar=1) y lo guarda en medidas/. Solo en --servir.
 * Exige JSON y el mismo origen: otra página abierta en el navegador no puede escribir aquí.
 */
async function recibirResultado(pet, res, puerto) {
  const responder = (codigo, datos) => res.writeHead(codigo, { 'Content-Type': 'application/json; charset=utf-8' }).end(JSON.stringify(datos));
  const origen = pet.headers.origin;
  if (origen !== `http://127.0.0.1:${puerto}` && origen !== `http://localhost:${puerto}`) return responder(403, { error: 'origen no admitido' });
  if (!/^application\/json\b/.test(pet.headers['content-type'] ?? '')) return responder(415, { error: 'se espera application/json' });
  const trozos = [];
  let total = 0;
  for await (const trozo of pet) {
    total += trozo.length;
    if (total > 2 * 1024 * 1024) return responder(413, { error: 'demasiado grande' });
    trozos.push(trozo);
  }
  let datos;
  try { datos = JSON.parse(Buffer.concat(trozos).toString('utf8')); } catch { return responder(400, { error: 'JSON no válido' }); }
  if (datos?.modo !== '3d' || typeof datos.webgl !== 'object') return responder(400, { error: 'no parece un resultado del visor' });
  const d = new Date();
  const dos = (n) => String(n).padStart(2, '0');
  // Nombre único (hora con milésimas + sufijo aleatorio) y escritura exclusiva: dos envíos
  // simultáneos nunca se pisan; si el archivo existiera, falla en vez de reemplazarlo.
  const nombre = `${hoy()}-recibido-${dos(d.getHours())}${dos(d.getMinutes())}${dos(d.getSeconds())}-${String(d.getMilliseconds()).padStart(3, '0')}-${randomBytes(3).toString('hex')}.json`;
  const fichero = path.join(SALIDA, 'medidas', nombre);
  await fs.mkdir(path.dirname(fichero), { recursive: true });
  await fs.writeFile(fichero, `${JSON.stringify({
    que_es: 'Resultado enviado por el visor a `medir.mjs --servir`. La categoría (equipo real o no) la decide quien midió: mirar webgl.renderizador y navegador.agente.',
    recibido: d.toISOString(),
    recibido_de: pet.socket.remoteAddress,
    ...datos,
  }, null, 1)}\n`, { flag: 'wx' });
  console.log(`recibido ${path.relative(process.cwd(), fichero)} · ${datos.webgl?.renderizador} · ${datos.prueba?.cuadros_por_segundo ?? '—'} c/s · calidad ${datos.calidad?.nivel}`);
  for (const f of datos.barrido ?? []) console.log(`  ${f.nombre}: ${f.cuadros_por_segundo} c/s · cuadro ${f.cuadro_ms?.media} ms (p95 ${f.cuadro_ms?.p95})`);
  return responder(200, { archivo: `medidas/${nombre}` });
}

async function levantarServidor({ puerto = 0, recibir = false } = {}) {
  // Se compara siempre la ruta REAL (enlaces simbólicos resueltos) con la carpeta real del visor:
  // un enlace dentro de la carpeta que apunte fuera se rechaza igual que un «..».
  const raizReal = await fs.realpath(RAIZ);
  const servidor = http.createServer(async (pet, res) => {
    try {
      if (recibir && pet.method === 'POST' && new URL(pet.url, 'http://127.0.0.1').pathname === '/resultado') {
        await recibirResultado(pet, res, servidor.address().port);
        return;
      }
      if (pet.method !== 'GET' && pet.method !== 'HEAD') { res.writeHead(405).end(); return; }
      let ruta = decodeURIComponent(new URL(pet.url, 'http://127.0.0.1').pathname);
      if (ruta.endsWith('/')) ruta += 'index.html';
      const pedido = path.join(RAIZ, ruta);
      if (!pedido.startsWith(RAIZ + path.sep)) { res.writeHead(403, { 'Content-Type': 'text/plain' }).end('fuera de la carpeta'); return; }
      const fichero = await fs.realpath(pedido).catch(() => null);
      if (!fichero) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('no encontrado'); return; }
      if (!fichero.startsWith(raizReal + path.sep)) { res.writeHead(403, { 'Content-Type': 'text/plain' }).end('fuera de la carpeta'); return; }
      const info = await fs.stat(fichero).catch(() => null);
      if (!info?.isFile()) { res.writeHead(404, { 'Content-Type': 'text/plain' }).end('no encontrado'); return; }
      res.writeHead(200, {
        'Content-Type': TIPOS[path.extname(fichero)] ?? 'application/octet-stream',
        'Content-Length': info.size,
        'Cache-Control': 'no-store',
      });
      if (pet.method === 'HEAD') { res.end(); return; }
      createReadStream(fichero).pipe(res);
    } catch (error) {
      res.writeHead(500).end(String(error));
    }
  });
  return new Promise((resolver, rechazar) => {
    servidor.once('error', rechazar);
    servidor.listen(puerto, '127.0.0.1', () => resolver({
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
      this.pendientes.set(id, { resolver, rechazar, metodo });
      this.ws.send(JSON.stringify({ id, method: metodo, params, ...(sessionId ? { sessionId } : {}) }));
    });
  }
}

/** `falloSimulado` solo lo usa --comprobar para demostrar que un fallo tras conectar no deja restos. */
async function lanzarChromium(extra = [], { falloSimulado = false } = {}) {
  const perfil = await fs.mkdtemp(path.join(os.tmpdir(), 'es0021-chromium-'));
  const argumentos = [
    '--headless=new', '--remote-debugging-port=0', `--user-data-dir=${perfil}`,
    '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-sync',
    '--disable-background-networking', '--disable-component-update', '--disable-default-apps',
    '--no-pings', '--mute-audio', '--hide-scrollbars',
    // Solo se resuelve 127.0.0.1: el navegador no puede salir a la red.
    '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1',
    ...(tiene('sin-sandbox') ? ['--no-sandbox'] : []),
    // --gpu: el Chromium sin pantalla usa la GPU física del equipo en vez de SwiftShader.
    ...(tiene('gpu') ? ['--use-angle=gl', '--enable-gpu', '--ignore-gpu-blocklist'] : []),
    ...args.filter((a) => a.startsWith('--chromium-arg=')).map((a) => a.slice('--chromium-arg='.length)),
    ...extra,
    'about:blank',
  ];
  const proceso = spawn(CHROMIUM, argumentos, { stdio: ['ignore', 'ignore', 'pipe'] });
  const salio = new Promise((r) => {
    proceso.once('exit', r);
    proceso.once('error', r); // el binario no existe o no se pudo lanzar
  });
  const terminado = () => proceso.exitCode !== null || proceso.signalCode !== null || proceso.pid === undefined;
  let cdp = null;
  // Limpieza única, válida en cualquier punto: cierre amable si hay conexión, SIGKILL si no basta,
  // esperar SIEMPRE a que el proceso haya salido y solo entonces borrar el perfil temporal.
  const cerrar = async () => {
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
  };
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
    if (falloSimulado) throw new Error('fallo simulado tras conectar');
    const version = await cdp.enviar('Browser.getVersion');
    return {
      cdp, cerrar,
      info: { producto: version.product, agente: version.userAgent, binario: CHROMIUM, argumentos: argumentos.filter((a) => !a.startsWith('--user-data-dir')) },
    };
  } catch (error) {
    await cerrar();
    error.limpieza = { pid: proceso.pid ?? null, proceso_terminado: terminado(), perfil_borrado: !(await fs.stat(perfil).catch(() => null)) };
    throw error;
  }
}

/** Abre una pestaña con el perfil dado. Devuelve utilidades para evaluar, esperar, capturar y cerrar. */
async function abrirPagina(cdp, perfil, { movimientoReducido = false } = {}) {
  const { targetId } = await cdp.enviar('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.enviar('Target.attachToTarget', { targetId, flatten: true });
  const s = (metodo, params) => cdp.enviar(metodo, params, sessionId);
  const consola = { errores: [], avisos: [] };
  const peticionesExternas = []; // cualquier petición http(s) que no vaya a 127.0.0.1
  const oyente = (m) => {
    if (m.sessionId !== sessionId) return;
    const p = m.params;
    if (m.method === 'Network.requestWillBeSent') {
      const u = p.request.url;
      if (/^(https?|wss?):/i.test(u) && !/^https?:\/\/127\.0\.0\.1[:/]/i.test(u)) peticionesExternas.push(u);
    } else if (m.method === 'Runtime.exceptionThrown') {
      consola.errores.push(`excepción: ${p.exceptionDetails.exception?.description ?? p.exceptionDetails.text}`);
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
    if (r.exceptionDetails) throw new Error(`al evaluar «${expresion}»: ${r.exceptionDetails.exception?.description ?? r.exceptionDetails.text}`);
    return r.result.value;
  };
  return {
    consola,
    peticionesExternas,
    evaluar,
    ir: (url) => s('Page.navigate', { url }),
    async esperar(expresion, topeMs = 120000) {
      const fin = Date.now() + topeMs;
      while (Date.now() < fin) {
        if (await evaluar(expresion).catch(() => false)) return true;
        await pausa(200);
      }
      return false;
    },
    async tecla(key, { code = key, vk, texto } = {}) {
      const base = { key, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk };
      await s('Input.dispatchKeyEvent', { type: texto ? 'keyDown' : 'rawKeyDown', ...base, ...(texto ? { text: texto } : {}) });
      await s('Input.dispatchKeyEvent', { type: 'keyUp', ...base });
    },
    async capturar(fichero) {
      // En el perfil móvil la captura se reduce a píxeles CSS para que pese poco.
      const r = await s('Page.captureScreenshot', {
        format: 'png',
        clip: { x: 0, y: 0, width: perfil.ancho, height: perfil.alto, scale: 1 / perfil.dpr },
      });
      const datos = Buffer.from(r.data, 'base64');
      await fs.mkdir(path.dirname(fichero), { recursive: true });
      await fs.writeFile(fichero, datos);
      return { fichero: path.relative(SALIDA, fichero), bytes: datos.length, ancho: datos.readUInt32BE(16), alto: datos.readUInt32BE(20) };
    },
    async cerrar() {
      cdp.oyentes.delete(oyente);
      await cdp.enviar('Target.closeTarget', { targetId }).catch(() => {});
    },
  };
}

function direccion(origen, parametros) {
  const q = new URLSearchParams({ ...parametros, ...PARAMETROS_EXTRA });
  return `${origen}/index.html?${q}`;
}

/** Carga del equipo en el momento de medir: sin ella las cifras se leen fuera de contexto. */
function carga() {
  return {
    loadavg_1_5_15_min: os.loadavg().map((x) => Math.round(x * 100) / 100),
    nucleos_logicos: os.cpus().length,
    nota: 'os.loadavg(): procesos en cola de ejecución; por encima del número de núcleos el equipo está saturado.',
  };
}

function categoria(perfil, webgl) {
  const software = Boolean(webgl?.software);
  const base = software
    ? 'c · sin pantalla / software: WebGL por software (SwiftShader o llvmpipe). No representa un equipo real.'
    : 'sin pantalla con GPU física, equipo cargado: Chromium sin pantalla dibujando con la GPU de este equipo mientras otros procesos ocupan la CPU (ver carga_del_sistema). No es la categoría (a) «equipo real»: no hay pantalla, ni sesión de usuario, ni refresco real.';
  if (!perfil.movil) return { categoria: software ? 'c-software' : 'sin-pantalla-gpu-fisica-equipo-cargado', explicacion: base };
  return {
    categoria: software ? 'b-emulacion-sobre-software' : 'b-emulacion-sobre-gpu-fisica-sin-pantalla',
    explicacion: `b · emulación: perfil móvil emulado en Chromium de escritorio (tamaño, relación de píxeles y CPU ×${perfil.cpu}); la GPU no se emula. No es rendimiento móvil real. Además: ${base}`,
  };
}

const CARGA_INICIAL = carga();

async function conNavegador(fn, extra) {
  const servidor = await levantarServidor();
  let navegador;
  try {
    navegador = await lanzarChromium(extra);
    return await fn({ origen: servidor.origen, cdp: navegador.cdp, info: navegador.info });
  } finally {
    await navegador?.cerrar().catch((e) => console.error('al cerrar Chromium:', e.message));
    await servidor.cerrar();
  }
}

async function escribirJson(nombre, datos) {
  const fichero = path.join(SALIDA, 'medidas', nombre);
  await fs.mkdir(path.dirname(fichero), { recursive: true });
  datos = { ...datos, carga_del_sistema: { al_empezar: CARGA_INICIAL, al_escribir: carga() } };
  await fs.writeFile(fichero, `${JSON.stringify(datos, null, 1)}\n`);
  console.log(`escrito ${path.relative(process.cwd(), fichero)}`);
}

/** Carga una URL, espera a window.__listo y devuelve medidas, consola y (si se pide) captura. */
async function ejecutar(cdp, perfil, url, { captura, opciones, topeMs } = {}) {
  const pagina = await abrirPagina(cdp, perfil, opciones);
  const inicio = Date.now();
  try {
    await pagina.ir(url);
    const listo = await pagina.esperar('window.__listo === true', topeMs);
    const medidas = listo ? await pagina.evaluar('window.__medidas') : null;
    await pausa(150); // deja que se pinte el último estado del panel
    const imagen = captura ? await pagina.capturar(captura) : null;
    return { url: url.replace(/^http:\/\/127\.0\.0\.1:\d+/, ''), carga_del_sistema: carga().loadavg_1_5_15_min, termino: listo, duracion_ms: Date.now() - inicio, medidas, consola: pagina.consola, captura: imagen };
  } finally {
    await pagina.cerrar();
  }
}

// ───────────────────────────── modos ─────────────────────────────

async function medirMatriz() {
  const modelos = lista('modelos', 'colibri_B_heroe_laca,colibri_B_movil_laca,colibri_B_lejano');
  const calidades = lista('calidades', 'alto,medio,bajo');
  const perfiles = lista('perfiles', 'escritorio,movil');
  const materiales = lista('materiales', 'auto');
  const etiqueta = [tiene('gpu') ? 'gpu' : '', valor('etiqueta', '')].filter(Boolean).join('-');
  const capturas = valor('capturas', 'naturales');
  const manifiesto = JSON.parse(await fs.readFile(path.join(RAIZ, 'modelos.json'), 'utf8'));
  const nivelDe = (modelo) => manifiesto.modelos.find((m) => m.archivo === `${modelo}.glb`)?.nivel;
  let fallos = 0;

  await conNavegador(async ({ origen, cdp, info }) => {
    for (const nombrePerfil of perfiles) {
      const perfil = PERFILES[nombrePerfil];
      if (!perfil) throw new Error(`perfil desconocido: ${nombrePerfil}`);
      const ejecuciones = [];
      for (const modelo of modelos) for (const calidad of calidades) for (const material of materiales) {
        // «auto» como modelo: no se fuerza y el visor elige el que corresponde al nivel y al material.
        const natural = modelo === 'auto' || nivelDe(modelo) === NIVEL_NATURAL[calidad];
        const conCaptura = capturas === 'todas' || (capturas === 'naturales' && natural);
        const nombre = [nombrePerfil, etiqueta, modelo.replace(/^colibri_/, ''), calidad, material === 'auto' ? '' : material].filter(Boolean).join('-');
        const r = await ejecutar(cdp, perfil, direccion(origen, { ...(modelo === 'auto' ? {} : { modelo }), calidad, material, auto: 1 }), {
          captura: conCaptura ? path.join(SALIDA, 'capturas', `${nombre}.png`) : null,
        });
        const p = r.medidas?.prueba;
        for (const f of r.medidas?.barrido ?? []) console.log(`  barrido · ${f.nombre}: ${f.modelo} · ${f.cuadros_por_segundo} c/s, cuadro ${f.cuadro_ms.media} ms (p95 ${f.cuadro_ms.p95}), render ${f.render_cpu_ms.media} ms, ${f.renderer_info.triangulos} tri, ${f.renderer_info.llamadas_de_dibujo} llamadas`);
        console.log(`${nombrePerfil} ${r.medidas?.configuracion?.modelo ?? modelo} ${calidad} ${material}: ${r.termino ? `${p?.cuadros_por_segundo} c/s, cuadro ${p?.cuadro_ms.media} ms (p95 ${p?.cuadro_ms.p95}), render ${p?.render_cpu_ms.media} ms` : 'NO TERMINÓ'} · consola ${r.consola.errores.length} errores, ${r.consola.avisos.length} avisos${r.captura ? ` · ${r.captura.fichero} ${r.captura.ancho}×${r.captura.alto} ${r.captura.bytes} B` : ''}`);
        if (!r.termino || r.consola.errores.length) fallos++;
        ejecuciones.push({ modelo, calidad, material, ...r });
      }
      const webgl = ejecuciones.find((e) => e.medidas)?.medidas.webgl ?? null;
      await escribirJson(`${hoy()}-${nombrePerfil}${etiqueta ? `-${etiqueta}` : ''}.json`, {
        encargo: 'ES-0026',
        fecha: new Date().toISOString(),
        perfil: nombrePerfil,
        perfil_detalle: perfil,
        ...categoria(perfil, webgl),
        webgl,
        navegador: info,
        notas: [
          'Descarga desde 127.0.0.1 con la caché desactivada: no representa una red.',
          'cuadro_ms sale de requestAnimationFrame y está limitado por el refresco; render_cpu_ms es el coste de render() en el hilo principal.',
          'La calidad va forzada con ?calidad= y el modelo con ?modelo=, así que no hay descenso automático en estas ejecuciones.',
        ],
        ejecuciones,
      });
    }
  });
  if (fallos) { console.error(`${fallos} ejecuciones con errores de consola o sin terminar`); process.exitCode = 1; }
}

/** Láminas comparativas: abre lamina.html?id=…, espera a todas las celdas, captura y guarda sus medidas de imagen. */
async function capturarLaminas() {
  const { LAMINAS } = await import('./laminas.js');
  const pedidas = valor('laminas', 'todas');
  const ids = pedidas === 'todas' ? Object.keys(LAMINAS) : pedidas.split(',').map((s) => s.trim()).filter(Boolean);
  const etiqueta = valor('etiqueta', '');
  const gris = PARAMETROS_EXTRA.gris === '1';
  const resultados = [];
  let fallos = 0;
  let webgl = null;
  await conNavegador(async ({ origen, cdp, info }) => {
    for (const id of ids) {
      const L = LAMINAS[id];
      if (!L) throw new Error(`lámina desconocida: ${id} (hay: ${Object.keys(LAMINAS).join(', ')})`);
      const perfil = { ancho: L.ancho, alto: L.alto, dpr: 1, movil: false, cpu: 1 };
      const nombre = ['lamina', id, gris ? 'gris' : '', etiqueta].filter(Boolean).join('-');
      const q = new URLSearchParams({ id, ...PARAMETROS_EXTRA });
      const r = await ejecutar(cdp, perfil, `${origen}/lamina.html?${q}`, { captura: path.join(SALIDA, 'capturas', `${nombre}.png`), topeMs: 300000 });
      webgl ??= r.medidas?.celdas?.[0]?.webgl ?? null;
      const errores = [...r.consola.errores, ...(r.medidas?.celdas ?? []).flatMap((c) => c.errores)];
      if (!r.termino || errores.length) fallos++;
      console.log(`${id}: ${r.termino ? 'ok' : 'NO TERMINÓ'} · ${r.captura?.fichero} ${r.captura?.ancho}×${r.captura?.alto} ${r.captura?.bytes} B · consola ${r.consola.errores.length} errores, ${r.consola.avisos.length} avisos`);
      for (const c of r.medidas?.celdas ?? []) {
        const im = c.imagen;
        console.log(`  ${c.rotulo}: ${c.modelo} · ${c.calidad} · L ${im?.L_media_objeto} (p05 ${im?.L_p05_objeto}, p95 ${im?.L_p95_objeto}) · fundido ${im?.objeto_fundido_pct} % · quemado ${im?.objeto_quemado_pct} % · croma ${im?.croma_media_objeto} (p95 ${im?.croma_p95_objeto}) · ocupa ${im ? (100 - im.encuadre_vacio_pct).toFixed(1) : '—'} % · ${c.renderer_info?.triangulos} tri, ${c.renderer_info?.llamadas_de_dibujo} llamadas${c.errores.length ? ` · ERRORES ${c.errores.join(' | ')}` : ''}`);
      }
      if (errores.length) console.error(errores.join('\n'));
      resultados.push({ id, ...r });
    }
    await escribirJson(`${hoy()}-laminas${gris ? '-gris' : ''}${etiqueta ? `-${etiqueta}` : ''}.json`, {
      encargo: 'ES-0026',
      fecha: new Date().toISOString(),
      que_es: 'Láminas comparativas: cada celda es el visor en un iframe. Las cifras de «imagen» miden la celda tal como se dibuja (luma, fundido, quemado y croma del colibrí); no hay medida de cuadros.',
      ...categoria({ movil: false }, { software: /swiftshader|llvmpipe/i.test(webgl ?? '') }),
      webgl,
      navegador: info,
      laminas: resultados,
    });
  });
  if (fallos) { console.error(`${fallos} láminas con errores o sin terminar`); process.exitCode = 1; }
}

/**
 * Servidor para la medición en un equipo real: sirve el visor en 127.0.0.1:8137 (o --puerto) y
 * guarda en medidas/ lo que el visor envíe con ?enviar=1. No abre ningún navegador. Ctrl+C para salir.
 */
async function servir() {
  const puerto = Number(valor('puerto', '8137'));
  const servidor = await levantarServidor({ puerto, recibir: true });
  console.log(`Visor en ${servidor.origen}/ (solo 127.0.0.1; no es visible desde la red).`);
  console.log(`Medición real: ${servidor.origen}/?auto=1&barrido=1&enviar=1&entorno=experiencia&material=n`);
  console.log(`Teléfono Android por USB: adb reverse tcp:${puerto} tcp:${puerto} y abrir esa misma dirección en el Chrome del teléfono.`);
  console.log('Los resultados recibidos se escriben en medidas/. Ctrl+C para terminar.');
  await new Promise((resolver) => { process.once('SIGINT', resolver); process.once('SIGTERM', resolver); });
  await servidor.cerrar();
}

async function capturarEstatico() {
  await conNavegador(async ({ origen, cdp }) => {
    const perfil = { ancho: 1280, alto: 720, dpr: 1, movil: false, cpu: 1 };
    // Con --etiqueta n se escribe estatico/colibri-n.png (la imagen fija de la N); los --param mandan sobre los de abajo.
    const destino = path.join(SALIDA, 'estatico', `colibri${valor('etiqueta', '') ? `-${valor('etiqueta', '')}` : ''}.png`);
    const r = await ejecutar(cdp, perfil, direccion(origen, { modelo: 'colibri_B_heroe_laca', calidad: 'alto', vista: 'heroe', panel: 0 }), { captura: destino });
    console.log(`estático: ${r.captura.fichero} ${r.captura.ancho}×${r.captura.alto} ${r.captura.bytes} B · WebGL ${r.medidas?.webgl?.renderizador} · consola ${r.consola.errores.length} errores`);
    if (r.consola.errores.length) { console.error(r.consola.errores.join('\n')); process.exitCode = 1; }
  });
}

async function compararColor() {
  const entornos = lista('entornos', 'estudio,sala');
  const tonos = lista('tonos', 'ninguno,aces,agx,neutral');
  const materiales = lista('materiales', 'glb');
  const guardar = new Set(lista('capturar', tiene('borrador') ? 'todas' : ''));
  const ref = JSON.parse(await fs.readFile(REFERENCIA_BLENDER, 'utf8'))['laca+azul'];
  const perfil = { ancho: 640, alto: 360, dpr: 1, movil: false, cpu: 1 };
  const filas = [];
  let webgl = null;
  await conNavegador(async ({ origen, cdp, info }) => {
    for (const material of materiales) for (const entorno of entornos) for (const tono of tonos) {
      const clave = `${entorno}:${tono}${material === 'glb' ? '' : `:${material}`}`;
      const conCaptura = guardar.has('todas') || guardar.has(clave);
      const r = await ejecutar(cdp, perfil, direccion(origen, { modelo: valor('modelo', 'colibri_B_heroe_laca'), material, calidad: 'alto', vista: 'heroe', panel: 0, imagen: 1, entorno, tono }), {
        captura: conCaptura ? path.join(SALIDA, 'capturas', `color-${clave.replaceAll(':', '-')}.png`) : null,
      });
      webgl ??= r.medidas?.webgl ?? null;
      const im = r.medidas?.imagen;
      const fila = {
        clave, material, entorno, mapeo_de_tonos: tono,
        exposicion: r.medidas?.configuracion.exposicion, intensidad_entorno: r.medidas?.configuracion.intensidad_entorno,
        imagen: im ?? null,
        diferencia_con_blender: im ? {
          L_media_objeto: +(im.L_media_objeto - ref.L_media_objeto).toFixed(3),
          objeto_fundido_pct: +(im.objeto_fundido_pct - ref.objeto_fundido_pct).toFixed(1),
          encuadre_vacio_pct: +(im.encuadre_vacio_pct - ref.encuadre_vacio_pct).toFixed(1),
        } : null,
        consola: r.consola, captura: r.captura,
      };
      filas.push(fila);
      console.log(`${clave}: L ${im?.L_media_objeto} (Blender ${ref.L_media_objeto}) · fundido ${im?.objeto_fundido_pct} % (${ref.objeto_fundido_pct}) · vacío ${im?.encuadre_vacio_pct} % (${ref.encuadre_vacio_pct}) · color ${im?.color_medio_objeto} · consola ${r.consola.errores.length} errores`);
    }
    await escribirJson(`${hoy()}-color${valor('etiqueta', '') ? `-${valor('etiqueta', '')}` : ''}.json`, {
      encargo: 'ES-0021',
      fecha: new Date().toISOString(),
      que_es: 'Plano héroe 16:9 a 640×360 con la cámara de Blender, medido con las definiciones de malla_comun.medir. Compara estadísticas de la imagen, no píxel a píxel.',
      ...categoria(perfil, webgl),
      nota_color: 'Aunque el dibujado sea por software, los valores de imagen dependen del sombreador, no de la velocidad; aun así no se han contrastado con una GPU real.',
      webgl,
      navegador: info,
      referencia_blender: { archivo: 'lab/l1-colibri/renders/malla-apariencia/heroes-medidas-16x9.json', clave: 'laca+azul', ...ref, nota: 'Cycles, 32 muestras, vista AgX; ventosas en azul vivo (aquí todo el colibrí lleva un único material).' },
      filas,
    });
  });
}

/** GLB mínimo (un triángulo) generado en memoria; `cambiar` altera su JSON antes de empaquetarlo. */
function glbDePrueba(cambiar) {
  const json = {
    asset: { version: '2.0' },
    scene: 0,
    scenes: [{ nodes: [0] }],
    nodes: [{ mesh: 0 }],
    meshes: [{ primitives: [{ attributes: { POSITION: 0 } }] }],
    accessors: [{ bufferView: 0, componentType: 5126, count: 3, type: 'VEC3', min: [0, 0, 0], max: [1, 1, 0] }],
    bufferViews: [{ buffer: 0, byteLength: 36 }],
    buffers: [{ byteLength: 36 }],
  };
  cambiar(json);
  let texto = Buffer.from(JSON.stringify(json), 'utf8');
  texto = Buffer.concat([texto, Buffer.alloc((4 - (texto.length % 4)) % 4, 0x20)]);
  const binario = Buffer.alloc(36);
  [0, 0, 0, 1, 0, 0, 0, 1, 0].forEach((v, i) => binario.writeFloatLE(v, i * 4));
  const cabecera = Buffer.alloc(12);
  cabecera.writeUInt32LE(0x46546c67, 0);
  cabecera.writeUInt32LE(2, 4);
  cabecera.writeUInt32LE(12 + 8 + texto.length + 8 + binario.length, 8);
  const bloque = (tipo, datos) => {
    const c = Buffer.alloc(8);
    c.writeUInt32LE(datos.length, 0);
    c.writeUInt32LE(tipo, 4);
    return Buffer.concat([c, datos]);
  };
  return Buffer.concat([cabecera, bloque(0x4e4f534a, texto), bloque(0x004e4942, binario)]);
}

async function comprobar() {
  const escritorio = PERFILES.escritorio;
  const pruebas = [];
  const anotar = (nombre, ok, detalle) => {
    pruebas.push({ nombre, ok: Boolean(ok), detalle });
    console.log(`${ok ? 'OK   ' : 'FALLA'} ${nombre} · ${typeof detalle === 'string' ? detalle : JSON.stringify(detalle)}`);
  };
  const leerEstatico = `(() => { const i = document.getElementById('estatico-img'); return {
    modo: window.__medidas?.modo, motivo: window.__medidas?.motivo, figura_visible: !document.getElementById('estatico').hidden,
    imagen_cargada: i.complete && i.naturalWidth > 0, ancho_natural: i.naturalWidth, texto_alternativo: i.alt.length,
    lienzos: document.querySelectorAll('canvas').length, three_importado: performance.getEntriesByType('resource').some((e) => e.name.includes('three.module')) }; })()`;
  let info;

  await conNavegador(async (n) => {
    info = n.info;
    const { origen, cdp } = n;

    // 1 · alternativa estática pedida
    let p = await abrirPagina(cdp, escritorio);
    await p.ir(direccion(origen, { estatico: 1 }));
    await p.esperar('window.__listo === true', 20000);
    await p.esperar(`document.getElementById('estatico-img').complete`, 10000);
    let e = await p.evaluar(leerEstatico);
    anotar('estatico-pedido', e.modo === 'estatico' && e.figura_visible && e.imagen_cargada && e.texto_alternativo > 20 && e.lienzos === 0 && !e.three_importado && !p.consola.errores.length, { ...e, consola: p.consola });
    await p.cerrar();

    // 2 · movimiento reducido: sin giro, tampoco durante la prueba
    p = await abrirPagina(cdp, escritorio, { movimientoReducido: true });
    await p.ir(direccion(origen, { auto: 1, calidad: 'bajo' }));
    await p.esperar('window.__listo === true');
    e = await p.evaluar(`({ giro_en_prueba: window.__medidas.prueba.giro, estado: window.__estado(), casilla_desactivada: document.getElementById('c-giro').disabled, nota: document.getElementById('giro-nota').textContent })`);
    anotar('movimiento-reducido', e.giro_en_prueba === false && e.estado.giro_modelo === 0 && e.estado.movimiento_reducido && e.casilla_desactivada && !p.consola.errores.length, { ...e, consola: p.consola });
    await p.cerrar();

    // 3 · teclado: se llega al lienzo con Tab, foco visible y las flechas orbitan
    p = await abrirPagina(cdp, escritorio);
    await p.ir(direccion(origen, { calidad: 'bajo' }));
    await p.esperar('window.__listo === true');
    let tabuladores = 0;
    while (tabuladores < 40 && (await p.evaluar('document.activeElement?.id')) !== 'lienzo') {
      await p.tecla('Tab', { vk: 9 });
      tabuladores++;
    }
    const foco = await p.evaluar(`(() => { const c = document.getElementById('lienzo'); const s = getComputedStyle(c); return {
      enfocado: document.activeElement === c, foco_visible: c.matches(':focus-visible'), contorno: s.outlineStyle + ' ' + s.outlineWidth + ' ' + s.outlineColor,
      etiqueta: c.getAttribute('aria-label'), descripcion: document.getElementById(c.getAttribute('aria-describedby'))?.textContent.length ?? 0 }; })()`);
    const antes = await p.evaluar('window.__estado()');
    await p.tecla('ArrowLeft', { vk: 37 });
    await p.tecla('ArrowUp', { vk: 38 });
    const girado = await p.evaluar('window.__estado()');
    await p.tecla('+', { code: 'Equal', vk: 187, texto: '+' });
    const cerca = await p.evaluar('window.__estado()');
    await p.tecla('Home', { vk: 36 });
    const vuelta = await p.evaluar('window.__estado()');
    const casi = (a, b) => Math.abs(a - b) < 1e-6;
    anotar('teclado', foco.enfocado && foco.foco_visible && !foco.contorno.startsWith('none') && foco.etiqueta && foco.descripcion > 20
      && !casi(antes.azimut, girado.azimut) && !casi(antes.polar, girado.polar) && cerca.distancia < girado.distancia
      && casi(vuelta.azimut, antes.azimut) && casi(vuelta.distancia, antes.distancia) && !p.consola.errores.length,
    { tabuladores_hasta_el_lienzo: tabuladores, foco, azimut: [antes.azimut, girado.azimut, vuelta.azimut], polar: [antes.polar, girado.polar], distancia: [girado.distancia, cerca.distancia, vuelta.distancia], consola: p.consola });

    // 3b · el visor rechaza GLB con recursos externos (GLB de prueba generados en memoria)
    const PNG_1X1 = 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==';
    const conImagen = (uri) => (j) => {
      j.images = [{ uri }];
      j.textures = [{ source: 0 }];
      j.materials = [{ pbrMetallicRoughness: { baseColorTexture: { index: 0 } } }];
      j.meshes[0].primitives[0].material = 0;
    };
    const casos = [
      ['autocontenido', true, () => {}],
      ['imagen-data', true, conImagen(`data:image/png;base64,${PNG_1X1}`)],
      ['imagen-http-externa', false, conImagen('http://recurso-externo.invalid/textura.png')],
      ['bufer-https-externo', false, (j) => { j.buffers.push({ uri: 'https://recurso-externo.invalid/datos.bin', byteLength: 4 }); }],
      ['bufer-relativo', false, (j) => { j.buffers.push({ uri: '../medir.mjs', byteLength: 4 }); }],
      ['imagen-relativa', false, conImagen('otra-carpeta/textura.png')],
    ];
    const resultados = [];
    for (const [nombre, debeAceptarse, cambiar] of casos) {
      const r = await p.evaluar(`window.__probarGlb(${JSON.stringify(glbDePrueba(cambiar).toString('base64'))})`);
      resultados.push({ caso: nombre, debe_aceptarse: debeAceptarse, ...r });
    }
    await pausa(300);
    anotar('glb-sin-recursos-externos',
      resultados.every((r) => r.aceptado === r.debe_aceptarse && r.urls_bloqueadas.length === 0) && p.peticionesExternas.length === 0 && !p.consola.errores.length,
      { casos: resultados, peticiones_fuera_de_127_0_0_1: p.peticionesExternas, consola: p.consola });

    // 3c · cambiar de modelo libera geometrías, texturas y esqueletos: tras dos vueltas por un GLB
    //      con textura y otro con esqueleto, los contadores vuelven a los de la primera vez.
    const ronda = ['colibri_B_lejano.glb', 'colibri_B_heroe_normal.glb', 'colibri_rig_heroe.glb'];
    const cuentas = [];
    for (const archivo of [...ronda, ...ronda, ronda[0]]) {
      await p.evaluar(`(() => { const s = document.getElementById('c-modelo'); s.value = ${JSON.stringify(archivo)}; s.dispatchEvent(new Event('change')); })()`);
      const cargado = await p.esperar(`window.__estado().modelo === ${JSON.stringify(archivo)}`, 30000);
      await pausa(400); // unos cuadros dibujados con el modelo nuevo
      cuentas.push({ archivo, cargado, ...(await p.evaluar('window.__estado().memoria_gpu')) });
    }
    const igual = (a, b) => a.geometrias === b.geometrias && a.texturas === b.texturas;
    anotar('cambio-de-modelo-libera-recursos',
      cuentas.every((c) => c.cargado) && [0, 1, 2].every((i) => igual(cuentas[i], cuentas[i + 3])) && igual(cuentas[0], cuentas[6]) && !p.consola.errores.length,
      { cuentas, nota: 'renderer.info.memory: geometrías y texturas vivas en la GPU según Three.js; no es memoria en bytes.', consola: p.consola });

    // 3d · los trajes por piezas (ES-0026) devuelven lo que crean: alternar N con transmisión real
    //      (materiales parcheados, atributo aHondo y núcleo generado) y laca deja los mismos contadores.
    {
      const t = await abrirPagina(cdp, escritorio);
      await t.ir(direccion(origen, { modelo: 'colibri_v2r2_heroe', material: 'n', transmision: 'real', entorno: 'experiencia', calidad: 'alto' }));
      await t.esperar('window.__listo === true');
      const vueltas = [];
      for (const material of ['n', 'laca', 'n', 'laca', 'n']) {
        await t.evaluar(`(() => { const s = document.getElementById('c-material'); s.value = ${JSON.stringify(material)}; s.dispatchEvent(new Event('change')); })()`);
        await t.esperar(`window.__estado().material === ${JSON.stringify(material)}`, 30000);
        await pausa(400);
        vueltas.push({ material, ...(await t.evaluar('window.__estado().memoria_gpu')), ...(await t.evaluar('(() => { const m = (window.__publicar(), window.__medidas); return { apariencia: m.configuracion.apariencia, programas: m.renderer_info.programas }; })()')) });
      }
      const [n1, l1, n2, l2, n3] = vueltas;
      anotar('trajes-liberan-recursos',
        igual(n1, n2) && igual(n2, n3) && igual(l1, l2) && n1.geometrias === l1.geometrias + 1
        && n1.apariencia.nucleos_generados === 1 && n1.apariencia.vertices_de_union > 0 && !t.consola.errores.length,
        { vueltas, nota: 'Con transmisión real la N añade una geometría (el núcleo generado) que desaparece al cambiar de traje.', consola: t.consola });
      await t.cerrar();
    }

    // 3e · imagen fija de la N: con ?estatico=1&material=n se muestra estatico/colibri-n.png, sin cargar Three.js
    {
      const t = await abrirPagina(cdp, escritorio);
      await t.ir(direccion(origen, { estatico: 1, material: 'n', entorno: 'experiencia' }));
      await t.esperar('window.__listo === true', 20000);
      await t.esperar(`document.getElementById('estatico-img').complete`, 10000);
      const f = await t.evaluar(leerEstatico);
      const src = await t.evaluar(`document.getElementById('estatico-img').getAttribute('src')`);
      anotar('estatico-de-la-n', f.modo === 'estatico' && f.figura_visible && f.imagen_cargada && src === 'estatico/colibri-n.png' && f.texto_alternativo > 20 && f.lienzos === 0 && !f.three_importado && !t.consola.errores.length, { ...f, src, consola: t.consola });
      await t.cerrar();
    }

    // 4 · el 3D no retrasa la primera pintura (misma página)
    e = await p.evaluar('window.__medidas.pagina');
    const fcp = e.pintura['first-contentful-paint'];
    anotar('primera-pintura-antes-del-3d', typeof fcp === 'number' && fcp <= e.importacion_3d_inicio_ms, { first_contentful_paint_ms: fcp ?? null, importacion_3d_inicio_ms: e.importacion_3d_inicio_ms, nota: 'La importación de Three.js empieza después de la primera pintura con contenido.' });
    await p.cerrar();
  });

  // 5 · navegador sin WebGL (otra instancia de Chromium con las API 3D apagadas)
  await conNavegador(async ({ origen, cdp }) => {
    const p = await abrirPagina(cdp, escritorio);
    await p.ir(direccion(origen, {}));
    await p.esperar('window.__listo === true', 20000);
    await p.esperar(`document.getElementById('estatico-img').complete`, 10000);
    const e = await p.evaluar(leerEstatico);
    anotar('sin-webgl', e.modo === 'estatico' && e.motivo === 'sin-webgl' && e.figura_visible && e.imagen_cargada && e.lienzos === 0 && !e.three_importado && !p.consola.errores.length, { ...e, consola: p.consola, como: 'Chromium con --disable-3d-apis' });
    await p.cerrar();
  }, ['--disable-3d-apis']);

  // 6 · el servidor no sirve enlaces simbólicos que apunten fuera de la carpeta
  {
    const servidor = await levantarServidor();
    const carpeta = path.join(RAIZ, 'borrador');
    const enlace = path.join(carpeta, 'enlace-de-prueba.json');
    try {
      await fs.mkdir(carpeta, { recursive: true });
      await fs.rm(enlace, { force: true });
      await fs.symlink(REFERENCIA_BLENDER, enlace); // destino real: ../renders/…, fuera del visor
      const estado = async (ruta) => (await fetch(servidor.origen + ruta)).status;
      const r = {
        enlace_hacia_fuera: await estado('/borrador/enlace-de-prueba.json'),
        archivo_normal: await estado('/index.html'),
        puntos_codificados: await estado('/%2e%2e/renders/malla-apariencia/heroes-medidas-16x9.json'),
        inexistente: await estado('/no-existe.txt'),
      };
      anotar('servidor-sin-enlaces-hacia-fuera', r.enlace_hacia_fuera === 403 && r.archivo_normal === 200 && r.puntos_codificados !== 200 && r.inexistente === 404,
        { codigos_http: r, destino_del_enlace: path.relative(RAIZ, REFERENCIA_BLENDER) });
    } finally {
      await fs.rm(enlace, { force: true });
      await servidor.cerrar();
    }
  }

  // 6b · el servidor de medición real (--servir) solo guarda JSON del visor enviado desde su propio origen
  {
    const servidor = await levantarServidor({ recibir: true });
    const normal = await levantarServidor();
    const enviar = (origenServidor, cabeceras, cuerpo) => new Promise((resolver, rechazar) => {
      const pet = http.request(`${origenServidor}/resultado`, { method: 'POST', headers: cabeceras }, (res) => {
        let texto = '';
        res.on('data', (d) => { texto += d; });
        res.on('end', () => { let datos = null; try { datos = JSON.parse(texto); } catch { /* sin cuerpo JSON */ } resolver({ codigo: res.statusCode, datos }); });
      });
      pet.on('error', rechazar);
      pet.end(cuerpo);
    });
    const valido = JSON.stringify({ modo: '3d', webgl: { renderizador: 'prueba de --comprobar' }, calidad: { nivel: 'bajo' } });
    const json = { 'Content-Type': 'application/json' };
    let guardado = null;
    try {
      const bueno = await enviar(servidor.origen, { ...json, Origin: servidor.origen }, valido);
      guardado = bueno.datos?.archivo ? path.join(SALIDA, bueno.datos.archivo) : null;
      const r = {
        mismo_origen: bueno.codigo,
        archivo_escrito: guardado ? Boolean(await fs.stat(guardado).catch(() => null)) : false,
        otro_origen: (await enviar(servidor.origen, { ...json, Origin: 'http://otra-pagina.invalid' }, valido)).codigo,
        sin_origen: (await enviar(servidor.origen, json, valido)).codigo,
        texto_plano: (await enviar(servidor.origen, { 'Content-Type': 'text/plain', Origin: servidor.origen }, valido)).codigo,
        json_ajeno: (await enviar(servidor.origen, { ...json, Origin: servidor.origen }, '{"hola":1}')).codigo,
        servidor_normal: (await enviar(normal.origen, { ...json, Origin: normal.origen }, valido)).codigo,
      };
      anotar('servidor-de-medicion-real', r.mismo_origen === 200 && r.archivo_escrito && r.otro_origen === 403 && r.sin_origen === 403
        && r.texto_plano === 415 && r.json_ajeno === 400 && r.servidor_normal === 405, { codigos_http: r, nota: 'El archivo de prueba se borra al terminar.' });
    } finally {
      if (guardado) await fs.rm(guardado, { force: true });
      await servidor.cerrar();
      await normal.cerrar();
    }
  }

  // 7 · un fallo justo después de conectar no deja ni proceso ni perfil temporal
  {
    let limpieza = null;
    let mensaje = null;
    try {
      const n = await lanzarChromium([], { falloSimulado: true });
      await n.cerrar();
    } catch (error) {
      limpieza = error.limpieza ?? null;
      mensaje = error.message;
    }
    let vivo = null;
    if (limpieza?.pid) { try { process.kill(limpieza.pid, 0); vivo = true; } catch { vivo = false; } }
    anotar('chromium-se-limpia-si-falla', limpieza?.proceso_terminado === true && limpieza?.perfil_borrado === true && vivo === false,
      { fallo: mensaje, ...limpieza, proceso_sigue_vivo: vivo });
  }

  await escribirJson(`${hoy()}-comprobaciones.json`, {
    encargo: 'ES-0021 y ES-0026',
    fecha: new Date().toISOString(),
    que_es: 'Comprobaciones funcionales en Chromium sin pantalla. No incluyen lector de pantalla ni pruebas con personas.',
    navegador: info,
    pruebas,
  });
  if (pruebas.some((x) => !x.ok)) process.exitCode = 1;
}

// ───────────────────────────── principal ─────────────────────────────

const erroresDeUso = validarArgumentos();
if (tiene('help') || args.includes('-h')) {
  console.log(USO);
} else if (erroresDeUso.length) {
  console.error(`${erroresDeUso.join('\n')}\n\n${USO}`);
  process.exitCode = 2;
} else try {
  if (tiene('manifiesto')) await generarManifiesto();
  else if (tiene('inspeccionar')) await inspeccionar(valor('inspeccionar', ''));
  else if (tiene('laminas')) await capturarLaminas();
  else if (tiene('servir')) await servir();
  else if (tiene('estatico')) await capturarEstatico();
  else if (tiene('color')) await compararColor();
  else if (tiene('comprobar')) await comprobar();
  else await medirMatriz();
} catch (error) {
  console.error(error.stack ?? error);
  process.exitCode = 1;
}

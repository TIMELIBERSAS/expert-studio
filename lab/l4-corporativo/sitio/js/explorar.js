// El ecosistema en HTML: un enlace por entrada del catálogo, la ficha de la abierta y la lista del
// botón «Productos». Funciona con teclado, lector de pantalla y sin WebGL; la escena solo coloca
// estos mismos enlaces encima de su cúpula. El comportamiento es el de la especificación de ES-0049.
import { ESTADOS, TIPOS, enlaceDe } from './catalogo.js';
import { visibles } from './disposicion.js';

function nodo(etiqueta, clase, texto) {
  const n = document.createElement(etiqueta);
  if (clase) n.className = clase;
  if (texto) n.textContent = texto;
  return n;
}

const esRedondo = (e) => e.tipo === 'capacidad' || e.tipo === 'plataforma';
const estadoDe = (e) => (ESTADOS[e.estado] ? nodo('span', `estado e-${e.estado}`, ESTADOS[e.estado]) : null);
const poner = (padre, ...hijos) => padre.append(...hijos.filter(Boolean));

export function crearExplorador({ entradas, lista, panel, botonPanel, ficha, principal, alAbrir, alCerrar, alEnfocarLugar, alPanel }) {
  const campo = (s) => ficha.querySelector(s);
  const nombre = campo('#ficha-nombre');
  let abierto = null;
  let resaltado = null;

  // ---------- los lugares ----------
  const items = visibles(entradas).map((entrada, i) => {
    const li = nodo('li');
    const enlace = nodo('a', 'lugar');
    enlace.href = `#ecosistema/${entrada.id}`;
    enlace.dataset.id = entrada.id;
    enlace.draggable = false;
    const rotulo = nodo('span', 'rotulo-mundo');
    const datos = nodo('span', 'datos');
    poner(datos, esRedondo(entrada) ? nodo('span', 'clase', TIPOS[entrada.tipo]) : null, estadoDe(entrada));
    rotulo.append(nodo('span', 'nombre', entrada.nombre), datos);
    enlace.append(rotulo);
    if (entrada.frase) {
      const frase = nodo('span', 'frase-corta', entrada.frase);
      frase.setAttribute('aria-hidden', 'true');
      enlace.append(frase);
    }
    li.append(enlace);
    lista.append(li);

    const item = { entrada, i, li, enlace, redondo: esRedondo(entrada) };
    enlace.addEventListener('click', (e) => {
      if (e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      irA(entrada.id);
    });
    enlace.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') resaltado = item; });
    enlace.addEventListener('pointerleave', () => { if (resaltado === item) resaltado = null; });
    enlace.addEventListener('focus', () => {
      if (enlace.matches(':focus-visible')) resaltado = item;
      alEnfocarLugar?.(item);
    });
    enlace.addEventListener('blur', () => { if (resaltado === item) resaltado = null; });
    return item;
  });
  const porId = (id) => items.find((it) => it.entrada.id === id);

  // ---------- la ficha ----------
  function rellenar({ entrada, i }) {
    campo('.clase').textContent = TIPOS[entrada.tipo] || TIPOS.producto;
    campo('.para').textContent = entrada.para_quien || '';
    campo('.para').hidden = !entrada.para_quien;
    nombre.textContent = entrada.nombre;
    campo('.frase').textContent = entrada.frase || '';
    const estado = campo('.estado');
    estado.className = `estado e-${entrada.estado}`;
    estado.textContent = ESTADOS[entrada.estado] || '';
    estado.hidden = !ESTADOS[entrada.estado];
    // Con página propia comprobada se va a ella; sin ella no se finge: se dice y se pregunta.
    const url = enlaceDe(entrada);
    const accion = campo('.conocer');
    campo('.sin-pagina').hidden = Boolean(url);
    accion.href = url || ficha.dataset.preguntar + encodeURIComponent(entrada.nombre);
    accion.textContent = url ? `Conocer ${entrada.nombre}` : `Preguntar por ${entrada.nombre}`;
    accion.classList.toggle('secundario', !url);
    if (url) accion.removeAttribute('target');
    else accion.target = '_blank';
    accion.rel = 'noopener';
    for (const boton of ficha.querySelectorAll('.vecinos button')) {
      const otro = items[(i + Number(boton.dataset.paso) + items.length) % items.length].entrada.nombre;
      boton.querySelector('.v-nombre').textContent = otro;
      boton.setAttribute('aria-label', `${boton.dataset.paso === '1' ? 'Siguiente' : 'Anterior'}: ${otro}`);
      boton.hidden = items.length < 2;
    }
  }

  /** Muestra la ficha. enfocar: lleva el foco del teclado a su nombre. */
  function abrir(id, { enfocar = true } = {}) {
    const item = porId(id);
    if (!item) return false;
    cerrarPanel();
    if (abierto !== item) {
      abierto = item;
      resaltado = null;
      rellenar(item);
      ficha.hidden = false;
      ficha.scrollTop = 0;
      document.body.classList.add('con-ficha');
      principal.inert = true;
      alAbrir?.(item);
    }
    if (enfocar) nombre.focus({ preventScroll: true });
    return true;
  }

  function cerrar({ devolverFoco = true } = {}) {
    if (!abierto) return;
    const antes = abierto;
    abierto = null;
    ficha.hidden = true;
    document.body.classList.remove('con-ficha');
    principal.inert = false;
    alCerrar?.(antes);
    // con un respiro: al volver con Atrás, el navegador mueve el foco después (aviso de ES-0049)
    if (devolverFoco) setTimeout(() => antes.enlace.focus({ preventScroll: true }), 40);
  }

  // ---------- el historial: Atrás cierra la ficha ----------
  function irA(id) {
    if (!porId(id)) return;
    const hash = `#ecosistema/${id}`;
    if (abierto) history.replaceState(history.state, '', hash);
    else if (location.hash !== hash) {
      // si se abre desde otro momento (botón «Productos»), Atrás debe dejar en el ecosistema
      if (location.hash !== '#ecosistema') history.pushState(null, '', '#ecosistema');
      history.pushState({ lugar: true }, '', hash);
    }
    abrir(id);
  }

  function volver() {
    if (!abierto) return;
    if (history.state?.lugar) { history.back(); return; }
    history.replaceState(null, '', '#ecosistema');
    cerrar();
  }

  /** La cámara se fue (un gesto claro o el menú): la ficha se retira sin robar el foco. */
  function soltar() {
    if (!abierto) return;
    history.replaceState(null, '', '#ecosistema');
    cerrar({ devolverFoco: false });
  }

  function paso(d) {
    if (!abierto) return;
    const id = items[(abierto.i + d + items.length) % items.length].entrada.id;
    history.replaceState(history.state, '', `#ecosistema/${id}`);
    abrir(id, { enfocar: false });
  }

  campo('.volver').addEventListener('click', volver);
  for (const boton of ficha.querySelectorAll('.vecinos button')) {
    boton.addEventListener('click', () => paso(Number(boton.dataset.paso)));
  }

  // ---------- «Productos»: todo, desde cualquier momento ----------
  function pintarPanel() {
    const grupos = [
      ['Productos', items.filter((it) => it.entrada.tipo !== 'capacidad')],
      ['También funcionan solas', items.filter((it) => it.entrada.tipo === 'capacidad')],
    ];
    for (const [titulo, suyos] of grupos) {
      if (!suyos.length) continue;
      const ul = nodo('ul');
      for (const { entrada } of suyos) {
        const li = nodo('li');
        const quien = nodo('span', 'quien');
        poner(quien, nodo('span', 'nombre', entrada.nombre), estadoDe(entrada));
        const ver = nodo('a', 'ver', 'Ver');
        ver.href = `#ecosistema/${entrada.id}`;
        ver.setAttribute('aria-label', `Ver ${entrada.nombre}`);
        ver.addEventListener('click', (e) => {
          e.preventDefault();
          cerrarPanel();
          irA(entrada.id);
        });
        li.append(quien, ver);
        const url = enlaceDe(entrada);
        if (url) {
          const ir = nodo('a', 'ir', 'Ir a la página');
          ir.href = url;
          ir.rel = 'noopener';
          ir.setAttribute('aria-label', `Ir a la página de ${entrada.nombre}`);
          li.append(ir);
        }
        ul.append(li);
      }
      panel.append(nodo('h2', '', titulo), ul);
    }
  }

  function abrirPanel() {
    panel.hidden = false;
    botonPanel.setAttribute('aria-expanded', 'true');
    alPanel?.(true);
    panel.querySelector('a')?.focus({ preventScroll: true });
  }

  function cerrarPanel(devolverFoco = false) {
    if (panel.hidden) return;
    panel.hidden = true;
    botonPanel.setAttribute('aria-expanded', 'false');
    alPanel?.(false);
    if (devolverFoco) botonPanel.focus({ preventScroll: true });
  }

  pintarPanel();
  botonPanel.hidden = !items.length;
  botonPanel.addEventListener('click', () => (panel.hidden ? abrirPanel() : cerrarPanel(true)));
  addEventListener('pointerdown', (e) => {
    if (!panel.hidden && !panel.contains(e.target) && !botonPanel.contains(e.target)) cerrarPanel();
  }, true);
  panel.addEventListener('focusout', (e) => {
    if (e.relatedTarget && !panel.contains(e.relatedTarget) && e.relatedTarget !== botonPanel) cerrarPanel();
  });

  // ---------- teclado ----------
  /** El lugar más cercano en la dirección de la flecha, según lo que se ve. */
  function vecinoHacia(actual, [dx, dy]) {
    const centro = (it) => {
      const r = it.enlace.getBoundingClientRect();
      return [r.x + r.width / 2, r.y + r.height / 2];
    };
    const [x, y] = centro(actual);
    let mejor = null;
    let nota = Infinity;
    for (const it of items) {
      if (it === actual) continue;
      const [a, b] = centro(it);
      const avance = (a - x) * dx + (b - y) * dy;
      if (avance < 8) continue;
      const desvio = Math.abs((a - x) * dy) + Math.abs((b - y) * dx);
      if (avance + desvio * 2 < nota) {
        nota = avance + desvio * 2;
        mejor = it;
      }
    }
    return mejor;
  }

  // en captura: la cámara respeta lo que aquí ya se atendió (preventDefault)
  addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'Escape') {
      if (!panel.hidden) { e.preventDefault(); cerrarPanel(true); } else if (abierto) { e.preventDefault(); volver(); }
      return;
    }
    const flecha = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] }[e.key];
    if (!flecha) return;
    if (abierto && ficha.contains(e.target)) {
      if (flecha[0]) { e.preventDefault(); paso(flecha[0]); }
      return;
    }
    const actual = items.find((it) => it.enlace === e.target);
    if (!actual) return;
    e.preventDefault();
    vecinoHacia(actual, flecha)?.enlace.focus({ preventScroll: true });
  }, true);

  return {
    items,
    abrir,
    cerrar,
    cerrarPanel,
    volver,
    soltar,
    get abierto() { return abierto; },
    get resaltado() { return resaltado; },
  };
}

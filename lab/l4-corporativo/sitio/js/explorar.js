// El ecosistema en HTML: un botón por entrada del catálogo y la ficha de la elegida.
// Funciona con teclado, lector de pantalla y sin WebGL; la escena solo coloca estos mismos
// botones encima de su mundo.
import { ESTADOS, TIPOS, enlaceDe } from './catalogo.js';

function nodo(etiqueta, clase, texto) {
  const n = document.createElement(etiqueta);
  if (clase) n.className = clase;
  if (texto) n.textContent = texto;
  return n;
}

/** Las capacidades van en su propio grupo; todo lo demás, con los productos. */
export const esCapacidad = (entrada) => entrada.tipo === 'capacidad';

export function crearExplorador({ entradas, productos, capacidades, rotuloCapacidades, ficha, alElegir, alCerrar }) {
  const campo = (s) => ficha.querySelector(s);
  const nombre = campo('h3');
  let elegido = null;
  let resaltado = null;

  // el orden del teclado es el de la pantalla: primero los productos, después las capacidades
  const ordenadas = [...entradas.filter((e) => !esCapacidad(e)), ...entradas.filter(esCapacidad)];
  rotuloCapacidades.hidden = !entradas.some(esCapacidad);

  const items = ordenadas.map((entrada, i) => {
    const li = nodo('li');
    const boton = nodo('button', 'mundo');
    boton.type = 'button';
    boton.dataset.id = entrada.id;
    boton.setAttribute('aria-expanded', 'false');
    boton.setAttribute('aria-controls', ficha.id);
    const rotulo = nodo('span', 'rotulo-mundo');
    rotulo.append(nodo('span', 'nombre', entrada.nombre));
    if (ESTADOS[entrada.estado]) rotulo.append(nodo('span', `estado e-${entrada.estado}`, ESTADOS[entrada.estado]));
    boton.append(rotulo);
    li.append(boton);
    (esCapacidad(entrada) ? capacidades : productos).append(li);

    const item = { entrada, boton, i };
    boton.addEventListener('click', () => elegir(entrada.id));
    boton.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') resaltado = item; });
    boton.addEventListener('pointerleave', () => { if (resaltado === item) resaltado = null; });
    boton.addEventListener('focus', () => { if (boton.matches(':focus-visible')) resaltado = item; });
    boton.addEventListener('blur', () => { if (resaltado === item) resaltado = null; });
    return item;
  });

  function rellenar({ entrada }) {
    campo('.clase').textContent = TIPOS[entrada.tipo] || TIPOS.producto;
    nombre.textContent = entrada.nombre;
    const estado = campo('.estado');
    estado.className = `estado e-${entrada.estado}`;
    estado.textContent = ESTADOS[entrada.estado] || '';
    estado.hidden = !ESTADOS[entrada.estado];
    campo('.para').textContent = entrada.para_quien || '';
    campo('.para').hidden = !entrada.para_quien;
    campo('.frase').textContent = entrada.frase || '';
    // Con página propia comprobada se va a ella; sin ella no se finge: se pregunta por WhatsApp.
    const enlace = enlaceDe(entrada);
    const accion = campo('.conocer');
    accion.href = enlace || ficha.dataset.preguntar + encodeURIComponent(entrada.nombre);
    accion.textContent = enlace ? `Conocer ${entrada.nombre}` : `Preguntar por ${entrada.nombre}`;
    accion.classList.toggle('secundario', !enlace);
    if (enlace) accion.removeAttribute('target');
    else accion.target = '_blank';
    accion.rel = 'noopener';
  }

  /** enfocar: lleva el foco del teclado al nombre de la ficha. */
  function elegir(id, { enfocar = true } = {}) {
    const item = items.find((it) => it.entrada.id === id);
    if (!item) return false;
    elegido?.boton.setAttribute('aria-expanded', 'false');
    elegido = item;
    resaltado = null;
    item.boton.setAttribute('aria-expanded', 'true');
    rellenar(item);
    ficha.hidden = false;
    document.body.classList.add('con-ficha');
    alElegir?.(item);
    if (enfocar) nombre.focus({ preventScroll: true });
    return true;
  }

  function cerrar({ devolverFoco = true } = {}) {
    if (!elegido) return;
    const antes = elegido;
    const teniaFoco = ficha.contains(document.activeElement);
    elegido = null;
    ficha.hidden = true;
    document.body.classList.remove('con-ficha');
    antes.boton.setAttribute('aria-expanded', 'false');
    if (devolverFoco && teniaFoco) antes.boton.focus({ preventScroll: true });
    alCerrar?.(antes);
  }

  const vecino = (paso, opciones) => elegir(items[(elegido.i + paso + items.length) % items.length].entrada.id, opciones);

  campo('.cerrar').addEventListener('click', () => cerrar());
  campo('.antes').addEventListener('click', () => vecino(-1, { enfocar: false }));
  campo('.despues').addEventListener('click', () => vecino(1, { enfocar: false }));
  for (const b of [campo('.antes'), campo('.despues')]) b.hidden = items.length < 2;

  addEventListener('keydown', (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'Escape' && elegido) {
      e.preventDefault();
      cerrar();
      return;
    }
    const paso = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
    if (!paso) return;
    if (elegido && ficha.contains(e.target) && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
      e.preventDefault();
      vecino(paso);
      return;
    }
    const actual = items.find((it) => it.boton === e.target);
    if (actual) {
      e.preventDefault();
      items[(actual.i + paso + items.length) % items.length].boton.focus({ preventScroll: true });
    }
  });

  return {
    items,
    elegir,
    cerrar,
    get elegido() { return elegido; },
    get resaltado() { return resaltado; },
  };
}

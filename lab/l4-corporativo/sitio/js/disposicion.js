// Dónde va cada entrada del ecosistema. Sin dependencias.
// Es el algoritmo de ES-0049 (commit 861a10b) como módulo; solo cambia el `export` y que una entrada
// sin el campo `mostrar` cuenta como visible, igual que al leer el catálogo.
//
//   disponer(entradas, ancho, alto) → { paginas, porPagina, sitios: [{ id, x, y, d, prof, pagina }] }
//
// `ancho`×`alto` es el campo disponible en px CSS (sin cabecera, título ni barra inferior).
// x, y = centro de la cúpula; d = su ancho (alto = d × PROPORCION); debajo va el rótulo (ROTULO px).
// prof: 0 = al fondo, 1 = delante. La página p empieza en x = p × ancho.

const PROPORCION = 0.72;
const ROTULO = 56;
const ANCHO_MINIMO = 128; // ancho mínimo de la zona tocable (cúpula + rótulo)
const TAMANO = { producto: 1, experimental: 0.85, capacidad: 0.6, plataforma: 0.6 };
const ORDEN = { producto: 0, capacidad: 1, plataforma: 2, experimental: 3 };

/** Entradas visibles, productos primero; dentro de cada tipo manda el orden del catálogo. */
function visibles(entradas) {
  return entradas
    .filter((e) => e.mostrar !== false)
    .map((e, i) => [e, i])
    .sort((a, b) => (ORDEN[a[0].tipo] ?? 9) - (ORDEN[b[0].tipo] ?? 9) || a[1] - b[1])
    .map(([e]) => e);
}

/** Cuántas caben en una pantalla sin encimarse. */
function capacidadDe(ancho, alto) {
  const vertical = ancho < alto;
  if (vertical) return Math.max(2, Math.min(10, 2 * Math.floor(alto / 112 - 0.45)));
  const filas = Math.max(1, Math.min(3, Math.floor(alto / 124)));
  const columnas = Math.max(2, Math.min(4, Math.floor(ancho / 170)));
  return filas * columnas;
}

function disponer(entradas, ancho, alto) {
  const lista = visibles(entradas);
  const porPagina = capacidadDe(ancho, alto);
  const paginas = Math.max(1, Math.ceil(lista.length / porPagina));
  const sitios = [];
  for (let p = 0; p < paginas; p++) {
    const grupo = lista.slice(p * porPagina, (p + 1) * porPagina);
    for (const s of ancho < alto ? enVertical(grupo, ancho, alto) : enHorizontal(grupo, ancho, alto)) {
      sitios.push({ ...s, x: s.x + p * ancho, pagina: p });
    }
  }
  return { paginas, porPagina, sitios };
}

function sitio(e, cx, cyCaja, base, prof) {
  const d = Math.max(64, base * (0.74 + 0.26 * prof) * (TAMANO[e.tipo] ?? 1));
  return { id: e.id, x: cx, y: cyCaja - ROTULO / 2, d, prof };
}

/** Cómo quedan n lugares repartidos en `filas`: las de atrás reciben los que sobran. */
function reparto(n, filas, ancho, alto) {
  const cuantas = Array.from({ length: filas }, (_, f) => Math.floor(n / filas) + (f >= filas - (n % filas) ? 1 : 0));
  const paso = ancho / (Math.max(...cuantas) + 0.45);
  const altoFila = alto / filas;
  return { filas, cuantas, paso, altoFila, base: Math.min(paso * 0.88, (altoFila - ROTULO - 8) / PROPORCION, 360) };
}

// Apaisado: filas en profundidad, escalonadas. La primera entrada queda delante.
function enHorizontal(grupo, ancho, alto) {
  const n = grupo.length;
  if (!n) return [];
  // con 3 o más, siempre al menos dos filas (si hay alto); se elige la que deja las cúpulas más grandes
  const tope = Math.max(1, Math.min(3, n, Math.floor(alto / 124)));
  let mejor = reparto(n, n <= 2 ? 1 : Math.min(2, tope), ancho, alto);
  if (n > 2 && tope >= 3) {
    const tres = reparto(n, 3, ancho, alto);
    if (tres.base > mejor.base) mejor = tres;
  }
  const { filas, cuantas, paso, altoFila, base } = mejor;
  const out = [];
  let i = 0;
  cuantas.forEach((k, f) => {
    const prof = filas === 1 ? 1 : 1 - f / (filas - 1);
    // con una sola fila no hay escalón entre filas: lo da la altura de cada una
    const corrimiento = filas === 1 ? 0 : (f % 2 ? -1 : 1) * paso * 0.2;
    for (let j = 0; j < k; j++, i++) {
      const e = grupo[i];
      const altoCaja = Math.max(64, base * (0.74 + 0.26 * prof) * (TAMANO[e.tipo] ?? 1)) * PROPORCION + ROTULO;
      const holgura = Math.max(0, (altoFila - altoCaja) / 2);
      const x = ancho / 2 + (j - (k - 1) / 2) * paso + corrimiento;
      const y = alto - altoFila * (f + 0.5) + (j % 2 ? 0.6 : -0.6) * holgura;
      out.push(sitio(e, x, y, base, filas === 1 ? 1 - 0.35 * (j % 2) : prof));
    }
  });
  return out;
}

// Vertical (teléfono y tableta): hasta 3 en zigzag, una por fila; desde 4, dos columnas desfasadas.
function enVertical(grupo, ancho, alto) {
  const n = grupo.length;
  if (!n) return [];
  if (n <= 3) {
    const altoFila = alto / n;
    const base = Math.min(ancho * 0.72, (altoFila - ROTULO - 8) / PROPORCION, 520);
    const xs = n === 1 ? [0.5] : [0.56, 0.37, 0.62];
    return grupo.map((e, i) => sitio(e, ancho * xs[i], alto - altoFila * (i + 0.5), base, n === 1 ? 1 : 1 - i / (n - 1) * 0.8));
  }
  const filas = Math.ceil(n / 2);
  const altoFila = alto / (filas + (n % 2 ? 0 : 0.45));
  const base = Math.min(ancho * 0.47, (altoFila - ROTULO - 4) / PROPORCION, 340);
  return grupo.map((e, i) => {
    const columna = i % 2;
    const fila = Math.floor(i / 2);
    const prof = filas === 1 ? 1 : 1 - (fila + columna * 0.5) / filas;
    const x = ancho * (columna ? 0.74 : 0.26);
    const y = alto - altoFila * (fila + 0.5 + columna * 0.45);
    return sitio(e, x, y, base, prof);
  });
}

/** Parejas de lugares unidos por un hilo: cada uno con sus dos vecinos más cercanos de su página. */
function hilosEntre(sitios) {
  const pares = new Map();
  for (const a of sitios) {
    sitios
      .filter((b) => b !== a && b.pagina === a.pagina)
      .sort((b, c) => Math.hypot(b.x - a.x, b.y - a.y) - Math.hypot(c.x - a.x, c.y - a.y))
      .slice(0, 2)
      .forEach((b) => pares.set([a.id, b.id].sort().join('|'), [a, b]));
  }
  return [...pares.values()];
}

/** Caja que ocupa un sitio (para comprobar que nada se encima). */
function cajaDe(s) {
  const w = Math.max(s.d, ANCHO_MINIMO);
  return { x: s.x - w / 2, y: s.y - (s.d * PROPORCION) / 2, w, h: s.d * PROPORCION + ROTULO };
}

export { disponer, hilosEntre, cajaDe, visibles, PROPORCION, ROTULO };

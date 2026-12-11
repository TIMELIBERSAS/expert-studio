// Dónde va cada mundo en la pantalla, para cualquier cantidad. Todo en píxeles.
export const ASPECTO = 1.52; // ancho / alto de un mundo
export const ROTULO = 44; // sitio para el nombre y el estado, debajo

/** Devuelve el ancho común de los mundos y el centro de cada uno dentro de `area` {x, y, w, h}. */
export function disponer(n, area, tope = Infinity) {
  if (!n) return { ancho: 0, puestos: [] };
  let mejor = null;
  for (let columnas = 1; columnas <= n; columnas++) {
    const filas = Math.ceil(n / columnas);
    const w = Math.min((area.w / columnas) * 0.92, (area.h / filas - ROTULO) * ASPECTO * 0.94);
    if (!mejor || w > mejor.w + 1) mejor = { filas, w };
  }
  const { filas } = mejor;
  const ancho = Math.max(Math.min(mejor.w, tope), 56);
  const porFila = Array(filas).fill(Math.floor(n / filas));
  // las que sobran van a las filas de fuera (2-1-2): se lee como un lugar y no como una cuadrícula
  const orden = [...porFila.keys()].sort((a, b) => Math.min(a, filas - 1 - a) - Math.min(b, filas - 1 - b) || a - b);
  for (let k = 0; k < n % filas; k++) porFila[orden[k]]++;

  const altoFila = area.h / filas;
  const holgura = Math.max(altoFila - ancho / ASPECTO - ROTULO, 0);
  const puestos = [];
  porFila.forEach((m, j) => {
    const celda = area.w / m;
    const margen = Math.max((celda - ancho) / 2, 0);
    const corre = (j % 2 ? 1 : -1) * Math.min(margen * 0.8, ancho * 0.22);
    for (let k = 0; k < m; k++) {
      const sube = m > 1 ? (k % 2 ? 0.4 : -0.4) * holgura : 0;
      puestos.push({
        x: area.x + celda * (k + 0.5) + corre,
        y: area.y + altoFila * (j + 0.5) - ROTULO / 2 + sube,
      });
    }
  });
  return { ancho, puestos };
}

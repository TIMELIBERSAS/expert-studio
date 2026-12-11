// Dónde está la cámara: 0 descubrir … 3 propósito. El scroll la lleva; un salto la lleva directo.
// Está aparte a propósito: la coreografía se puede cambiar sin tocar la escena.
const suave = (x) => { const t = Math.min(Math.max(x, 0), 1); return t * t * (3 - 2 * t); };
// Cada momento tiene un tramo de reposo (para leer) y uno de viaje hacia el siguiente.
const REPOSO = 0.14;
const VIAJE = 0.72;

export function crearCamara(secciones, { quieto = false } = {}) {
  const ultima = secciones.length - 1;
  let s = 0;
  let salto = null;

  function delScroll() {
    const y = scrollY;
    let i = 0;
    while (i < ultima && y >= secciones[i + 1].offsetTop - 1) i++;
    if (i === ultima) return i;
    const a = secciones[i].offsetTop;
    return i + suave(((y - a) / (secciones[i + 1].offsetTop - a) - REPOSO) / VIAJE);
  }

  /** Va a un momento sin pasar por el scroll de los intermedios, en un tiempo casi constante. */
  function saltar(i, { inmediato = false } = {}) {
    const destino = Math.min(Math.max(i, 0), ultima);
    scrollTo({ top: secciones[destino].offsetTop, behavior: 'instant' });
    if (inmediato || quieto || Math.abs(destino - s) < 0.01) {
      s = destino;
      salto = null;
      return;
    }
    salto = { de: s, a: destino, t: 0, dura: Math.min(1.8, 0.8 + 0.3 * Math.abs(destino - s)) };
  }

  function paso(dt) {
    if (salto) {
      salto.t += dt;
      const f = Math.min(salto.t / salto.dura, 1);
      const e = f < 0.5 ? 4 * f * f * f : 1 - Math.pow(2 - 2 * f, 3) / 2;
      s = salto.de + (salto.a - salto.de) * e;
      if (f >= 1) salto = null;
      return s;
    }
    const meta = delScroll();
    // la cámara tiene peso: alcanza al scroll sin saltos
    s = quieto ? meta : s + (meta - s) * (1 - Math.exp(-dt * 5.5));
    if (Math.abs(meta - s) < 0.0005) s = meta;
    return s;
  }

  // Si la persona mueve la rueda o arrastra durante un salto, manda ella.
  const interrumpir = () => { salto = null; };
  addEventListener('wheel', interrumpir, { passive: true });
  addEventListener('touchmove', interrumpir, { passive: true });

  return {
    paso,
    saltar,
    delScroll,
    /** El momento al que va (si está saltando) o en el que está el scroll. */
    destino: () => (salto ? salto.a : delScroll()),
    get s() { return s; },
  };
}

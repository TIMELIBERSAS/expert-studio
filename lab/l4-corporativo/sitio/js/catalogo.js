// El catálogo es la única fuente de qué hay en el ecosistema: aquí se lee y se limpia.
// Cómo se lee cada estado (contenido/textos.md).
export const ESTADOS = {
  disponible: 'Disponible',
  piloto: 'En piloto',
  en_construccion: 'En construcción',
  prevalidacion: 'En pruebas',
};
export const TIPOS = {
  producto: 'Producto',
  capacidad: 'Capacidad',
  plataforma: 'Plataforma',
  experimental: 'Experimental',
};

/** El enlace de una entrada, solo si es https y alguien comprobó que responde. Si no, no hay botón. */
export function enlaceDe(entrada) {
  if (!entrada.url || !entrada.url_comprobada) return null;
  try {
    const u = new URL(entrada.url);
    return u.protocol === 'https:' ? u.href : null;
  } catch {
    return null;
  }
}

/** Lee catalogo.json; con ?catalogo=nombre lee pruebas/catalogo-nombre.json. */
export async function leerCatalogo(nombre) {
  const prueba = Boolean(nombre && /^[a-z0-9-]{1,40}$/.test(nombre));
  const respuesta = await fetch(prueba ? `pruebas/catalogo-${nombre}.json` : 'catalogo.json', { cache: 'no-cache' });
  if (!respuesta.ok) throw new Error(`Catálogo: HTTP ${respuesta.status}`);
  const datos = await respuesta.json();
  const vistos = new Set();
  const entradas = (datos.entradas || []).filter((e) => {
    if (!e || e.mostrar === false || typeof e.id !== 'string' || typeof e.nombre !== 'string' || vistos.has(e.id)) return false;
    vistos.add(e.id);
    return true;
  });
  return { entradas, provisional: Boolean(datos.provisional), prueba };
}

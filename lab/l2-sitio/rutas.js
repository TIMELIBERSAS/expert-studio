// Los módulos y las hojas se nombran en escena.json. Solo se carga lo que vive dentro de la carpeta
// publicada (la que contiene a esta): una dirección de otro sitio, o de fuera de ella, se rechaza.
const RAIZ = new URL('../', import.meta.url).href;

export function rutaLocal(ruta, base = import.meta.url) {
  const url = new URL(ruta, base).href;
  if (!url.startsWith(RAIZ)) throw new Error(`Ruta fuera del sitio: ${ruta}`);
  return url;
}

// momentos.json nombra las imágenes. Solo se cargan las de la carpeta local/ de esta página.
export function imagenLocal(ruta) {
  if (!/^local\/[\w/.-]+$/.test(ruta) || ruta.includes('..')) throw new Error(`Imagen fuera de la carpeta: ${ruta}`);
  return ruta;
}

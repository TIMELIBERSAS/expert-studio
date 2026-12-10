// Adaptador de la luz de la experiencia de ES-0026 al contrato de luz del sitio.
// SIN PROBAR en esta rama: lab/l1-colibri/visor/luz-experiencia.js llega con la fusión de ES-0026.
// Se escribió leyendo su API (montarLuzExperiencia(renderer, escena, opciones) → { orientar, ponerIntensidad, liberar }).
//
// Se elige con «luz.usar»: "es-0026" en escena.json o con ?luz=es-0026. Si el archivo no está, la
// película avisa por consola y sigue con la luz provisional (lo hace pelicula.js).
//
// «sigue»:
//   "mundo"   la luz queda fija en el espacio, como la diseñó su autor (de lado modela, por detrás recorta).
//   "camara"  gira con la cámara alrededor del colibrí (lo que hacía la luz provisional).
//   "colibri" gira con el rumbo del colibrí: sus emisores están pensados respecto al pico (+X).
// El signo del giro en "camara" y "colibri" está deducido, no visto: comprobarlo al enchufar.

export async function crearLuz({ renderer, escena, ajustes }) {
  const { montarLuzExperiencia } = await import(new URL(ajustes.origen, import.meta.url).href);
  const luz = montarLuzExperiencia(renderer, escena, {
    intensidad: ajustes.intensidad_entorno ?? 1,
    fondo: false, // el fondo lo pone el sitio (luz.fondo)
    tono: true,
  });
  if (ajustes.exposicion !== undefined) renderer.toneMappingExposure = ajustes.exposicion;
  return {
    actualizar(camara, objetivo, rumbo = 0) {
      if (ajustes.sigue === 'camara') luz.orientar(Math.atan2(camara.position.x - objetivo.x, camara.position.z - objetivo.z));
      else if (ajustes.sigue === 'colibri') luz.orientar(-rumbo);
    },
    liberar() { luz.liberar(); },
  };
}

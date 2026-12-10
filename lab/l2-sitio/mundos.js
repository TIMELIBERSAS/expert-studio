// Enchufe de los mundos reales (ES-0035). Los módulos de lab/l2-mundos/ no se editan: lo que hace
// falta para alojarlos junto al colibrí se adapta aquí y queda anotado como petición en TRASPASO.md.
//
// Contrato que se espera de cada módulo (el de los tres TRASPASO de los mundos):
//   crearMundo({ THREE, calidad, movimientoReducido }) → { grupo, actualizar(t, progreso), liberar(), anclajes, presupuesto }
//
// Dos ajustes sobre sus materiales, los dos desactivables por mundo en escena.json («adaptar»):
//  · sin mapeo de tonos: Travel y Operis incluyen el mapeo de tonos del anfitrión y Gastro no. Sus
//    bancos de pruebas no usan ninguno, así que con el AgX del sitio dos se apagaban y uno no.
//  · prueba de profundidad: Travel la trae apagada (se pinta encima de todo); aquí el colibrí opaco
//    tiene que poder taparlo.

import { rutaLocal } from './rutas.js';

/** Lleva la dirección local «vista» a mirar hacia «hacia» (unitarios) y luego alabea alrededor de ella. */
export function orientar(THREE, grupo, vista, hacia, alabeo = 0) {
  const v = new THREE.Vector3(...vista).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(v, hacia);
  if (alabeo) q.premultiply(new THREE.Quaternion().setFromAxisAngle(hacia, alabeo));
  grupo.quaternion.copy(q);
  return grupo;
}

export async function montarMundo({ THREE, def, calidad, movimientoReducido, base }) {
  const { crearMundo } = await import(rutaLocal(def.modulo, base));
  const mod = crearMundo({ THREE, calidad, movimientoReducido });
  const adaptar = def.adaptar ?? {};
  mod.grupo.traverse((o) => {
    for (const m of [].concat(o.material ?? [])) {
      if (adaptar.sin_mapeo_de_tonos !== false) m.toneMapped = false;
      if (adaptar.prueba_de_profundidad !== false) m.depthTest = true;
    }
  });
  const p = mod.presupuesto ?? {};
  return {
    id: def.id,
    mod,
    grupo: mod.grupo,
    presupuesto: {
      triangulos: p.triangulos ?? null,
      puntos: p.puntos ?? null,
      segmentos_de_linea: p.segmentos_de_linea ?? null,
      llamadas_de_dibujo: p.llamadas_de_dibujo ?? null,
    },
    /** Posición de un anclaje del mundo en coordenadas de la escena (los tres módulos lo nombran «nombre» o «id»). */
    anclaje(nombre) {
      const a = (mod.anclajes ?? []).find((x) => (x.nombre ?? x.id) === nombre);
      const local = !a ? new THREE.Vector3()
        : Array.isArray(a.posicion) ? new THREE.Vector3(...a.posicion) : a.posicion.clone();
      mod.grupo.updateMatrixWorld(true);
      return local.applyMatrix4(mod.grupo.matrixWorld);
    },
    tieneAnclaje: (nombre) => (mod.anclajes ?? []).some((x) => (x.nombre ?? x.id) === nombre),
  };
}

// El colibrí: carga del GLB (solo autocontenidos), material del manifiesto y animación POR TIEMPO.
// El scroll solo decide «en reposo» o «volando» y por dónde va; el aleteo, la respiración y el
// despegue corren con el reloj, así que si el visitante se detiene el colibrí sigue vivo.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { exigirAutocontenido, soloMismoOrigen } from '../l1-colibri/visor/glb-seguro.js';

const fijar = THREE.MathUtils.clamp;
const suave = (a, b, x) => { const t = fijar((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const campana = (a, b, x) => Math.sin(Math.PI * fijar((x - a) / (b - a), 0, 1));

function crearMaterial(nombre, d) {
  const m = new THREE.MeshPhysicalMaterial({
    name: `colibri-${nombre}`,
    roughness: d.rugosidad,
    metalness: d.metal,
    clearcoat: d.capa ?? 0,
    clearcoatRoughness: d.rugosidad_capa ?? 0,
    side: d.dos_caras ? THREE.DoubleSide : THREE.FrontSide,
  });
  m.color.setRGB(d.color[0], d.color[1], d.color[2]); // RGB lineal, como en el GLB
  if (d.emision) m.emissive.setRGB(d.emision[0], d.emision[1], d.emision[2]);
  return m;
}

function elegirMaterial(malla, materialGlb, reglas) {
  for (const r of reglas) {
    if (r.malla_contiene && !malla.name.includes(r.malla_contiene)) continue;
    if (r.material_glb && materialGlb?.name !== r.material_glb) continue;
    return r.material;
  }
  return reglas.at(-1).material;
}

function liberar(objeto) {
  objeto.traverse((o) => {
    if (!o.isMesh) return;
    o.geometry.dispose();
    for (const m of [].concat(o.material)) m.dispose();
    if (o.isSkinnedMesh) o.skeleton?.dispose();
  });
}

/**
 * Carga el colibrí del nivel dado. Devuelve { grupo, archivo, bytes, triangulos, clips,
 * actualizar(dt, estado), asentar(volar), liberar() }.
 * estado = { pos, rumbo, cabeceo, alabeo, volar, rapidez, animar, t }.
 */
export async function crearColibri({ manifiesto, nivel, material = null }) {
  const M = manifiesto.colibri;
  const base = new URL(M.base, import.meta.url).href;
  const archivo = M.archivos[nivel] ?? M.archivos.alto;
  const respuesta = await fetch(base + archivo);
  if (!respuesta.ok) throw new Error(`No se pudo descargar ${archivo} (HTTP ${respuesta.status})`);
  const datos = await respuesta.arrayBuffer();
  exigirAutocontenido(datos); // misma puerta que el visor de ES-0021
  const bloqueadas = [];
  const gestor = new THREE.LoadingManager();
  gestor.setURLModifier((url) => soloMismoOrigen(url, bloqueadas));
  const gltf = await new GLTFLoader(gestor).parseAsync(datos, base);

  // Material del manifiesto sobre cada primitiva; los del GLB (gris de modelado) se liberan.
  const materiales = Object.fromEntries(Object.entries(M.material.materiales).map(([k, d]) => [k, crearMaterial(k, d)]));
  let triangulos = 0;
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    const clave = elegirMaterial(o, o.material, M.material.asignacion);
    o.material.dispose?.();
    o.material = materiales[clave];
    o.frustumCulled = false; // la caja de una malla con esqueleto es la de la pose de reposo
    const g = o.geometry;
    triangulos += (g.index ? g.index.count : g.attributes.position.count) / 3;
  });

  // Material enchufable (ES-0026): con «enchufe_es_0026.usar» en el manifiesto o ?material=es-0026,
  // el módulo nombrado ahí viste el modelo con vestir(), encima de lo anterior. Si falla, se queda
  // el material del manifiesto.
  // Las opciones del traje dependen del nivel (p. ej. «capa»), y dos niveles pueden compartir GLB:
  // revestir(nivel) lo reaplica cuando su configuración cambia, liberando el anterior.
  let traje = null;
  let firmaTraje = null;
  let vestirModulo = null;
  const E26 = M.material.enchufe_es_0026;
  const enchufe = material === 'es-0026' || E26?.usar === true ? E26 : null;
  async function revestir(nv) {
    if (!enchufe?.modulo) return false;
    const apariencia = enchufe.apariencia ?? 'n';
    const opciones = enchufe.opciones?.[nv] ?? {};
    const firma = JSON.stringify([apariencia, opciones]);
    if (traje && firma === firmaTraje) return false;
    try {
      vestirModulo ??= (await import(new URL(enchufe.modulo, import.meta.url).href)).vestir;
      traje?.liberar(); // devuelve los materiales del manifiesto y libera los del traje anterior
      traje = null;
      firmaTraje = null;
      traje = vestirModulo(gltf.scene, apariencia, opciones);
      firmaTraje = firma;
      return true;
    } catch (error) {
      console.warn(`No se pudo vestir el colibrí con ${enchufe.modulo}; sigue el material del manifiesto.`, error);
      return false;
    }
  }
  await revestir(nivel);

  // grupo (posición y rumbo del camino) → actitud (cabeceo, alabeo, vaivén) → modelo centrado.
  const grupo = new THREE.Group();
  grupo.name = 'colibri';
  grupo.rotation.order = 'YZX';
  const actitud = new THREE.Group();
  actitud.rotation.order = 'YZX';
  // La caja de una malla con esqueleto se calcula con las matrices de los huesos: hay que tenerlas al día.
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => { if (o.isSkinnedMesh) o.skeleton.update(); });
  const centro = new THREE.Box3().setFromObject(gltf.scene).getCenter(new THREE.Vector3());
  gltf.scene.position.copy(centro).negate().multiplyScalar(M.escala);
  gltf.scene.scale.setScalar(M.escala);
  actitud.add(gltf.scene);
  grupo.add(actitud);

  const mezclador = new THREE.AnimationMixer(gltf.scene);
  const accion = (clave) => {
    const clip = gltf.animations.find((c) => c.name === M.clips[clave]);
    return clip ? mezclador.clipAction(clip).play() : null;
  };
  const A = { reposo: accion('reposo'), aleteo: accion('aleteo'), viaje: accion('desplazamiento') };
  let fase = 0; // 0 = reposo, 1 = en vuelo; avanza con el tiempo, no con el scroll

  function aplicarFase(rapidez) {
    const v = suave(0.35, 1, fase);
    A.reposo?.setEffectiveWeight(A.viaje ? 1 - v : 1);
    A.viaje?.setEffectiveWeight(v);
    A.aleteo?.setEffectiveWeight(suave(0.26, 0.5, fase));
    const escala = THREE.MathUtils.lerp(M.aleteo.escala_despegue, M.aleteo.escala_vuelo, v)
      + Math.min(rapidez * 6, 1) * M.aleteo.escala_extra_por_rapidez * v;
    A.aleteo?.setEffectiveTimeScale(escala);
    return v;
  }

  function actualizar(dt, e) {
    const objetivo = e.volar ? 1 : 0;
    if (!e.animar) fase = objetivo;
    else fase = fijar(fase + Math.sign(objetivo - fase) * dt / M.despegue_s, 0, 1);
    const v = aplicarFase(e.rapidez);
    mezclador.update(e.animar ? dt : 0); // con 0 solo aplica los pesos: la pose queda congelada

    grupo.position.copy(e.pos);
    grupo.rotation.y = -e.rumbo;
    // Despegue legible: se hunde y baja el pico, primera bajada de alas, sube. En reposo queda algo más bajo.
    const vaiven = e.animar ? Math.sin(e.t * (1.2 + v)) * (0.022 + 0.02 * v) : 0;
    actitud.position.y = -0.22 * (1 - suave(0.3, 1, fase)) - 0.07 * campana(0, 0.35, fase) + vaiven;
    actitud.rotation.z = -0.14 * campana(0, 0.35, fase) + 0.17 * campana(0.3, 0.9, fase) + e.cabeceo * v;
    actitud.rotation.x = e.alabeo * v;
    actitud.rotation.y = e.animar ? Math.sin(e.t * 0.37) * 0.05 * (1 - v) : 0;
  }

  /** Pose fija (movimiento reducido o animaciones detenidas desde el principio). */
  function asentar(volar) {
    fase = volar ? 1 : 0;
    aplicarFase(0);
    for (const [clave, a] of [['reposo', A.reposo], ['aleteo', A.aleteo], ['desplazamiento', A.viaje]]) {
      if (a) a.time = (M.pose_fija[clave] ?? 0) * a.getClip().duration;
    }
    mezclador.update(0);
  }

  return {
    grupo,
    archivo,
    bytes: datos.byteLength,
    triangulos: Math.round(triangulos),
    clips: gltf.animations.map((c) => ({ nombre: c.name, duracion_s: Math.round(c.duration * 1000) / 1000 })),
    urls_bloqueadas: bloqueadas,
    get fase() { return fase; },
    /** Al sustituir un colibrí por otro (cambio de nivel) el nuevo hereda la fase: no vuelve a despegar en pleno vuelo. */
    set fase(valor) { fase = fijar(valor, 0, 1); },
    actualizar,
    asentar,
    /** Qué viste ahora mismo: «manifiesto» o el traje de ES-0026 con sus opciones del nivel. */
    get material() { return traje ? `es-0026:${traje.clave ?? ''} ${firmaTraje}` : 'manifiesto'; },
    revestir,
    liberar() {
      traje?.liberar();
      mezclador.stopAllAction();
      mezclador.uncacheRoot(gltf.scene);
      liberar(gltf.scene);
      for (const m of Object.values(materiales)) m.dispose();
    },
  };
}

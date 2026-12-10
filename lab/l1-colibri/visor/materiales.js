// Materiales reconstruidos en Three.js y lectura de lo que trae el GLB.
import * as THREE from 'three';

/**
 * Valores de la laca en el origen (Blender), copiados de
 * lab/l1-colibri/fuentes/lookdev/comun.py (familia «laca») y de AZUL_TINTA.
 * Solo sirven para comparar en el panel; no se usan para pintar.
 */
export const BLENDER_LACA = {
  color: '#0e1b58',
  roughness: 0.55,
  metalness: 0,
  clearcoat: 1,
  clearcoatRoughness: 0.03,
  ior: 1.5, // «Coat IOR» 1,5 en el guion; el IOR de base no se fija allí
  doubleSided: true,
};

/**
 * Recetas de partida. La laca copia el origen de Blender; cristal e híbrido son
 * propuestas de este visor (juicio propio) para investigar, no dirección aprobada.
 * Espesor y distancia de atenuación van en unidades del modelo (el colibrí mide ~0,9).
 */
export const RECETAS = {
  'laca-v1': {
    color: '#0e1b58', roughness: 0.55, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.03,
    ior: 1.5, transmission: 0, thickness: 0, attenuationDistance: 1, attenuationColor: '#ffffff',
  },
  cristal: {
    color: '#e6ecff', roughness: 0.05, metalness: 0, clearcoat: 0, clearcoatRoughness: 0,
    ior: 1.52, transmission: 1, thickness: 0.12, attenuationDistance: 0.1, attenuationColor: '#0b2bb0',
  },
  hibrido: {
    color: '#1a2f8f', roughness: 0.32, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.03,
    ior: 1.5, transmission: 0.45, thickness: 0.2, attenuationDistance: 0.12, attenuationColor: '#0e1b58',
  },
};

/** Controles del panel: clave, rótulo, tipo y rango. */
export const AJUSTES = [
  ['color', 'Color base', 'color'],
  ['roughness', 'Rugosidad', 'rango', 0, 1, 0.01],
  ['clearcoat', 'Capa (clearcoat)', 'rango', 0, 1, 0.01],
  ['clearcoatRoughness', 'Rugosidad de capa', 'rango', 0, 1, 0.01],
  ['transmission', 'Transmisión', 'rango', 0, 1, 0.01],
  ['thickness', 'Espesor', 'rango', 0, 1, 0.01],
  ['ior', 'IOR', 'rango', 1, 2.333, 0.01],
  ['attenuationDistance', 'Distancia de atenuación', 'rango', 0.01, 2, 0.01],
  ['attenuationColor', 'Color de atenuación', 'color'],
];

/**
 * Crea el material reconstruido. Si el nivel de calidad apaga la transmisión, un material
 * transmisivo se sustituye por un opaco del color de atenuación (se marca en userData).
 */
export function crearMaterial(clave, v, { transmision }) {
  const sustituto = !transmision && v.transmission > 0;
  const m = new THREE.MeshPhysicalMaterial({
    name: `reconstruido-${clave}${sustituto ? '-opaco' : ''}`,
    color: sustituto ? v.attenuationColor : v.color,
    roughness: v.roughness,
    metalness: v.metalness,
    clearcoat: sustituto ? Math.max(v.clearcoat, 0.6) : v.clearcoat,
    clearcoatRoughness: v.clearcoatRoughness,
    ior: v.ior,
    transmission: sustituto ? 0 : v.transmission,
    thickness: v.thickness,
    attenuationDistance: v.attenuationDistance,
    attenuationColor: v.attenuationColor,
    side: THREE.DoubleSide,
  });
  m.userData.sustituto_opaco = sustituto;
  return m;
}

const hex = (color) => `#${color.getHexString()}`;

/** Propiedades del material de Three.js tal como han quedado, para el panel y las medidas. */
export function leerMaterial(m) {
  const fisico = Boolean(m.isMeshPhysicalMaterial);
  return {
    nombre: m.name,
    tipo: m.type,
    color: m.color ? hex(m.color) : undefined,
    roughness: m.roughness,
    metalness: m.metalness,
    clearcoat: fisico ? m.clearcoat : undefined,
    clearcoatRoughness: fisico ? m.clearcoatRoughness : undefined,
    ior: fisico ? m.ior : undefined,
    transmission: fisico ? m.transmission : undefined,
    thickness: fisico ? m.thickness : undefined,
    attenuationDistance: fisico && Number.isFinite(m.attenuationDistance) ? m.attenuationDistance : undefined,
    attenuationColor: fisico ? hex(m.attenuationColor) : undefined,
    doubleSided: m.side === THREE.DoubleSide,
    sustituto_opaco: Boolean(m.userData?.sustituto_opaco),
  };
}

/**
 * Sustituto opaco de un material transmisivo del GLB, para los niveles de calidad sin transmisión:
 * toma el color de atenuación (el que daría el volumen) y conserva rugosidad y capa.
 */
export function sustitutoOpaco(original) {
  const m = original.clone();
  m.name = `${original.name}-opaco`;
  m.transmission = 0;
  m.thickness = 0;
  const tinte = original.attenuationColor;
  if (tinte && Number.isFinite(original.attenuationDistance)) m.color.copy(tinte);
  m.userData = { ...original.userData, sustituto_opaco: true };
  return m;
}

/** Lo que el JSON del GLB dice de cada material, sin pasar por Three.js. */
export const leerMaterialesGLB = (json) => (json.materials ?? []).map((_, i) => leerMaterialGLB(json, i));

/** Lo que el JSON del GLB dice del material `indice`. `undefined` = no escrito. */
export function leerMaterialGLB(json, indice = 0) {
  const lista = json.materials ?? [];
  const m = lista[indice];
  if (!m) return { materiales: 0 };
  const pbr = m.pbrMetallicRoughness ?? {};
  const ext = m.extensions ?? {};
  const capa = ext.KHR_materials_clearcoat;
  const vol = ext.KHR_materials_volume;
  const c = pbr.baseColorFactor;
  return {
    materiales: lista.length,
    nombre: m.name,
    extensiones: Object.keys(ext),
    color: c ? hex(new THREE.Color().setRGB(c[0], c[1], c[2])) : undefined,
    color_lineal: c ? c.slice(0, 3) : undefined,
    roughness: pbr.roughnessFactor,
    metalness: pbr.metallicFactor,
    clearcoat: capa?.clearcoatFactor,
    clearcoatRoughness: capa?.clearcoatRoughnessFactor,
    ior: ext.KHR_materials_ior?.ior,
    transmission: ext.KHR_materials_transmission?.transmissionFactor,
    thickness: vol?.thicknessFactor,
    attenuationDistance: vol?.attenuationDistance,
    attenuationColor: vol?.attenuationColor
      ? hex(new THREE.Color().setRGB(...vol.attenuationColor)) : undefined,
    doubleSided: m.doubleSided,
  };
}

// ───────────────────── Apariencias por piezas (ES-0026) ─────────────────────
//
// Nombres estables: «n» (N refinada, base provisional), «laca» (alternativa segura) y «nucleo»
// (núcleo bajo cristal, exploración secundaria). Se aplican con vestir() a cualquier GLB del colibrí
// que conserve los nombres de la malla V2: nodos «ala_*» y materiales «mat_colibri» / «mat_tentaculo».
//
//   import { vestir } from '../visor/materiales.js';
//   const traje = vestir(gltf.scene, 'n', { transmision: 'barata', capa: true });
//   …
//   traje.liberar();   // devuelve los materiales originales y libera lo creado
//
// «Luz interior»: una emisión baja que pesa más donde la superficie mira a la cámara y casi nada en
// el canto. No es un resplandor: es un suelo de color con forma, que no depende de lo que haya
// detrás del colibrí ni de ningún pase extra. En el tentáculo, el atributo «aHondo» (0 en la unión
// con el cuerpo, 1 a partir de ANCHO_UNION) funde la laca del cuerpo con el aspecto de núcleo bajo
// piel, de modo que el cambio de material no dibuja un corte.

/** Azules de la marca (solo lectura, de packages/timeliber-marca/tokens): tinta #0e1b58 y vivo #1245c8. */
const ANCHO_UNION = 0.09; // unidades del modelo (el colibrí mide ~0,9)

export const APARIENCIAS = {
  n: {
    rotulo: 'N refinada (base provisional)',
    cuerpo: {
      base: { color: '#0b1d5c', metalness: 0.45, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.08, emissive: '#10319a', emissiveIntensity: 0.055 },
      interior: { borde: 0.02, centro: 2.0 },
    },
    alas: {
      base: { color: '#0c2168', metalness: 0.35, roughness: 0.36, clearcoat: 1, clearcoatRoughness: 0.1, emissive: '#1238a8', emissiveIntensity: 0.05 },
      interior: { borde: 0.1, centro: 1.4 },
    },
    tentaculo: {
      // Parte de la laca del cuerpo (aHondo = 0) y llega a «hondo» (aHondo = 1).
      base: { color: '#0b1d5c', metalness: 0.45, roughness: 0.4, clearcoat: 1, clearcoatRoughness: 0.08, emissive: '#10319a', emissiveIntensity: 0.055 },
      interior: { borde: 0.02, centro: 2.0 },
      // Sustituto barato: el núcleo es emisión con forma; no hay malla ni pase de transmisión.
      hondo: { color: '#0a1a52', metalness: 0.15, roughness: 0.3, emissive: '#1443c4', emissiveIntensity: 0.26 },
      // Transmisión real: piel de cristal sobre un núcleo generado (copia retraída del tentáculo).
      real: {
        base: { transmission: 1, ior: 1.45, thickness: 0.03, attenuationColor: '#7f9cf2', attenuationDistance: 0.07 },
        hondo: { color: '#e4ebff', metalness: 0, roughness: 0.14, emissive: '#000000', emissiveIntensity: 0 },
        nucleo: {
          retraccion: 0.02, limite: 0.35,
          base: { color: '#113cb0', metalness: 0, roughness: 0.5, emissive: '#1245c8', emissiveIntensity: 0.24 },
          interior: { borde: 0.25, centro: 1.4 },
        },
      },
    },
  },
  laca: {
    rotulo: 'Laca (alternativa segura)',
    cuerpo: { base: { color: '#0f2a80', metalness: 0.4, roughness: 0.46, clearcoat: 1, clearcoatRoughness: 0.06 } },
    alas: { base: { color: '#0f2a80', metalness: 0.4, roughness: 0.46, clearcoat: 1, clearcoatRoughness: 0.06 } },
    tentaculo: { base: { color: '#0f2a80', metalness: 0.4, roughness: 0.46, clearcoat: 1, clearcoatRoughness: 0.06 } },
  },
  nucleo: {
    rotulo: 'Núcleo bajo cristal (secundaria)',
    cuerpo: {
      // Sin transmisión real queda la laca con luz interior marcada.
      base: { color: '#0b1f66', metalness: 0.15, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.06, emissive: '#1443c4', emissiveIntensity: 0.22 },
      interior: { borde: 0.05, centro: 2.4 },
      real: {
        base: { color: '#e4ebff', metalness: 0, roughness: 0.05, clearcoat: 0, emissiveIntensity: 0, transmission: 1, ior: 1.52, thickness: 0.02, attenuationColor: '#a9bbf4', attenuationDistance: 0.06 },
        nucleo: { retraccion: 0.022, limite: 0.35, base: { color: '#113cb0', metalness: 0, roughness: 0.5, emissive: '#1245c8', emissiveIntensity: 0.06 } },
      },
    },
    // Las alas van opacas como en N: el cristal fino se apaga sobre fondo oscuro (visto en ES-0021).
    alas: {
      base: { color: '#0f2c8c', metalness: 0.25, roughness: 0.38, clearcoat: 1, clearcoatRoughness: 0.1, emissive: '#1238a8', emissiveIntensity: 0.1 },
      interior: { borde: 0.2, centro: 1.2 },
    },
    tentaculo: 'cuerpo',
  },
};

const NOMBRES_TENTACULO = new Set(['mat_tentaculo', 'piel', 'cristal-tentaculo']);

/** A qué pieza pertenece una malla del colibrí: 'alas', 'tentaculo', 'nucleo' (el que traiga el GLB) o 'cuerpo'. */
export function parteDe(malla) {
  for (let o = malla; o; o = o.parent) {
    if (/(^|_)ala[_-]/i.test(o.name)) return 'alas'; // «ala_izq» y, en los GLB con esqueleto, «colibri_ala_izq»
    if (/(^|_)nucleo/i.test(o.name)) return 'nucleo';
  }
  const nombre = [].concat(malla.material)[0]?.name ?? '';
  if (/^nucleo/i.test(nombre)) return 'nucleo';
  return NOMBRES_TENTACULO.has(nombre) ? 'tentaculo' : 'cuerpo';
}

const LUZ_INTERIOR_VERTICE = [
  ['#include <common>', '#include <common>\n#ifdef USE_HONDO\n\tattribute float aHondo;\n\tvarying float vHondo;\n#endif'],
  ['#include <begin_vertex>', '#include <begin_vertex>\n#ifdef USE_HONDO\n\tvHondo = aHondo;\n#endif'],
];

const LUZ_INTERIOR_FRAGMENTO = [
  ['#include <common>', `#include <common>
uniform float uInteriorBorde;
uniform float uInteriorCentro;
#ifdef USE_HONDO
	varying float vHondo;
	uniform vec3 uHondoColor;
	uniform vec3 uHondoEmisivo;
	uniform float uHondoRugosidad;
	uniform float uHondoMetal;
#endif`],
  ['#include <color_fragment>', '#include <color_fragment>\n#ifdef USE_HONDO\n\tdiffuseColor.rgb = mix( diffuseColor.rgb, uHondoColor, vHondo );\n#endif'],
  ['#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n#ifdef USE_HONDO\n\troughnessFactor = mix( roughnessFactor, uHondoRugosidad, vHondo );\n#endif'],
  ['#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n#ifdef USE_HONDO\n\tmetalnessFactor = mix( metalnessFactor, uHondoMetal, vHondo );\n#endif'],
  ['#include <emissivemap_fragment>', `#include <emissivemap_fragment>
#ifdef USE_HONDO
	totalEmissiveRadiance = mix( totalEmissiveRadiance, uHondoEmisivo, vHondo );
#endif
	{
		float nvInterior = saturate( dot( normal, normalize( vViewPosition ) ) );
		totalEmissiveRadiance *= mix( uInteriorBorde, 1.0, pow( nvInterior, uInteriorCentro ) );
	}`],
  // La transmisión también se funde: 0 en la unión con el cuerpo, completa en el tentáculo.
  ['#include <transmission_fragment>', `#ifdef USE_HONDO
${THREE.ShaderChunk.transmission_fragment.replace('material.transmission = transmission;', 'material.transmission = transmission * vHondo;')}
#else
#include <transmission_fragment>
#endif`],
];

/** Añade la luz interior (y, si se pide, la fusión «hondo») a un material estándar o físico. */
function conLuzInterior(material, interior, hondo) {
  const uniformes = {
    uInteriorBorde: { value: interior?.borde ?? 1 },
    uInteriorCentro: { value: interior?.centro ?? 1 },
  };
  if (hondo) {
    uniformes.uHondoColor = { value: new THREE.Color(hondo.color) };
    uniformes.uHondoEmisivo = { value: new THREE.Color(hondo.emissive).multiplyScalar(hondo.emissiveIntensity) };
    uniformes.uHondoRugosidad = { value: hondo.roughness };
    uniformes.uHondoMetal = { value: hondo.metalness };
    material.defines = { ...material.defines, USE_HONDO: '' };
  }
  material.userData.luz_interior = { interior: interior ?? null, hondo: hondo ?? null };
  material.onBeforeCompile = (sombreador) => {
    Object.assign(sombreador.uniforms, uniformes);
    for (const [de, a] of LUZ_INTERIOR_VERTICE) sombreador.vertexShader = sombreador.vertexShader.replace(de, a);
    for (const [de, a] of LUZ_INTERIOR_FRAGMENTO) sombreador.fragmentShader = sombreador.fragmentShader.replace(de, a);
  };
  material.customProgramCacheKey = () => 'luz-interior-1';
  return material;
}

/**
 * Atributo «aHondo» del tentáculo: distancia de cada vértice a la unión con el cuerpo (los vértices
 * que coinciden con alguno del cuerpo), pasada por una curva suave de ancho ANCHO_UNION.
 * Si las dos piezas no comparten vértices devuelve 0 y el atributo vale 1 en todo el tentáculo.
 */
function prepararHondo(tentaculo, cuerpo) {
  const g = tentaculo.geometry;
  if (g.getAttribute('aHondo')) return g.userData.vertices_de_union ?? 0;
  const clave = (p, i) => `${Math.round(p.getX(i) * 2e4)},${Math.round(p.getY(i) * 2e4)},${Math.round(p.getZ(i) * 2e4)}`;
  const delCuerpo = new Set();
  const pc = cuerpo?.geometry.getAttribute('position');
  for (let i = 0; i < (pc?.count ?? 0); i++) delCuerpo.add(clave(pc, i));
  const p = g.getAttribute('position');
  const union = [];
  for (let i = 0; i < p.count; i++) if (delCuerpo.has(clave(p, i))) union.push(p.getX(i), p.getY(i), p.getZ(i));
  const hondo = new Float32Array(p.count).fill(1);
  if (union.length) {
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const y = p.getY(i);
      const z = p.getZ(i);
      let d2 = Infinity;
      for (let k = 0; k < union.length; k += 3) {
        const dx = x - union[k];
        const dy = y - union[k + 1];
        const dz = z - union[k + 2];
        d2 = Math.min(d2, dx * dx + dy * dy + dz * dz);
      }
      const t = Math.min(1, Math.sqrt(d2) / ANCHO_UNION);
      hondo[i] = t * t * (3 - 2 * t);
    }
  }
  g.setAttribute('aHondo', new THREE.BufferAttribute(hondo, 1));
  g.userData.vertices_de_union = union.length / 3;
  return g.userData.vertices_de_union;
}

/**
 * Núcleo generado: copia de la malla retraída a lo largo de la normal. La retracción de cada vértice
 * no pasa de `limite` × el grosor local, estimado como la distancia al vértice más cercano que queda
 * «al otro lado» (normal opuesta). Es O(n²): solo para el nivel alto con transmisión real.
 */
function crearNucleo(malla, { retraccion, limite }, material) {
  const g = malla.geometry.clone();
  const p = g.getAttribute('position');
  const n = g.getAttribute('normal');
  const N = p.count;
  const P = new Float32Array(N * 3);
  const Q = new Float32Array(N * 3);
  for (let i = 0; i < N; i++) {
    P.set([p.getX(i), p.getY(i), p.getZ(i)], i * 3);
    Q.set([n.getX(i), n.getY(i), n.getZ(i)], i * 3);
  }
  for (let i = 0; i < N; i++) {
    const a = i * 3;
    let menor = Infinity;
    for (let j = 0; j < N; j++) {
      const b = j * 3;
      if (Q[a] * Q[b] + Q[a + 1] * Q[b + 1] + Q[a + 2] * Q[b + 2] > -0.2) continue;
      const dx = P[b] - P[a];
      const dy = P[b + 1] - P[a + 1];
      const dz = P[b + 2] - P[a + 2];
      if (dx * Q[a] + dy * Q[a + 1] + dz * Q[a + 2] >= 0) continue; // tiene que estar hacia dentro
      const d2 = dx * dx + dy * dy + dz * dz;
      if (d2 < menor) menor = d2;
    }
    const d = Math.min(retraccion, limite * Math.sqrt(menor));
    p.setXYZ(i, P[a] - Q[a] * d, P[a + 1] - Q[a + 1] * d, P[a + 2] - Q[a + 2] * d);
  }
  p.needsUpdate = true;
  g.deleteAttribute('aHondo');
  g.computeBoundingBox();
  g.computeBoundingSphere();
  let nucleo;
  if (malla.isSkinnedMesh) {
    nucleo = new THREE.SkinnedMesh(g, material);
    nucleo.bind(malla.skeleton, malla.bindMatrix);
  } else {
    nucleo = new THREE.Mesh(g, material);
  }
  nucleo.name = `nucleo-generado-${malla.name}`;
  nucleo.position.copy(malla.position);
  nucleo.quaternion.copy(malla.quaternion);
  nucleo.scale.copy(malla.scale);
  nucleo.userData.generado = true;
  return nucleo;
}

function crearMaterialDePieza(nombre, base, { interior, hondo, capa }) {
  const v = { ...base };
  let material;
  if (capa || v.transmission > 0) {
    material = new THREE.MeshPhysicalMaterial({ name: nombre, side: v.transmission > 0 ? THREE.FrontSide : THREE.DoubleSide, ...v });
  } else {
    // Sin capa: sombreador estándar, más barato. La rugosidad baja para conservar algo del brillo de la laca.
    for (const k of ['clearcoat', 'clearcoatRoughness', 'ior', 'transmission', 'thickness', 'attenuationColor', 'attenuationDistance']) delete v[k];
    material = new THREE.MeshStandardMaterial({ name: `${nombre}-sin-capa`, side: THREE.DoubleSide, ...v, roughness: base.roughness * 0.62 });
    if (hondo) hondo = { ...hondo, roughness: hondo.roughness * 0.62 };
  }
  if (interior || hondo) conLuzInterior(material, interior, hondo);
  return material;
}

/**
 * Viste el colibrí con una apariencia por piezas.
 *   raiz         objeto del GLB (gltf.scene)
 *   clave        'n' | 'laca' | 'nucleo'
 *   transmision  'barata' (por defecto: sin pase de transmisión) | 'real' (piel de cristal y núcleo generado)
 *   capa         true (por defecto) usa MeshPhysicalMaterial con capa transparente; false, el estándar
 * Devuelve { clave, transmision, capa, materiales, nucleos, vertices_de_union, nucleo_ms, liberar() }.
 */
export function vestir(raiz, clave, { transmision = 'barata', capa = true } = {}) {
  const A = APARIENCIAS[clave];
  if (!A) throw new Error(`apariencia desconocida: ${clave}`);
  const real = transmision === 'real';
  const mallas = [];
  raiz.traverse((o) => { if (o.isMesh && !o.userData.generado) mallas.push(o); });
  const previos = new Map();
  const ocultos = [];
  const nucleos = [];
  const materiales = new Map(); // un material por pieza
  let verticesDeUnion = null;
  let nucleoMs = 0;

  const receta = (parte) => (typeof A[parte] === 'string' ? A[A[parte]] : A[parte]);
  const materialDe = (parte) => {
    if (materiales.has(parte)) return materiales.get(parte);
    const R = receta(parte);
    const conReal = real && R.real;
    const base = { ...R.base, ...(conReal ? R.real.base : null) };
    const hondo = R.hondo ? { ...R.hondo, ...(conReal ? R.real.hondo : null) } : null;
    const m = crearMaterialDePieza(`${clave}-${parte}${conReal ? '-real' : ''}`, base, { interior: R.interior, hondo, capa: capa || Boolean(conReal) });
    materiales.set(parte, m);
    return m;
  };

  for (const malla of mallas) {
    const parte = parteDe(malla);
    previos.set(malla, malla.material);
    if (parte === 'nucleo') { // el núcleo que traiga el GLB no se usa: el traje genera el suyo
      ocultos.push([malla, malla.visible]);
      malla.visible = false;
      continue;
    }
    malla.userData.pieza = parte;
  }
  for (const malla of mallas) {
    const parte = malla.userData.pieza;
    if (!parte || !previos.has(malla) || !malla.visible) continue;
    const R = receta(parte);
    if (R.hondo) {
      const cuerpo = mallas.find((o) => o.parent === malla.parent && o.userData.pieza === 'cuerpo');
      verticesDeUnion = prepararHondo(malla, cuerpo);
    }
    malla.material = materialDe(parte);
    if (real && R.real?.nucleo) {
      const t0 = performance.now();
      const clavePieza = `nucleo-${parte}`;
      if (!materiales.has(clavePieza)) {
        materiales.set(clavePieza, crearMaterialDePieza(`${clave}-${clavePieza}`, R.real.nucleo.base, { interior: R.real.nucleo.interior, hondo: null, capa: false }));
        materiales.get(clavePieza).roughness = R.real.nucleo.base.roughness;
      }
      const nucleo = crearNucleo(malla, R.real.nucleo, materiales.get(clavePieza));
      malla.parent.add(nucleo);
      nucleos.push(nucleo);
      nucleoMs += performance.now() - t0;
    }
  }

  return {
    clave,
    transmision: real ? 'real' : 'barata',
    capa,
    materiales: [...materiales.values()],
    nucleos,
    vertices_de_union: verticesDeUnion,
    nucleo_ms: Math.round(nucleoMs * 10) / 10,
    liberar() {
      for (const [malla, material] of previos) malla.material = material;
      for (const [malla, visible] of ocultos) malla.visible = visible;
      for (const nucleo of nucleos) { nucleo.parent?.remove(nucleo); nucleo.geometry.dispose(); }
      for (const m of materiales.values()) m.dispose();
    },
  };
}

/** ¿El GLB trae una apariencia propia, o solo el gris neutro del modelado? */
export function traeApariencia(json) {
  return (json.materials ?? []).some((m) => {
    if (m.extensions && Object.keys(m.extensions).length) return true;
    const c = m.pbrMetallicRoughness?.baseColorFactor;
    if (!c) return Boolean(m.pbrMetallicRoughness?.baseColorTexture);
    return !(Math.abs(c[0] - c[1]) < 1e-3 && Math.abs(c[1] - c[2]) < 1e-3);
  });
}

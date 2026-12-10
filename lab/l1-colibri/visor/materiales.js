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
  laca: {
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

/** ¿El GLB trae una apariencia propia, o solo el gris neutro del modelado? */
export function traeApariencia(json) {
  return (json.materials ?? []).some((m) => {
    if (m.extensions && Object.keys(m.extensions).length) return true;
    const c = m.pbrMetallicRoughness?.baseColorFactor;
    if (!c) return Boolean(m.pbrMetallicRoughness?.baseColorTexture);
    return !(Math.abs(c[0] - c[1]) < 1e-3 && Math.abs(c[1] - c[2]) < 1e-3);
  });
}

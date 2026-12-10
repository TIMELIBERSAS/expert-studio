// Entornos de luz generados en local (sin archivos HDR): se dibujan en una escena y se
// prefiltran con PMREMGenerator. Toda la luz del visor es de entorno: no hay luces directas.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// Blender (X, Y, Z con Z arriba) → glTF/Three.js (X, Z, −Y con Y arriba).
const deBlender = (x, y, z) => new THREE.Vector3(x, z, -y);

/**
 * Paneles del esquema «borde-y-clave» de lab/l1-colibri/fuentes/lookdev/comun.py (iluminar):
 * posición respecto al centro del objeto, potencia en vatios de Blender, ancho, alto y color.
 * En Blender son luces de área a ~5 unidades de un objeto de ~3; aquí son emisores vistos desde
 * el centro, es decir, luz «en el infinito»: se conserva la dirección y el tamaño aparente,
 * no la caída con la distancia ni las sombras.
 */
export const PANELES_ESTUDIO = [
  ['borde-izq', [-4.2, 3.6, 1.2], 2600, 3.0, 5.0, [0.80, 0.90, 1.0]],
  ['borde-der', [3.8, 3.8, 2.4], 2000, 3.0, 5.0, [0.80, 0.90, 1.0]],
  ['borde-alto', [0.0, 3.0, 4.5], 1200, 5.0, 2.0, [0.80, 0.90, 1.0]],
  ['principal', [-5.0, -1.6, 1.8], 320, 3.6, 3.6, [1, 1, 1]],
];

/**
 * Radiancia de una luz de área de Blender: potencia / (4·π·área).
 * Sin fuente verificada (regla recordada, no comprobada contra el código de Cycles);
 * por eso el visor expone «Intensidad del entorno» como factor de ajuste.
 */
export const radianciaDePanel = (vatios, ancho, alto) => vatios / (4 * Math.PI * ancho * alto);

/**
 * Factor de calibración medido, no deducido: con ×3 la luma media del objeto en el plano héroe
 * (AgX, exposición 1) queda en 0,213 frente a 0,208 del render de Blender
 * (medidas/*-color.json). Con ×1 quedaba en 0,129. Se aplica a los cuatro paneles por igual.
 */
export const CALIBRACION_ESTUDIO = 3;

function escenaEstudio() {
  const escena = new THREE.Scene();
  // «mundo tenue» a fuerza 0,004: prácticamente negro, con un punto de azul.
  escena.background = new THREE.Color().setRGB(0.001, 0.0012, 0.002);
  for (const [nombre, pos, vatios, ancho, alto, color] of PANELES_ESTUDIO) {
    const L = radianciaDePanel(vatios, ancho, alto) * CALIBRACION_ESTUDIO;
    const material = new THREE.MeshBasicMaterial({
      color: new THREE.Color().setRGB(color[0] * L, color[1] * L, color[2] * L),
    });
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(ancho, alto), material);
    panel.name = nombre;
    panel.position.copy(deBlender(...pos));
    panel.lookAt(0, 0, 0); // la cara emisora (+Z del plano) mira al objeto
    escena.add(panel);
  }
  return escena;
}

function liberarEscena(escena) {
  escena.traverse((o) => {
    o.geometry?.dispose();
    o.material?.dispose();
  });
}

/** Devuelve { clave, textura, liberar() } para el renderizador dado. */
export function crearEntorno(renderer, clave) {
  const pmrem = new THREE.PMREMGenerator(renderer);
  const escena = clave === 'sala' ? new RoomEnvironment() : escenaEstudio();
  const destino = clave === 'sala' ? pmrem.fromScene(escena, 0.04) : pmrem.fromScene(escena, 0, 0.1, 100);
  if (clave === 'sala') escena.dispose?.(); else liberarEscena(escena);
  pmrem.dispose();
  return { clave, textura: destino.texture, liberar: () => destino.dispose() };
}

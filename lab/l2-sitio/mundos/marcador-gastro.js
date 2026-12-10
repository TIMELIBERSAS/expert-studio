// MARCADOR PROVISIONAL del mundo Gastro: tres anillos concéntricos inclinados. No representa nada
// del producto; solo ocupa su lugar hasta que llegue el mundo diseñado.
//
// Enchufe de un mundo (lo que debe exportar el módulo definitivo):
//   crearMundo({ THREE, calidad }) → { grupo, actualizar(t, progreso), liberar() }
//   · calidad: 'alto' | 'medio' | 'bajo'.
//   · grupo: THREE.Object3D centrado en el origen, dentro de un volumen de ±10 unidades; la escena lo coloca.
//   · actualizar(t, progreso): t = segundos de animación (se detiene con el control de animaciones);
//     progreso = revelación 0…1 (0 oculto, 1 presente; la escena lo oculta del todo en 0).
//   · liberar(): geometrías, materiales y texturas propias.
//   · Los materiales deben aceptar niebla (fog) para hundirse en la distancia.

export function crearMundo({ THREE, calidad }) {
  const grupo = new THREE.Group();
  grupo.name = 'mundo-gastro-provisional';
  const segmentos = { alto: 160, medio: 96, bajo: 56 }[calidad] ?? 96;
  const material = new THREE.MeshStandardMaterial({
    color: 0x0a1230, metalness: 0.5, roughness: 0.4, emissive: 0x7f95e0, emissiveIntensity: 0,
  });
  const anillos = [[8.6, 0.1, 0.35, 0.1], [6.1, 0.085, -0.5, 0.7], [3.6, 0.07, 0.9, -0.4]].map(([radio, tubo, x, z]) => {
    const a = new THREE.Mesh(new THREE.TorusGeometry(radio, tubo, 8, segmentos), material);
    a.rotation.set(Math.PI / 2 + x, 0, z);
    grupo.add(a);
    return a;
  });
  // Acento puntual (lima apagado): un único punto en el centro.
  const nucleoMaterial = new THREE.MeshBasicMaterial({ color: 0xb7d46a, transparent: true, opacity: 0 });
  const nucleo = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), nucleoMaterial);
  grupo.add(nucleo);

  return {
    grupo,
    actualizar(t, progreso) {
      const e = progreso * progreso * (3 - 2 * progreso);
      material.emissiveIntensity = 0.75 * e;
      nucleoMaterial.opacity = e;
      grupo.scale.setScalar(0.9 + 0.1 * e);
      anillos[0].rotation.z = 0.1 + t * 0.05;
      anillos[1].rotation.z = 0.7 - t * 0.08;
      anillos[2].rotation.z = -0.4 + t * 0.12;
    },
    liberar() {
      for (const a of anillos) a.geometry.dispose();
      nucleo.geometry.dispose();
      material.dispose();
      nucleoMaterial.dispose();
    },
  };
}

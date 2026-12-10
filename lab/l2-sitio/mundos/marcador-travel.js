// MARCADOR PROVISIONAL del mundo Travel: una retícula cúbica de pequeños volúmenes. No representa
// nada del producto; solo ocupa su lugar. El enchufe está descrito en marcador-gastro.js.

export function crearMundo({ THREE, calidad }) {
  const grupo = new THREE.Group();
  grupo.name = 'mundo-travel-provisional';
  const lado = { alto: 5, medio: 4, bajo: 3 }[calidad] ?? 4;
  const paso = 10.5 / (lado - 1); // la diagonal queda dentro del volumen de ±10
  const material = new THREE.MeshStandardMaterial({
    color: 0x0a1230, metalness: 0.4, roughness: 0.45, emissive: 0x7f95e0, emissiveIntensity: 0,
  });
  const geometria = new THREE.BoxGeometry(0.46, 0.46, 0.46);
  const malla = new THREE.InstancedMesh(geometria, material, lado ** 3);
  const m = new THREE.Matrix4();
  let i = 0;
  for (let x = 0; x < lado; x++) for (let y = 0; y < lado; y++) for (let z = 0; z < lado; z++) {
    m.makeTranslation((x - (lado - 1) / 2) * paso, (y - (lado - 1) / 2) * paso, (z - (lado - 1) / 2) * paso);
    malla.setMatrixAt(i++, m);
  }
  malla.instanceMatrix.needsUpdate = true;
  malla.frustumCulled = false;
  grupo.add(malla);
  const nucleoMaterial = new THREE.MeshBasicMaterial({ color: 0xb7d46a, transparent: true, opacity: 0 });
  const nucleo = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), nucleoMaterial);
  grupo.add(nucleo);
  grupo.rotation.set(0.42, 0.6, 0.18);

  return {
    grupo,
    actualizar(t, progreso) {
      const e = progreso * progreso * (3 - 2 * progreso);
      material.emissiveIntensity = 0.7 * e;
      nucleoMaterial.opacity = e;
      grupo.scale.setScalar(0.9 + 0.1 * e);
      grupo.rotation.y = 0.6 + t * 0.04;
    },
    liberar() {
      geometria.dispose();
      nucleo.geometry.dispose();
      material.dispose();
      nucleoMaterial.dispose();
      malla.dispose();
    },
  };
}

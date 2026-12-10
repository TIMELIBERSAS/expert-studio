// RELACIONES PROVISIONALES: un filamento curvo entre cada par de mundos, con unas pocas motas que
// lo recorren despacio. Es una conexión ARTÍSTICA: no representa ningún flujo de datos entre productos.
//
// Enchufe (lo que debe exportar el módulo definitivo; se cambia en escena.json, «relaciones.modulo»):
//   crearRelaciones({ THREE, puntos, calidad }) → { grupo, actualizar(t, progreso), liberar() }
//   · puntos: THREE.Vector3[] en coordenadas de mundo, uno por mundo, en el orden del viaje.
//   · progreso 0…1: 0 nada; crece mientras el colibrí viaja del primer mundo al final.

export function crearRelaciones({ THREE, puntos, calidad }) {
  const grupo = new THREE.Group();
  grupo.name = 'relaciones-provisionales';
  const divisiones = { alto: 120, medio: 80, bajo: 48 }[calidad] ?? 80;
  const porFilamento = { alto: 10, medio: 6, bajo: 3 }[calidad] ?? 6;
  // Sin niebla: al final son lo que une lo lejano con lo cercano, y deben leerse a cualquier distancia.
  const linea = new THREE.LineBasicMaterial({ color: 0x9db2ff, transparent: true, opacity: 0.7, fog: false });
  const mota = new THREE.PointsMaterial({ color: 0xdfe6ff, size: 2.5, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false, fog: false });

  const centro = puntos.reduce((s, p) => s.add(p), new THREE.Vector3()).multiplyScalar(1 / puntos.length);
  // En el orden del viaje y, al final, el que cierra el conjunto.
  const pares = puntos.map((p, i) => [p, puntos[(i + 1) % puntos.length]]);
  const filamentos = pares.map(([a, b], i) => {
    const medio = a.clone().lerp(b, 0.5);
    const afuera = medio.clone().sub(centro);
    if (afuera.lengthSq() < 1) afuera.set(0, 1, 0);
    const control = medio.addScaledVector(afuera.normalize(), a.distanceTo(b) * 0.16).add(new THREE.Vector3(0, a.distanceTo(b) * 0.07, 0));
    const curva = new THREE.QuadraticBezierCurve3(a, control, b);
    const geometria = new THREE.BufferGeometry().setFromPoints(curva.getPoints(divisiones));
    geometria.setDrawRange(0, 0);
    const hilo = new THREE.Line(geometria, linea);
    hilo.frustumCulled = false;
    const gm = new THREE.BufferGeometry();
    gm.setAttribute('position', new THREE.BufferAttribute(new Float32Array(porFilamento * 3), 3));
    gm.setDrawRange(0, 0);
    const motas = new THREE.Points(gm, mota);
    motas.frustumCulled = false;
    grupo.add(hilo, motas);
    return { curva, geometria, gm, desde: i / pares.length, hasta: (i + 1) / pares.length };
  });
  const v = new THREE.Vector3();

  return {
    grupo,
    actualizar(t, progreso) {
      mota.opacity = 0.8 * Math.min(1, progreso * 3);
      for (const [k, f] of filamentos.entries()) {
        const tramo = Math.min(1, Math.max(0, (progreso - f.desde) / (f.hasta - f.desde)));
        f.geometria.setDrawRange(0, Math.round(tramo * divisiones) + (tramo > 0 ? 1 : 0));
        const pos = f.gm.attributes.position;
        let visibles = 0;
        for (let i = 0; i < porFilamento; i++) {
          // Mitad en un sentido y mitad en el otro: deriva, no «envío».
          const fase = (i + 0.5) / porFilamento + (i % 2 ? -1 : 1) * t * 0.012 * (1 + k * 0.3);
          const u = fase - Math.floor(fase);
          if (u > tramo) continue;
          f.curva.getPoint(u, v);
          pos.setXYZ(visibles++, v.x, v.y, v.z);
        }
        pos.needsUpdate = true;
        f.gm.setDrawRange(0, visibles);
      }
    },
    liberar() {
      for (const f of filamentos) { f.geometria.dispose(); f.gm.dispose(); }
      linea.dispose();
      mota.dispose();
    },
  };
}

// Luz provisional del prototipo. Se sustituye por la de ES-0026 cambiando «luz.modulo» en escena.json.
// Contrato: crearLuz({ THREE, renderer, escena, ajustes }) → { actualizar(camara, objetivo), liberar() }.
//
// Toda la luz es de entorno (sin luces directas ni sombras): cuatro paneles prefiltrados con
// PMREMGenerator. La disposición es la del esquema «borde-y-clave» del visor de ES-0021
// (lab/l1-colibri/visor/entorno.js, PANELES_ESTUDIO), ya pasada a ejes de Three.js: tres bordes
// fríos detrás del sujeto y una clave tenue del lado de la cámara. Como la cámara rodea al colibrí
// 360°, el entorno gira con ella: los bordes quedan siempre detrás del sujeto visto desde la cámara.

const PANELES = [
  // nombre, posición (cámara en +Z, sujeto en el origen), radiancia, ancho, alto, color
  ['borde-izq', [-4.2, 1.2, -3.6], 41, 3.0, 5.0, [0.80, 0.90, 1.0]],
  ['borde-der', [3.8, 2.4, -3.8], 32, 3.0, 5.0, [0.80, 0.90, 1.0]],
  ['borde-alto', [0.0, 4.5, -3.0], 29, 5.0, 2.0, [0.80, 0.90, 1.0]],
  ['clave', [-5.0, 1.8, 1.6], 5.9, 3.6, 3.6, [1, 1, 1]],
];

export function crearLuz({ THREE, renderer, escena, ajustes }) {
  const TONOS = { ninguno: THREE.NoToneMapping, aces: THREE.ACESFilmicToneMapping, agx: THREE.AgXToneMapping, neutral: THREE.NeutralToneMapping };
  const estudio = new THREE.Scene();
  estudio.background = new THREE.Color().setRGB(0.001, 0.0012, 0.002);
  for (const [nombre, pos, L, ancho, alto, c] of PANELES) {
    const panel = new THREE.Mesh(
      new THREE.PlaneGeometry(ancho, alto),
      new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(c[0] * L, c[1] * L, c[2] * L) }),
    );
    panel.name = nombre;
    panel.position.set(pos[0], pos[1], pos[2]);
    panel.lookAt(0, 0, 0);
    estudio.add(panel);
  }
  const pmrem = new THREE.PMREMGenerator(renderer);
  const destino = pmrem.fromScene(estudio, 0, 0.1, 100);
  estudio.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); });
  pmrem.dispose();

  escena.environment = destino.texture;
  escena.environmentIntensity = ajustes.intensidad_entorno ?? 1;
  renderer.toneMapping = TONOS[ajustes.tono] ?? THREE.AgXToneMapping;
  renderer.toneMappingExposure = ajustes.exposicion ?? 1;

  return {
    actualizar(camara, objetivo) {
      if (!ajustes.sigue_a_la_camara) return;
      escena.environmentRotation.y = Math.atan2(camara.position.x - objetivo.x, camara.position.z - objetivo.z);
    },
    liberar() {
      escena.environment = null;
      destino.dispose();
    },
  };
}

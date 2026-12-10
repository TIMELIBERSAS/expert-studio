// Láminas comparativas de ES-0026: cada celda es el propio visor (un iframe con ?panel=0) con sus
// parámetros de URL. Módulo de datos puro: lo importan lamina.html y medir.mjs.
//
// Ángulos de cámara: azimut 0° = lateral (costado derecho), 45° = tres cuartos, 90° = frontal
// (de cara al pico), 270° = posterior. `distancia` 1 = tamaño héroe; 3,2 = pequeño.

const N = { modelo: 'colibri_v2r2_heroe', material: 'n', entorno: 'experiencia', calidad: 'alto' };
const ANGULOS = [['Lateral', 0], ['Tres cuartos', 45], ['Frontal', 90], ['Posterior', 270]];
const TENTACULO = { azimut: 12, distancia: 0.4, objetivo_y: -0.22 };

export const LAMINAS = {
  heroe: {
    titulo: 'N refinada en la luz de la experiencia · plano héroe',
    columnas: 1, ancho: 1200, alto: 700,
    celdas: [{ rotulo: 'Tres cuartos delantero', ...N, azimut: 25, distancia: 0.62 }],
  },
  angulos: {
    titulo: 'N refinada en la luz de la experiencia · tamaño héroe',
    columnas: 2, ancho: 1200, alto: 720,
    celdas: ANGULOS.map(([rotulo, azimut]) => ({ rotulo, ...N, azimut, distancia: 0.62 })),
  },
  pequeno: {
    titulo: 'N refinada en la luz de la experiencia · tamaño pequeño',
    columnas: 4, ancho: 1200, alto: 330,
    celdas: ANGULOS.map(([rotulo, azimut]) => ({ rotulo, ...N, azimut, distancia: 3.2 })),
  },
  'antes-despues': {
    titulo: 'N: antes y después (tres cuartos delantero, calidad alta)',
    columnas: 3, ancho: 1200, alto: 420,
    celdas: [
      { rotulo: 'Antes · N original (GLB de ES-0020), luz de estudio', modelo: 'colibri_v2_heroe_navegador', material: 'glb', entorno: 'estudio', calidad: 'alto', azimut: 25 },
      { rotulo: 'N original en la luz de la experiencia', modelo: 'colibri_v2_heroe_navegador', material: 'glb', entorno: 'experiencia', calidad: 'alto', azimut: 25 },
      { rotulo: 'Después · N refinada, luz de la experiencia', ...N, azimut: 25 },
    ],
  },
  transmision: {
    titulo: 'N con transmisión real (piel de cristal + núcleo) y con sustituto barato (sin pase extra)',
    columnas: 2, ancho: 1200, alto: 720,
    celdas: [
      { rotulo: 'Transmisión real', ...N, transmision: 'real', azimut: 12 },
      { rotulo: 'Sustituto barato', ...N, transmision: 'barata', azimut: 12 },
      { rotulo: 'Transmisión real · tentáculo', ...N, transmision: 'real', ...TENTACULO },
      { rotulo: 'Sustituto barato · tentáculo', ...N, transmision: 'barata', ...TENTACULO },
    ],
  },
  niveles: {
    titulo: 'N por nivel de calidad · arriba, tamaño héroe; abajo, pequeño',
    columnas: 3, ancho: 1200, alto: 640,
    celdas: [
      ...['alto', 'medio', 'bajo'].map((calidad) => ({ rotulo: `Calidad ${calidad}`, material: 'n', entorno: 'experiencia', calidad, azimut: 25 })),
      ...['alto', 'medio', 'bajo'].map((calidad) => ({ rotulo: `Calidad ${calidad} · pequeño`, material: 'n', entorno: 'experiencia', calidad, azimut: 25, distancia: 3.2 })),
    ],
  },
  apariencias: {
    titulo: 'N refinada (base) · laca (alternativa segura) · núcleo bajo cristal (secundaria, transmisión real)',
    columnas: 3, ancho: 1200, alto: 640,
    celdas: [
      { rotulo: 'N refinada', ...N, azimut: 25 },
      { rotulo: 'Laca', ...N, material: 'laca', azimut: 25 },
      { rotulo: 'Núcleo bajo cristal', ...N, material: 'nucleo', transmision: 'real', azimut: 25 },
      { rotulo: 'N refinada · posterior', ...N, azimut: 250 },
      { rotulo: 'Laca · posterior', ...N, material: 'laca', azimut: 250 },
      { rotulo: 'Núcleo bajo cristal · posterior', ...N, material: 'nucleo', transmision: 'real', azimut: 250 },
    ],
  },
};

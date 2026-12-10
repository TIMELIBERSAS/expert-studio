# ES-0033 — Diseñador b: conceptos 3 y 4 (ARCHIVADOS)

**Estado: archivados el 2026-12-10 por cambio de dirección del fundador** (personaje sin tentáculo ni apéndices inventados; colibrí de anatomía natural). Se conservan como aprendizaje y no condicionan. El trabajo sigue en `plumaje/plumaje-y-movimiento.md` (técnicas de plumaje y estudio de movimiento sobre un colibrí natural).

Quedaron sin hacer: el fotograma de dirección definitivo de cada concepto (del 3 hay una primera pasada, anterior a los últimos ajustes; del 4, ninguno) y la hoja de movimiento del 3 con las alas ya alargadas.

## Dónde está cada cosa
Las imágenes no se copiaron al repositorio. Todo está en la jaula `~/.cache/expert-studio/jaulas/l1-concepto/criaturas/b/`; de los scripts hay además copia en esta carpeta, salvo los dos que indica la tabla:

| Archivo | Qué es |
|---|---|
| `entrega/c3-siluetas.png`, `entrega/c4-siluetas.png` | 8 miniaturas en negro por concepto (filas 1–2 lateral, 3–4 tres cuartos) |
| `entrega/c3-volumen.png`, `entrega/c4-volumen.png` | escultura desnuda en arcilla, 4 vistas (la del 3 es anterior al refuerzo de músculos y al ala larga) |
| `entrega/c3-plumaje.png` | cabeza y babero, ala desde arriba, raíz de la cola, extremo con ventosas |
| `entrega/c3-movimiento.png` | reposo, despegue, desplazamiento (desenfoque de movimiento real) y agarre — con el ala corta anterior |
| `entrega/c3-fotograma-1.png` | 1280×720, primera pasada (ala corta, dorso aún demasiado azul) |
| `entrega/c4-material.png` | gel: cabeza y collar, vista superior, trasera, extremo del tentáculo |
| `entrega/c4-movimiento.png` | reposo, despegue, desplazamiento y reposo de frente |
| `criatura_lib.py`, `concepto3.py`, `concepto4.py`, `hacer.py`, `montar.py` | scripts (Blender 5.1.2, sin interfaz). **Versionados en esta carpeta** (`lab/l1-colibri/criaturas/b/`) |
| `siluetas3.py`, `siluetas4.py` | scripts de las miniaturas en negro. **Solo en la jaula, sin versionar** |

Regenerar una vista (`hacer.py` importa `criatura_lib.py`, `concepto3.py` y `concepto4.py`, que deben estar junto a él; la jaula monta su carpeta en `/work`, así que para reproducir desde una copia limpia de la rama hay que copiar antes estos scripts a `criaturas/b/` dentro de la jaula): `tools/sandbox/jaula.sh --tiempo 600 ~/.cache/expert-studio/jaulas/l1-concepto -- blender -b --factory-startup --offline-mode -t 4 --python-exit-code 1 -P /work/criaturas/b/hacer.py -- c=3 pose=reposo det=2 res=318x300 spp=32 "vistas=35,8,85:1.25,0.19,0,0.12" out=/work/criaturas/b/salida/x`

## Concepto 3 — «La cola que aprendió a sujetar»
- **Idea.** Colibrí verdadero de cintura para arriba; la cola es un único apéndice prensil que hace de timón, contrapeso y mano. Silueta elegida: espiral bajo el cuerpo (B), con la hélice de agarre (F) como pose propia.
- **Anatomía real que conserva.** Cuerpo a 45° con la cabeza nivelada; pecho en quilla como masa mayor; ala de brazo muy corto y mano larga con 10 primarias y 6 secundarias, coberteras en tres filas; dos pares de rectrices cortas a los lados de la raíz; babero y corona de escamas, pecho claro, mancha postocular.
- **Qué inventa.** El apéndice: raíz con dos elevadores y un depresor visibles, plumas que pasan a escudos y luego a piel desnuda, y ventosas pequeñas solo en la cara interna del tercio final (75–88 según la pose). Justificación por analogía con colas prensiles de almohadilla desnuda y con las rectrices alargadas del cola de raqueta: sin fuente verificada.
- **Material.** Base oscura y color solo como reflejo metálico de lóbulo estrecho, roto pluma a pluma; vuelo mate y algo translúcido; sin emisión.
- **Movimiento.** El aleteo rápido se sugiere con desenfoque de movimiento real de las alas (rotación en el hombro); la cola dibuja el estado: espiral en reposo, se abre al despegar, ese tendida al desplazarse.
- **Medido.** 2.711 plumas de contorno + 278–359 piezas en el apéndice (salida del script). Render de 1280×720 a 64 muestras: 4 min con 4 hilos.
- **Riesgo web.** Cada pluma es geometría: unas 3.000 piezas más las alas no caben tal cual en un navegador.
- **Autocrítica.** Las escamas son gruesas y se leen como escultura, lejos del acabado de la vara de medir; el tramo desnudo del apéndice es un tubo liso; el babero deja «gotas» en el borde con el vientre; el ala corta de las primeras láminas era un error de proporción.

## Concepto 4 — «Criatura de dos medios»
- **Idea.** Híbrido de aire y agua profunda: colibrí por postura, pico y suspensión; cuerpo de gel azul lechoso; alas-membrana gruesas; un tentáculo ventral que es la quilla del pecho prolongada. Silueta elegida: aleta en guadaña larga (B).
- **Anatomía real que conserva.** Postura a 45°, cabeza nivelada, pico largo, ojo oscuro, cola en pala como eco de las rectrices cerradas.
- **Qué inventa.** Aletas con borde de ataque carnoso, cinco nervaduras y torsión a lo largo de la envergadura; plumaje reducido a cresta y collar; cordón interior que baja del cráneo y sigue por dentro del tentáculo; 101–112 ventosas claras.
- **Material.** Transmisión esmerilada con volumen que dispersa; estructura interior opaca y sin emisión.
- **Movimiento.** Ondulación en ocho. Las aletas van fundidas al cuerpo, así que no hay desenfoque de aleteo: el aleteo rápido NO quedó resuelto.
- **Autocrítica.** Se lee como figura de vidrio, no como animal; la cresta y el collar tienden a mascota; con más arcos interiores parecía una radiografía. Era el concepto con más riesgo de «alienígena genérico» y no lo superó.

## Lo que sirve para lo siguiente
- Reparto de valores que más acercó al acabado de referencia: dorso casi negro, azul solo en garganta y corona, pecho claro, vuelo mate translúcido.
- Luces pequeñas dan destellos estrechos; luces grandes pintan todo de azul.
- El ala convincente es una pala de primarias casi paralelas y larga (del orden del cuerpo), no un abanico.
- Colocar plumas por filas imbricadas sobre una espina funciona, pero el coste en piezas obliga a medir alternativas: es el encargo nuevo.

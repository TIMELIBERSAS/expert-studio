# ES-0022 · Previsualización: tres estados del colibrí

`cinematic-designer` (Claude Fable 5.2), 2026-12-09, ronda 2. **Exploración con geometría provisional** (malla V1 de ES-0015, rig mínimo propio); nada aquí es dirección aprobada.

**De dónde sale cada cifra.** Entre corchetes va el archivo de `medidas/` y la clave:

- **[P …]** `parametros-estados.json`: **valores de diseño** de `estados_comun.py` y cifras derivadas de ellos. No son mediciones.
- **[C …]** `camaras-estados.json`, **[V …]** `verificacion-estados.json`, **[N …]** `necesidades-estados.json`: mediciones sobre la escena, el GLB y la malla deformada.

Lo que no lleva corchete es juicio propio sobre fotogramas fijos. **No he visto los mp4 en movimiento** (solo puedo abrir imágenes): ritmo, continuidad percibida y legibilidad del aleteo están sin juzgar.

Una sola toma de 16 s, 385 fotogramas a 24 fps [P tiempos], sin cortes, con la cámara siempre al lado derecho del colibrí (prueba `test_la_camara_no_cambia_de_lado`). Láminas en `laminas/`.

| Estado | Fotogramas | Dura | Momento decisivo | Lámina |
|---|---|---|---|---|
| E1 reposo escultórico | 0–120 | 5,0 s | f 84: perfil puro | `hoja-E1-16x9.png`, `hoja-E1-9x16.png` |
| E2 inicio del vuelo | 120–204 | 3,5 s | f 157: primera bajada de alas | `hoja-E2-*.png` |
| E3 desplazamiento | 204–384 | 7,5 s | f 276: viraje, a medio camino | `hoja-E3-*.png` |

Tabla: [P tiempos.estados]. Cada hoja trae inicio, decisivo y final (de arriba abajo en 16:9; de izquierda a derecha en 9:16). `trayectoria.png`: planta y alzado con el recorrido del colibrí y de las dos cámaras.

## E1 · Reposo escultórico

- **Intención:** objeto precioso suspendido sobre un pedestal neutro. La cámara llega desde 30° por delante del perfil al perfil exacto y se acerca de 5,2 a 4,3 m en 16:9 [P camaras.16x9.acimut_inicio_grados, distancia_E1_m]. En 16:9 el colibrí va al tercio izquierdo; en 9:16, centrado y bajo.
- **Vida:** respiración de 3 s con 1 cm de vaivén y ±1,5° de alas [P respiracion]; giro de cabeza de 10° [P cabeza.recorrido_del_giro_E1_grados]; onda del tentáculo de 2,5° por hueso [P tentaculo.onda_reposo_grados_por_hueso].
- **Funciona:** el perfil se reconoce en los tres fotogramas y en los dos formatos; ocupa del 43 al 55 % del alto en 16:9 [C formatos.16x9.por_estado.E1].
- **No funciona:** la vida no se ve en imagen fija. En vertical el pedestal, que ahí ocupa más encuadre que en horizontal, **disputa la atención** al colibrí en los tres fotogramas: el vacío de arriba es abundante, pero la jerarquía entre los dos objetos no queda resuelta.

## E2 · Inicio del vuelo

- **Intención:** anticipación de 1,25 s en la que se hunde 7 cm [P anticipacion], baja el pico, recoge las alas y **enrosca el tentáculo 70°** [P tentaculo.enrosque_max_grados]; primera bajada de alas desde f 150 [P aleteo.fotograma_inicio] y subida de 45 cm al final del estado [P despegue]. La cámara sube hasta 16° en 16:9 y 24° en 9:16 [P camaras.*.elevacion_E2_grados] y pasa a tres cuartos traseros.
- **Tentáculo: arrastre, no impulso.** Se carga al enroscarse; en el primer batido se abre 58° con 6 fotogramas de retraso en la punta, y viaja abierto 30° [P tentaculo.apertura_max_grados, retardo_de_la_punta_fotogramas, apertura_en_viaje_grados]. No empuja: sigue al cuerpo.
- **Aleteo:** 2 batidos/s al despegar y 4 en vuelo, unos 6 fotogramas por batido [P aleteo]. El despliegue va de 7° (casi la pose del isotipo) a 88° (ala tendida) [P aleteo.despliegue_en_vuelo_grados].
- **Funciona:** el fotograma decisivo (f 157) se lee de un vistazo en los dos formatos.
- **No funciona:** en el final (f 203), desde atrás y arriba, la figura pierde al colibrí. Es la espalda que el fundador ya rechazó en esta malla: la cámara no debería pasar por ahí mientras no exista la V2. En vertical el pedestal sigue en cuadro, cortado por el borde inferior.

## E3 · Desplazamiento hacia otro mundo

- **Intención:** el colibrí recorre 10,4 m virando 72° a su derecha con hasta 14° de alabeo [P recorrido], hacia un paso entre dos muros neutros (mundo 2). En 16:9 la lente se abre de 45 a 35 mm [P camaras.16x9.focal_E3_mm].
- **Funciona:** en 16:9 el final deja al colibrí a la izquierda y el mundo 2 a la derecha. La cámara no da saltos, no cambia de lado y queda a ≥ 1,5 m de todo volumen (13 pruebas sobre 385 fotogramas).
- **No funciona:**
  - **El colibrí queda pequeño.** En 16:9 ocupa del 17 al 39 % del alto; en 9:16, del 10 al 18 % [C formatos.*.por_estado.E3]. En el final vertical son el 15 % [V fotogramas_clave] y los muros lo superan con mucho en tamaño: el protagonista del encuadre deja de ser él.
  - **La recomposición vertical no está resuelta en el final.** La cámara queda a 72° del perfil [P camaras.9x16.acimut_final_grados], otra vez la espalda rechazada, y el mundo 2 entra cortado por el borde derecho. Las cámaras de los dos formatos son distintas, pero aquí la vertical solo repite la horizontal desde más atrás.
  - **La cámara panea más que viaja.** En la planta casi no se mueve mientras él describe el arco: es «lo veo irse», no «lo sigo».
  - **Los dos mundos no se ven juntos nunca.** El mundo 1 sale de cuadro al despegar y el 2 entra al final; entre ambos, en `hoja-E3-*` (inicio y decisivo), el colibrí vuela sobre un vacío sin referencia. El espacio negativo sobra, pero no sostiene una dirección ni una escala.

## Medido

- `estados.glb`: 1 animación de 111 canales, 385 muestras (0–16 s), 2 cámaras, 1 piel de 10 huesos, 9 marcadores. **35 comprobaciones bien, 0 fallos** [V].
- **Cámaras del GLB:** `CAM_estados_H` con `aspectRatio` 1,7778 y `CAM_estados_V` con 0,5625, leídos del JSON del propio GLB [V comprobaciones, «proporción y campo»]. El exportador de Blender escribía 1,7778 en las dos; `e1_construir.py` lo corrige tras exportar y deja constancia del antes y el después [C formatos.*.camara_en_el_glb].
- La cámara animada del GLB difiere del JSON como mucho 0,1 mm y 0,0014° [V glb.peor_camara].
- El colibrí cabe entero en los 385 fotogramas de los dos formatos: borde máximo 0,71 de 0,96 admitido [C formatos.9x16.por_estado.E1.borde_max]. Su centro cae donde se previó, con desvío ≤ 0,001 en los 18 fotogramas clave [V fotogramas_clave.desvio_centro].
- Los intervalos de «alto previsto» [P alto_previsto] son objetivos de diseño amplios, no una predicción fina: tras la primera medida ajusté la distancia de E3 para entrar en ellos. Y la prueba del centro reutiliza la misma construcción que lo coloca: no es una verificación independiente de la composición.

## Necesidades de animación

### Demostradas con imagen (`laminas/necesidades.png`)

1. **Cuello** (fila de arriba: reposo f 84 a la izquierda, cabeceo f 160 a la derecha, mismo encuadre). Con el cuerpo cabeceando 12° (f 160) y la cabeza corrigiendo hasta 5° en sentido contrario (f 162) [P despegue.cabeceo_max_grados, cabeza.baja_grados] aparece un escalón tras la nuca que en reposo no está. Exige pesos pintados o un hueso de cuello.
2. **Hombro** (abajo izq., f 278, desde arriba). Las dos alas nacen de un mismo punto y se atraviesan: hasta 178 pares de caras cruzadas, en 250 de los 385 fotogramas [N resumen.ala_izq-ala_der]. Exige raíz de ala con volumen y una unión que se deforme.
3. **Ala de canto** (abajo der., f 381, de frente). Tendida, el ala se ve como un filo sin grosor. Es un problema de silueta de la malla, visible en la imagen; que además necesite flexión es hipótesis (abajo).

### Hipótesis (sin imagen que las pruebe)

- **Flexión y torsión del ala.** Un fotograma no demuestra rigidez en movimiento. Hay que ver el mp4 o un visor antes de pedir ala deformable.
- **Respiración.** No hay expansión de pecho porque no la animé; es una ausencia, no un defecto observado. Si se quiere, pide clave de forma.
- **Tentáculo.** En los fotogramas que miré (f 150, f 157, f 160) el tentáculo se enrosca sin romperse y las ventosas siguen en su sitio, pero no lo comparé fotograma a fotograma ni medí su deslizamiento: no afirmo que el rig mínimo baste.
- **Tentáculo contra cola.** Medido: 5 pares de caras cruzadas en 4 fotogramas, con la cola levantada 18° [N resumen.cuerpo-cola; P cola.sube_max_grados]. Sin imagen; con más enrosque puede empeorar.

Mi lectura: las tres demostradas son de rig y de malla, trabajo del `technical-artist` (ES-0023) y del modelado V2. Un especialista de animación solo se justificaría si la primera hipótesis se confirma.

## Preguntas al fundador

1. **¿Dónde reposa?** Hoy flota sobre un pedestal. Posarse agarrado con el tentáculo es más propio de él, pero pide otra escena y deformación fina.
2. **Al detener el avance, ¿el colibrí se congela o sigue vivo?** Hoy el aleteo va atado al scroll (se congela a mitad de batido). Si debe seguir aleteando, el vuelo es un bucle por tiempo y el scroll solo mueve recorrido y cámara.
3. **¿Qué hace la cámara vertical mientras no exista la espalda rediseñada (malla V2)?** Seguirlo en móvil lleva a la espalda, ya rechazada. Propongo que en vertical no lo siga: el colibrí cruza de lado y el otro mundo entra por arriba; el seguimiento desde atrás se retoma cuando haya V2. La alternativa es dejar el estado 3 vertical sin resolver hasta entonces.

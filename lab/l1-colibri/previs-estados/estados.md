# ES-0022 · Previsualización: tres estados del colibrí

`cinematic-designer` (Claude Fable 5.2), 2026-12-09, ronda 4. **Exploración con geometría provisional** (malla V1 de ES-0015, rig mínimo propio); nada aquí es dirección aprobada.

**De dónde sale cada cifra.** Entre corchetes va el archivo de `medidas/` y la clave:

- **[P …]** `parametros-estados.json`: **valores de diseño** de `estados_comun.py` y cifras derivadas de ellos. No son mediciones.
- **[C …]** `camaras-estados.json`, **[V …]** `verificacion-estados.json`, **[N …]** `necesidades-estados.json`: mediciones sobre la escena, el GLB y la malla deformada.
- **[A …]** `animaticas-estados.json`: tamaño de los dos mp4, leído del disco al montarlos.

Lo que no lleva corchete es juicio propio sobre fotogramas fijos. **No he visto los mp4 en movimiento** (solo puedo abrir imágenes): ritmo, continuidad percibida y legibilidad del aleteo están sin juzgar.

Una sola toma de 16 s, 385 fotogramas a 24 fps [P tiempos], sin cortes, con la cámara siempre al lado derecho del colibrí (prueba `test_la_camara_no_cambia_de_lado`). Láminas en `laminas/`.

| Estado | Fotogramas | Dura | Momento decisivo | Lámina |
|---|---|---|---|---|
| E1 reposo escultórico | 0–120 | 5,0 s | f 84: perfil puro | `hoja-E1-16x9.png`, `hoja-E1-9x16.png` |
| E2 inicio del vuelo | 120–204 | 3,5 s | f 157: primera bajada de alas | `hoja-E2-*.png` |
| E3 desplazamiento | 204–384 | 7,5 s | f 276: en ruta, con el destino a la vista | `hoja-E3-*.png` |

Tabla: [P tiempos.estados]. Cada hoja trae inicio, decisivo y final (de arriba abajo en 16:9; de izquierda a derecha en 9:16). `trayectoria.png`: planta y alzado con el recorrido del colibrí y de las dos cámaras.

## Qué cambió en las rondas 3 y 4

En la ronda 3 el estado 3 se rehízo entero y, con él, el escenario. En la ronda 4 se corrigió la entrada del mundo 2: **ningún borde lo corta en ningún fotograma de E1 ni de E3**; entra durante E2, en un único tramo de menos de un segundo (f 127–148 en 16:9, f 180–196 en 9:16) [C formatos.*.viaje_E3.mundo2_fotogramas_cortado]. Dos pruebas lo exigen: `test_el_mundo_2_nunca_cortado_en_E3` («o fuera de cuadro o entero» en todos los fotogramas de E3, ambos formatos) y `test_la_entrada_del_mundo_2_es_un_solo_tramo_breve`.

- **La cámara viaja.** Va montada al costado del colibrí y recorre 11,9 m (16:9) y 11,2 m (9:16) mientras él recorre 10,0 m, a una distancia de 4,0–4,3 m y 3,6–4,0 m [C formatos.*.viaje_E3]. Antes paneaba desde un punto.
- **Nunca de espalda.** La cámara no pasa de 28° (16:9) ni de 33° (9:16) por detrás del perfil [C viaje_E3.acimut_E3_grados]; el tope de diseño es 35° [P beta_max_atras_grados] y lo vigila una prueba.
- **El colibrí es más grande.** Su caja ocupa entre el 6,5 % y el 10,6 % del encuadre en los seis fotogramas clave de E3 [V fotogramas_clave.area]; el mínimo pedido era 6 % [P area_min_E3].
- **El trayecto tiene referencias.** Siete umbrales en el suelo y cinco hitos bajos que crecen hacia el destino [P escenario] pasan por detrás y por debajo del colibrí.
- **El colibrí vira a su izquierda 30°** [P recorrido], alejándose de la cámara: así el mundo 2 entra por la derecha y queda delante de él.
- **El mundo 2 es un conjunto compacto**, ya no dos muros: cabe entero en los dos formatos al final [C viaje_E3.mundo2_entero_al_final].

## E1 · Reposo escultórico

- **Intención:** objeto precioso suspendido sobre un pedestal neutro. La cámara llega desde 30° por delante del perfil al perfil exacto y se acerca de 5,2 a 4,3 m en 16:9 [P camaras.16x9.acimut_inicio_grados, distancia_E1_m]. En 16:9 el colibrí va al tercio izquierdo; en 9:16, centrado y bajo.
- **Vida:** respiración de 3 s con 1 cm de vaivén y ±1,5° de alas [P respiracion]; giro de cabeza de 10° [P cabeza.recorrido_del_giro_E1_grados]; onda del tentáculo de 2,5° por hueso [P tentaculo.onda_reposo_grados_por_hueso].
- **Funciona:** el perfil se reconoce en los tres fotogramas y en los dos formatos; ocupa del 43 al 55 % del alto en 16:9 [C formatos.16x9.por_estado.E1]. Desde el decisivo, los umbrales asoman a la derecha: el camino está anunciado antes de que despegue.
- **No funciona:** la vida no se ve en imagen fija. En vertical el pedestal sigue disputando la atención al colibrí. El mundo 2 no aparece en ningún fotograma de E1 (corregido en la ronda 4: antes asomaba cortado desde f 99 en 16:9).

## E2 · Inicio del vuelo

- **Intención:** anticipación de 1,25 s en la que se hunde 7 cm [P anticipacion], baja el pico, recoge las alas y **enrosca el tentáculo 70°** [P tentaculo.enrosque_max_grados]; primera bajada de alas desde f 150 [P aleteo.fotograma_inicio] y subida de 45 cm al final del estado [P despegue]. La cámara sube hasta 8° en 16:9 y 16° en 9:16 [P camaras.*.elevacion_E2_grados] y se queda cerca del perfil. **El mundo 2 entra aquí**, por la derecha: un borde lo corta de f 127 a f 148 en 16:9 (22 fotogramas, 0,9 s) y de f 180 a f 196 en 9:16 (17 fotogramas, 0,7 s); antes está fuera de cuadro y después entero [C viaje_E3.mundo2_fotogramas_cortado].
- **Tentáculo: arrastre, no impulso.** Se carga al enroscarse; en el primer batido se abre 58° con 6 fotogramas de retraso en la punta, y viaja abierto 30° [P tentaculo.apertura_max_grados, retardo_de_la_punta_fotogramas, apertura_en_viaje_grados]. No empuja: sigue al cuerpo.
- **Aleteo:** 2 batidos/s al despegar y 4 en vuelo, unos 6 fotogramas por batido [P aleteo]. El despliegue va de 7° (casi la pose del isotipo) a 88° (ala tendida) [P aleteo.despliegue_en_vuelo_grados].
- **Funciona:** el fotograma decisivo (f 157) se lee de un vistazo en los dos formatos, con el camino detrás; en 16:9 ya tiene además el destino entero en cuadro (en 9:16 aún no ha entrado).
- **No funciona:** el final (f 203) cae en un batido con las alas abajo y la figura se lee peor que en el decisivo; en vertical es además pequeño (16 % del alto [V fotogramas_clave]). La entrada del mundo 2 coincide con la primera bajada de alas: dos cosas llaman la atención a la vez, y solo viendo el vídeo se sabrá si compiten.

## E3 · Desplazamiento hacia otro mundo

- **Intención:** el colibrí recorre 10,4 m virando 30° a su izquierda con hasta 8° de alabeo [P recorrido]. La cámara lo acompaña de costado, algo por detrás del perfil, y lo deja a la izquierda del encuadre; el mundo 2 ocupa la derecha, delante de él. Los umbrales y los hitos pasan entre los dos.
- **Funciona:**
  - Perfil o tres cuartos en todo el estado, en los dos formatos.
  - El mundo 2 está entero en los 181 fotogramas de E3, en los dos formatos: cortado en 0 fotogramas [C viaje_E3.mundo2_fotogramas_cortado_en_E3; V «el mundo 2 nunca queda cortado en E3»; prueba `test_el_mundo_2_nunca_cortado_en_E3`]. Queda siempre a la derecha del colibrí y separado de él (prueba `test_el_mundo_2_no_se_monta_sobre_el_colibri`). «Entero» significa que las esquinas de sus tres cajas caen dentro del encuadre; no mide oclusión. Al final su caja ocupa menos encuadre que la del colibrí en los dos formatos y no toca ningún borde [C viaje_E3.mundo2_caja_final].
  - En todo fotograma de E3 hay al menos una referencia del trayecto en cuadro (prueba `test_hay_referencias_del_trayecto_en_cuadro`).
  - La cámara no da saltos, no cambia de lado y queda a ≥ 1,5 m de todo volumen (20 pruebas sobre 385 fotogramas).
- **No funciona o queda por ver:**
  - **El tamaño oscila con el aleteo.** Fuera de los fotogramas clave la caja baja hasta el 5,5 % en vertical y el 6,5 % en horizontal [C formatos.*.por_estado.E3.area_min], cuando las alas suben y la caja se estrecha. El 6 % se cumple en los clave, no en los 181 fotogramas del vertical.
  - **«6 % del encuadre» lo medí como área de la caja envolvente** del colibrí sobre el área del encuadre. La silueta real ocupa menos que su caja.
  - **Los hitos pasan justo bajo el tentáculo.** En los fijos no lo tapan, pero en movimiento pueden rozar la silueta; no lo he visto.
  - **El decisivo (f 276) es el fotograma más flojo de los tres:** el colibrí es ahí más pequeño (7,1 % y 6,7 %) y el encuadre está más cargado de suelo.
  - **Que el mundo 2 esté en cuadro no prueba que se lea como destino.** Es una medida de proyección de sus esquinas, sin oclusión. La continuidad perceptiva entre los dos mundos solo se puede juzgar viendo el vídeo.
  - La jerarquía sigue puesta con grises de objeto, sin luz diseñada.

## Medido

- `estados.glb`: 1 animación de 144 canales, 385 muestras (0–16 s), 2 cámaras, 1 piel de 10 huesos, 9 marcadores. **47 comprobaciones bien, 0 fallos** [V].
- Animáticas: `estados-16x9.mp4` 718 202 bytes y `estados-9x16.mp4` 650 863 bytes [A animaticas.*.bytes].
- **Cámaras del GLB:** `CAM_estados_H` con `aspectRatio` 1,7778 y `CAM_estados_V` con 0,5625, leídos del JSON del propio GLB [V comprobaciones, «proporción y campo»]. El exportador de Blender escribe 1,7778 en las dos; `e1_construir.py` lo corrige tras exportar [C formatos.*.camara_en_el_glb].
- La cámara animada del GLB difiere del JSON como mucho 0,1 mm y 0,0015° [V glb.peor_camara].
- El colibrí cabe entero en los 385 fotogramas de los dos formatos: borde máximo 0,75 de 0,96 admitido [C formatos.9x16.por_estado.E3.borde_max]. Su centro cae donde se previó, con desvío ≤ 0,001 en los 18 fotogramas clave [V fotogramas_clave.desvio_centro].
- Los intervalos de «alto previsto» [P alto_previsto] son objetivos de diseño amplios; los de E3 los subí en esta ronda (22–60 % en 16:9, 12–40 % en 9:16) para que la verificación falle si el colibrí vuelve a quedar pequeño. La prueba del centro reutiliza la misma construcción que lo coloca: no es una verificación independiente de la composición.

## Necesidades de animación

### Demostradas con imagen (`laminas/necesidades.png`)

1. **Cuello** (fila de arriba: reposo f 84 a la izquierda, cabeceo f 160 a la derecha, mismo encuadre). Con el cuerpo cabeceando 12° (f 160) y la cabeza corrigiendo hasta 5° en sentido contrario (f 162) [P despegue.cabeceo_max_grados, cabeza.baja_grados] aparece un escalón tras la nuca que en reposo no está. Exige pesos pintados o un hueso de cuello.
2. **Hombro** (abajo izq., f 278, desde arriba). Las dos alas nacen de un mismo punto y se atraviesan: hasta 178 pares de caras cruzadas, en 250 de los 385 fotogramas [N resumen.ala_izq-ala_der]. Exige raíz de ala con volumen y una unión que se deforme.

### Defecto de malla (no es una necesidad de animación)

- **Ala de canto** (abajo der., f 381, de frente). Tendida, el ala se ve como un filo sin grosor. Es la silueta de la malla V1, no un movimiento que falte: va al modelado V2, no al rig.

### Hipótesis (sin imagen que las pruebe)

- **Flexión y torsión del ala.** Un fotograma no demuestra rigidez en movimiento. Hay que ver el mp4 o un visor antes de pedir ala deformable.
- **Respiración.** No hay expansión de pecho porque no la animé; es una ausencia, no un defecto observado.
- **Tentáculo.** En los fotogramas que miré el tentáculo se enrosca sin romperse y las ventosas siguen en su sitio, pero no lo comparé fotograma a fotograma ni medí su deslizamiento: no afirmo que el rig mínimo baste.
- **Tentáculo contra cola.** Medido: 3 pares de caras cruzadas como máximo, en 6 fotogramas, con la cola levantada 18° [N resumen.cuerpo-cola; P cola.sube_max_grados]. Sin imagen; con más enrosque puede empeorar.

Mi lectura: las dos demostradas son de rig, trabajo del `technical-artist` (ES-0023). Un especialista de animación solo se justificaría si la primera hipótesis se confirma.

## Preguntas al fundador

1. **¿Dónde reposa?** Hoy flota sobre un pedestal. Posarse agarrado con el tentáculo es más propio de él, pero pide otra escena y deformación fina.
2. **Al detener el avance, ¿el colibrí se congela o sigue vivo?** Hoy el aleteo va atado al scroll (se congela a mitad de batido). Si debe seguir aleteando, el vuelo es un bucle por tiempo y el scroll solo mueve recorrido y cámara.
3. **¿El viaje se ve siempre de costado, o en algún momento la cámara debe ir detrás del colibrí?** En esta ronda lo acompaña de lado en los dos formatos, sin pasar por la espalda rechazada. Ir detrás («lo sigo hacia el otro mundo») es otra película y necesita la espalda de la malla V2.

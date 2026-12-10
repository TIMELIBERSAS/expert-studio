# ES-0022 · Previsualización: tres estados del colibrí

`cinematic-designer` (Claude Fable 5.2), 2026-12-09. **Exploración con geometría provisional** (malla V1 de ES-0015, rig mínimo propio); nada aquí es dirección aprobada. Las cifras salen de `medidas/*.json`; lo demás es juicio propio sobre fotogramas fijos. **No he visto los mp4 en movimiento**: solo puedo abrir imágenes, así que el ritmo está sin juzgar.

Una sola toma de 16 s (385 fotogramas a 24 fps), sin cortes, con la cámara siempre al lado derecho del colibrí. Láminas en `laminas/`.

| Estado | Fotogramas | Dura | Momento decisivo | Lámina |
|---|---|---|---|---|
| E1 reposo escultórico | 0–120 | 5,0 s | f 84: perfil puro | `hoja-E1-16x9.png`, `hoja-E1-9x16.png` |
| E2 inicio del vuelo | 120–204 | 3,5 s | f 157: primera bajada de alas | `hoja-E2-*.png` |
| E3 desplazamiento | 204–384 | 7,5 s | f 276: viraje, a medio camino | `hoja-E3-*.png` |

Cada hoja trae inicio, decisivo y final (de arriba abajo en 16:9; de izquierda a derecha en 9:16). `trayectoria.png`: planta y alzado con el recorrido del colibrí y de las dos cámaras.

## E1 · Reposo escultórico

- **Intención:** objeto precioso suspendido sobre un pedestal neutro. La cámara llega desde tres cuartos delanteros (30°) al perfil exacto del isotipo y se acerca de 5,2 a 4,3 m. En 16:9 el colibrí va al tercio izquierdo y deja vacío hacia donde mira; en 9:16 va centrado y bajo, con la mitad superior libre.
- **Vida:** respiración de 3 s (1 cm de vaivén, alas ±1,5°), giro de cabeza de 10° hacia la cámara, onda del tentáculo de 2,5° por hueso.
- **Funciona:** el perfil se reconoce en los tres fotogramas y en los dos formatos. **No funciona:** la vida es casi invisible en imagen fija; depende del movimiento, que no he podido ver. La respiración no hincha el pecho (ver necesidades).

## E2 · Inicio del vuelo

- **Intención:** anticipación de 1,25 s (se hunde 7 cm, baja el pico, recoge las alas y **enrosca el tentáculo 70°**), primera bajada de alas (f 150–157) y despegue de 45 cm. La cámara sube a 12–24° y pasa a tres cuartos traseros para ver las alas abiertas desde arriba.
- **Tentáculo: arrastre, no impulso.** Se carga al enroscarse y, en el primer batido, se abre 58° con 6 fotogramas de retraso en la punta (latigazo); después viaja abierto 30° con onda. No empuja: sigue al cuerpo.
- **Aleteo legible:** 2 batidos/s al despegar, 4/s en vuelo (6 fotogramas por ciclo). Arriba el ala vuelve casi a la pose del isotipo; abajo queda tendida, nunca cuelga.
- **Funciona:** el fotograma decisivo (f 157) se lee de un vistazo. **No funciona:** en el final (f 203), desde atrás y arriba, las alas tendidas son láminas finas y la figura pierde al colibrí; es la vista de espalda que el fundador ya no acepta en esta malla.

## E3 · Desplazamiento hacia otro mundo

- **Intención:** el colibrí recorre 10,4 m virando 72° a su derecha, con 14° de alabeo, hacia un paso entre dos muros neutros (mundo 2, apagado). La lente se abre de 45 a 35 mm y él pasa del 32 % al 27 % del alto en 16:9.
- **Funciona:** en 16:9 el final deja al colibrí a la izquierda y el mundo 2 a la derecha, con él todavía como figura más clara. Continuidad espacial por construcción (13 pruebas: sin saltos, sin cambio de lado, cámara a ≥ 1,5 m de todo volumen).
- **No funciona:**
  - **La cámara panea más que viaja.** En la planta se ve que casi no se mueve mientras él describe el arco: es «lo veo irse», no «lo sigo». Para un viaje real hay que soltar la cámara del rumbo del colibrí.
  - **El final vertical es el peor fotograma:** para tener el mundo 2 en cuadro la cámara queda a 72° del perfil, casi de espalda, y el mundo 2 entra cortado por el borde derecho.
  - El mundo 1 sale de cuadro al despegar: no hay nada que una los dos mundos salvo el suelo.

## Medido

- `estados.glb`: 1 animación de 111 canales, 385 muestras (0–16 s), 2 cámaras, 1 piel de 10 huesos, 9 marcadores. Verificación: **33 comprobaciones bien, 0 fallos**. La cámara del GLB difiere del JSON como mucho 0,1 mm y 0,0014°.
- El colibrí cabe entero en los 385 fotogramas de los dos formatos (borde máximo 0,71 de 0,96 admitido) y su centro cae donde se previó (desvío ≤ 0,001 en los 18 fotogramas clave).
- Los intervalos de «alto previsto» son objetivos de diseño amplios, no una predicción fina: tras la primera medida ajusté la distancia de E3 para entrar en ellos.

## Necesidades de animación (demostradas en `laminas/necesidades.png`)

1. **Cuello** (arriba izq., f 160): con un solo hueso de cabeza aparece un escalón tras la nuca al cabecear 5–12°. Exige pesos pintados o dos huesos.
2. **Hombro** (arriba der., f 278): las alas giran sobre un punto y nacen de una arista; se cruzan entre sí (hasta 178 pares de caras, 250 fotogramas). Exige raíz de ala con volumen y deformación en el hombro.
3. **Ala** (abajo der., f 381): lámina rígida; de frente y de espalda es un filo. Exige flexión a lo largo y torsión, o claves de forma por fase.
4. **Respiración:** no hay expansión de pecho; solo se movió la raíz. Exige clave de forma (sin fotograma propio: es una ausencia, no un defecto visible).

Lo que **sí** alcanzó el rig mínimo: el tentáculo (abajo izq., f 150, enrosque máximo) se deforma sin romperse con 8 huesos y las ventosas lo siguen; el choque tentáculo–cola queda en 5 pares de caras durante 4 fotogramas levantando la cola 18°. Mi lectura: basta el `technical-artist` con un rig formal (ES-0023); un especialista de animación solo haría falta si se quiere ala flexible.

## Preguntas al fundador

1. **¿Dónde reposa?** Hoy flota sobre un pedestal. Posarse agarrado con el tentáculo es más propio de él, pero pide otra escena y deformación fina.
2. **Al detener el avance, ¿el colibrí se congela o sigue vivo?** Hoy el aleteo va atado al scroll (se congela a mitad de batido). Si debe seguir aleteando, el vuelo es un bucle por tiempo y el scroll solo mueve recorrido y cámara.
3. **¿Se acepta verlo de espalda en móvil?** Seguirlo en vertical lleva a esa vista. Si no, en móvil cruzaría de lado y el otro mundo entraría por arriba.

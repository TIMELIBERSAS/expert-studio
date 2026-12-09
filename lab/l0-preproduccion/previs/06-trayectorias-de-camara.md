# 06 · Trayectorias de cámara

Laboratorio 0, preparación conceptual (ES-0011). Descripción geométrica, propuesta de exportación y método de verificación. Marcas de procedencia como en el documento 01 (**[F n]** leído en fuente, **[M]** de memoria sin verificar, **[P]** propuesta propia).

**Nada aquí es definitivo.** Desde la ronda 2 la fórmula vive en `trayectoria.py`, que es la fuente única: la usan `blockout.py` para construir las cámaras y `verificar.py` para comprobarlas. Si este documento y ese archivo difieren, manda el archivo. Los scripts se ejecutaron dos veces en Blender el 2026-12-09, la segunda con el código actual, y lo exportado pasó el verificador (52 de 52; `EJECUCION.md`); salvo eso, lo que aquí se da como medido lo es solo con datos sintéticos, y se dice en cada caso.

---

## 1. Resumen

- **Una cámara.**
- **Una curva de posición:** una espiral cónica que gira 300°, se cierra de 18 m a 7 m y baja de 4,2 m a 1,4 m. Lineal en el recorrido `u`.
- **Un objetivo:** un punto de mira que se desplaza entre posiciones clave. Hay una pista para horizontal (cinco claves) y otra para vertical (siete: las cinco anclas y dos apoyos del plano 4); en cada momento solo una está activa.
- **Una pista de lente** por formato.

Como referencia: Aether 1 usa una cámara, dos trayectorias circulares de centro y tamaño distintos y un objeto nulo como objetivo [F1]. Aquí la trayectoria es una sola y tiene fórmula cerrada, lo que permite verificarla contra la fórmula además de contra Blender.

## 2. Sistema de referencia

- Unidades: metros. Ángulos en grados en este documento.
- Ejes de autoría (convención de Blender [M]): Z hacia arriba, sistema diestro. Suelo en Z = 0. Centro de la escena en el origen.
- Azimut θ: ángulo en planta medido desde +X hacia +Y (antihorario visto desde arriba).
- En glTF las distancias son en metros [F7, lectura parcial de la especificación]; el eje vertical es +Y y el sistema es diestro [M: no se pudo leer esa sección; comprobar]. La conversión habitual del exportador es (x, y, z) → (x, z, −y) [M].

## 3. Curva de posición

Para `u` entre 0 y 1:

```
θ(u) = −30° + 300° · u
r(u) = 18 − 11 · u        (metros, distancia al eje central)
z(u) = 4,2 − 2,8 · u      (metros, altura)

posición(u) = ( r·cos θ ,  r·sin θ ,  z )
```

Propiedades:

- El giro es siempre en el mismo sentido (θ creciente). Mirando hacia el centro, la cámara se desplaza hacia su derecha.
- Longitud aproximada: 66 m [cálculo a mano].
- Con `u` lineal en el tiempo, la velocidad angular es constante (12,5°/s a velocidad nominal) y la velocidad lineal baja sola de unos 3,9 m/s a 1,5 m/s porque el radio se cierra. **La cámara frena al acercarse sin necesidad de curva de aceleración.**
- Pendiente constante: baja 2,8 m en todo el recorrido. Sin subidas.

Posiciones en las anclas:

| Ancla | `u` | Fotograma | θ | r | Posición (x, y, z) |
|---|---|---|---|---|---|
| P01 | 0,00 | 0 | −30° | 18,00 | (15,59; −9,00; 4,20) |
| P02 | 0,25 | 144 | 45° | 15,25 | (10,78; 10,78; 3,50) |
| P03 | 0,50 | 288 | 120° | 12,50 | (−6,25; 10,83; 2,80) |
| P04 | 0,75 | 432 | 195° | 9,75 | (−9,42; −2,52; 2,10) |
| P05 | 1,00 | 576 | 270° | 7,00 | (0,00; −7,00; 1,40) |

Elementos fijos de la escena:

| Elemento | Posición | Nota |
|---|---|---|
| Núcleo | (0; 0; 1,0) | Centro a 1 m del suelo |
| Mundo A | azimut 60°, radio 6 → (3,00; 5,20; 0) | 15° por delante del ancla P02 |
| Mundo B | azimut 135°, radio 6 → (−4,24; 4,24; 0) | 15° por delante del ancla P03 |
| Mundo C | azimut 250°, radio 4,2 → (−1,44; −3,95; 0) | Pórtico de 2,4 × 0,5 m en planta y 1,6 m de alto, con un hueco de 1,54 × 1,2 m. Su cara mira al azimut 186°, no al centro |

Los mundos no están en el mismo azimut que su ancla a propósito: si lo estuvieran, el núcleo quedaría alineado justo detrás del mundo.

**El Mundo C desde la ronda 3.** A y B están a 6 m y miran al centro. C no, por dos motivos que se resuelven juntos:

- *Lectura.* En el primer fotograma real del plano 4 vertical, C era un bloque liso cortado por el borde: medía 1,2 m de fondo y se veía casi de canto. Ahora es delgado (0,5 m) y su cara mira hacia donde está la cámara cuando llegan las piezas (fotograma 461; oblicuidad 0° en ese instante, 16° en el ancla P04 y 21° cuando encaja la última pieza, en el 492).
- *Despeje.* La cámara termina a 7 m del eje. Con C a 6 m, ni siquiera de canto quedan 1,5 m (6 + 0,25 + 1,5 = 7,75 m), y con la cara hacia la cámara su extremo exterior quedaba a 0,25 m de la trayectoria. A 4,2 m y 5° antes en azimut, el punto más estrecho es **2,09 m** (fotograma 566).

Las piezas del relevo ya no van en recta del núcleo al centro de C: describen una curva que rodea el extremo del pórtico, entra perpendicular a su cara y deja cada pieza en su sitio dentro del hueco, que las cinco llenan de lado a lado (`posicion_relevo` y `carril_relevo` en `trayectoria.py`). La primera va al fondo y las demás llenan hacia el lado de llegada, de modo que ninguna rebasa a otra.

Consecuencias en los demás planos (C es el mismo objeto en los dos formatos): fichas de P02, P03, P04 y P05 en el documento 04.

**Punto estrecho y despeje.** Regla: la cámara no se acerca a menos de **1,5 m** de ningún volumen en ningún fotograma. La comprueba `verificar.py` (sección G) con las posiciones exportadas en `camaras.json`, contra el núcleo, la caja de cada mundo, sus piezas (dispersas y en movimiento incluidas) y las del relevo. El suelo no cuenta: es un plano, y la altura final de la cámara, 1,4 m, es un dato de la tabla de anclas. Con la fórmula: mínimo 2,09 m al Mundo C en el fotograma 566; 4,81 m al Mundo B; 7,60 m al Mundo A. Hasta la ronda 2 la cámara pasaba a 0,35 m de C.

El barrido de primer término entre P04 y P05 se mantiene, más lejos: hacia el fotograma 540 el pórtico cruza por delante de la cámara a 2,3 m y su dintel tapa un momento al núcleo.

## 4. Objetivo (punto de mira)

La cámara mira siempre a un punto. Ese punto no es el protagonista: está desplazado lo necesario para que el protagonista caiga donde pide la composición (documento 02).

| Ancla | Horizontal (x, y, z) | Efecto | Vertical (x, y, z) | Efecto |
|---|---|---|---|---|
| P01 | (0; 0; 3,6) | Núcleo sobre el tercio inferior | (0; 0; 3,6) | Igual |
| P02 | (2,16; 6,59; 0,8) | Mundo A sobre el tercio izquierdo | (3,00; 5,20; 1,6) | Mundo A centrado, algo bajo |
| P03 | (−5,24; 4,01; 0,8) | Mundo B sobre el tercio izquierdo | (−4,24; 4,24; 1,4) | Mundo B centrado, algo bajo |
| P04 | (0; 0; 0,4) | Núcleo en el centro, fila debajo | (0; 0; 1,1) | Núcleo centrado, fila debajo |
| P05 | (0; 0; 1,0) | Núcleo centrado | (0; 0; 1,3) | Núcleo algo por debajo del centro |

Solo en vertical, dos claves más dentro del plano 4 (documento 07, §5):

| Apoyo | Fotograma | Punto de mira (x, y, z) | Efecto |
|---|---|---|---|
| P04a · salida | 380 | (−1,51; 2,52; 1,41) | Mundo B a la izquierda y núcleo a la derecha |
| P04c · llegada | 461 | (−1,15; −3,16; 1,20) | Núcleo a la izquierda (x −0,77); pórtico C entero del centro a la derecha (x −0,19 a +0,72), con la pieza que llega ante su hueco |

La clave de P04c cambió en la ronda 3 (antes, (0,87; −2,88; 1,01)): apunta a un punto a cuatro quintos del camino entre el eje y el centro de C. Es la única clave de cámara que cambia; la pista horizontal no se tocó.

Entre claves el punto de mira va en línea recta de una a otra, con mezcla suave (3t² − 2t³): sale y llega con velocidad nula, de modo que el encuadre reposa en cada clave. Es lo que implementa `trayectoria.py`. El eje vertical de la cámara es siempre +Z: **sin alabeo**.

## 5. Lente

Campo de visión **vertical** en grados en cada ancla. Es el valor que consume el navegador: en three.js `fov` es el campo vertical en grados [F6]; en glTF `yfov` es vertical y en radianes [F7].

| Ancla | Horizontal 16:9 | Equivale a | Vertical 9:16 | Equivale a |
|---|---|---|---|---|
| P01 | 45,8° | 24 mm | 73,7° | 24 mm |
| P02 | 32,3° | 35 mm | 54,4° | 35 mm |
| P03 | 28,4° | 40 mm | 54,4° | 35 mm |
| P04 | 45,8° | 24 mm | 73,7° | 24 mm |
| P05 | 16,5° | 70 mm | 28,8° | 70 mm |

Los milímetros son equivalentes sobre 36 mm en el lado largo y solo sirven para hablar entre personas. **No se deben pasar milímetros al navegador**: three.js convierte focal a campo usando un ancho de película de 35 mm por defecto [F6], distinto de los 36 mm de Blender [M], y el resultado no coincidiría.

Entre claves se interpola el campo (no la focal) con la misma mezcla suave: monótono, sin rebotes. En vertical la lente se mantiene en 24 mm durante los tres tiempos del plano 4.

## 6. Cómo se exporta

Lo hace `exportar.py` a partir de `blockout.blend`. Comandos en `TRASPASO.md`.

Principio tomado del referente: el contrato es el archivo. En Aether 1 la cámara se hornea, se exporta a `.glb` y se reproduce con `AnimationMixer` según el avance del scroll [F1].

### 6.1 Qué viaja en el archivo [P]

| Nombre (provisional) | Tipo | Contenido animado |
|---|---|---|
| `CAM_recorrido_H` | Cámara | Traslación y rotación horneadas, encuadre horizontal |
| `CAM_recorrido_V` | Cámara | Misma traslación; rotación del encuadre vertical |
| `MIRA_H`, `MIRA_V` | Vacíos | Posición del punto de mira. Para depurar y verificar; el navegador no los necesita para orientar |
| `LENTE_H`, `LENTE_V` | Vacíos | Campo vertical codificado en la traslación X |
| `ANCLA_P01` … `ANCLA_P05` | Vacíos | Marcadores de las anclas |

Un solo clip, `recorrido`, de 577 muestras (fotogramas 0 a 576) a 24 por segundo.

Estos nombres serían interfaz según la regla 2 de `docs/CONTRATO-PAQUETE-ARTISTICO.md`: renombrar es cambio mayor de versión. Irían a `interfaz.camaras[]`, `interfaz.clips[]` y `interfaz.marcadores[]` del manifiesto.

### 6.2 Decisiones y por qué

1. **Se hornea la orientación; no se calcula en el navegador.** Calcular «mirar a» en el navegador ahorra datos, pero hace que el encuadre dependa de código y de convenciones de eje que pueden diferir. Horneada, la orientación es la de Blender.
2. **Una muestra por fotograma, sin simplificar claves.** Esto excluye la cámara de cualquier optimización de animación posterior. Sobre lo que ocurre entre muestras:
   - *Qué dice la especificación* [F10, sección Animations]. Define tres modos, `STEP`, `LINEAR` y `CUBICSPLINE`, y el modo efectivo por defecto es `LINEAR`. Para la propiedad `rotation` describe la interpolación esférica en forma declarativa, sin palabra normativa que la imponga, y añade: «Implementations **MAY** approximate these equations to reach application-specific accuracy and/or performance targets». También indica que, si los dos cuaterniones están muy próximos (dentro de un umbral que fija cada implementación), la esférica «is replaced with the regular linear interpolation». El esquema JSON resume: «Rotation values use spherical linear interpolation» [F7]. **Consecuencia: no se puede dar por hecho que dos reproductores interpolen la rotación exactamente igual.** No se ha comprobado qué hace three.js [M].
   - *Hipótesis.* Con una muestra por fotograma, el error entre muestras queda por debajo de 1 mm en posición y de medio píxel en orientación (referencia: 1920 px en el lado largo).
   - *Cómo se mide.* `verificar.py`, sección E, evalúa el GLB a medio camino entre muestras (83 instantes por cámara) con interpolación lineal y esférica, y lo compara con la fórmula exacta en ese instante. Falla si supera la tolerancia.
   - *Qué se sabe hoy.* Con un GLB sintético generado desde la fórmula (no exportado por Blender): 0,19 mm en posición; en orientación, 0,003° en horizontal (0,12 px) y 0,012° en vertical (0,31 px), este último en el paneo del plano 4 (cifra de la ronda 3, con el punto de mira nuevo del fotograma 461; antes, 0,013° y 0,34 px). Cabe en la tolerancia, pero en vertical consume casi dos tercios de ella: **no es despreciable**, y con una muestra cada 24 fotogramas el mismo cálculo da 40 a 60 px. Falta medirlo sobre el GLB real y, en el Laboratorio 2, en el navegador.
3. **La lente va aparte.** En glTF 2.0 básico el destino de un canal de animación es una propiedad de nodo: «the value of the `path` property is one of `"translation"`, `"rotation"`, `"scale"`, or `"weights"`» [F10]; el campo de visión de la cámara no es propiedad de nodo y la especificación no lo menciona como animable. Hay una extensión para animar otras propiedades (`KHR_animation_pointer`) [M: no verificada, ni su soporte en three.js]. Se propone codificar el campo en un vacío, igual que Aether 1 usa vacíos animados como conductores [F1]. Alternativa: una tabla JSON junto al archivo; es más legible, pero rompe «un solo archivo».
4. **Dos cámaras, no una con dos modos.** La posición coincide; cambian orientación y lente. El navegador elige según la proporción de la ventana (documento 07).
5. **Sin relación de aspecto fija en la cámara.** En glTF `aspectRatio` es opcional y, si falta, se usa el de la ventana [F7].

### 6.3 Del scroll al tiempo del clip

```
tiempo = u × duración_del_clip
mezclador.setTime(tiempo)
```

`setTime` fija el tiempo global y lo multiplica por `timeScale` [F6], así que `timeScale` debe ser 1. Por comprobar [M]: qué ocurre exactamente en `u` = 1 según el modo de repetición del clip; si vuelve al inicio, se limita `u` un poco por debajo de 1 o se usa reproducción única con retención del último fotograma.

## 7. Cómo se verificaría que el navegador la reproduce igual

Es la medida que pide el perfil del especialista: diferencia entre la cámara de Blender y la reproducida en three.js. Se propone en tres niveles. El nivel 0 ya está implementado en `verificar.py` (contra `camaras.json` y contra `camaras.glb`); los niveles 1 y 2 necesitan navegador y corresponden al Laboratorio 2.

Tolerancias que aplica hoy `verificar.py`:

| Comprobación | Tolerancia |
|---|---|
| Posición evaluada por Blender contra la fórmula | 0,1 mm |
| Orientación y campo vertical contra la fórmula | 0,01° |
| Anclas contra la tabla de este documento (redondeada) | 1 cm y 0,06° |
| Alabeo | componente vertical del eje derecho ≤ 0,0001 |
| GLB en las muestras | 1 mm y 0,01° |
| GLB entre muestras | 1 mm y 0,5 px |
| Centro del protagonista en cuadro, en anclas y apoyos (sección D, con la fórmula) | dentro del 92 % central |
| Llegada a C en vertical, fotograma 461 (sección F, con la cámara de `camaras.json`): los ocho vértices de la caja de C, las cuatro esquinas del hueco, la pieza que llega y su sitio | dentro del 92 % central |
| Oblicuidad del pórtico respecto de la cámara en ese fotograma | ≤ 30° |
| La pieza que llega, respecto de su sitio | fuera aún del pórtico (más de 0,25 m) y a 1 m como mucho |
| Despeje de la cámara respecto de cualquier volumen (sección G, con las posiciones de `camaras.json`, los 577 fotogramas de cada formato) | ≥ 1,5 m |

Un punto que queda detrás de la cámara no tiene posición en pantalla. `trayectoria.py` devuelve «sin proyección» para todo lo que no esté delante del plano cercano (0,1 m), sin dividir, y el verificador lo informa como «fuera de cuadro», nunca como un número: así no aparecen valores absurdos ni `NaN` en los informes.

### Nivel 0 · Contra la fórmula

La posición de la cámara tiene fórmula cerrada (§3). Para cada fotograma exportado se compara la traslación con `posición(u)`. No necesita navegador: basta leer el archivo. Detecta errores de conversión de ejes, de escala y de numeración de fotogramas.

### Nivel 1 · Contra la referencia de Blender

1. Al generar el blockout se vuelca una tabla de referencia: para cada fotograma de muestra, la matriz de mundo de la cámara, el campo vertical y la proyección en pantalla de seis puntos de control (núcleo, centros de los tres mundos y dos puntos del suelo).
2. Una página de prueba carga el `.glb`, fija el tiempo de cada muestra, actualiza matrices y lee la matriz de mundo de la cámara, su `fov` y la proyección de los mismos seis puntos.
3. Se comparan cuatro magnitudes:

| Magnitud | Cómo se mide | Tolerancia propuesta [P] |
|---|---|---|
| Posición | Distancia entre posiciones | ≤ 1 mm |
| Orientación | Ángulo entre las dos rotaciones | ≤ 0,01° |
| Campo de visión | Diferencia de campo vertical | ≤ 0,01° |
| Puntos de control | Distancia en pantalla a 1920 × 1080 y a 1080 × 1920 | ≤ 1 px |

Las tolerancias son de partida. Referencia para juzgarlas: con el campo más cerrado (16,5° en 1080 px de alto) un píxel equivale a unos 0,015°.

Muestras: las cinco anclas, una cada 12 fotogramas (49) y diez instantes entre fotogramas elegidos con semilla fija, para comprobar también la interpolación.

La tabla de referencia y el informe irían a `validacion/` del paquete artístico, y el resultado a `medido` en el manifiesto.

### Nivel 2 · Imagen contra imagen

Render de Blender con las cajas en alambre frente a captura del navegador con las mismas cajas, superpuestos. Detecta lo que los números no ven: plano de recorte cercano, proporción de la ventana, densidad de píxeles. Necesita un navegador automatizado, que hoy no está autorizado ni instalado; queda como paso posterior.

### Errores que esta verificación debe cazar

| Error probable | Síntoma | Nivel que lo detecta |
|---|---|---|
| Conversión de ejes (Z arriba a Y arriba) | Cámara tumbada o reflejada | 0 |
| Desfase de un fotograma (duración N frente a N − 1) | Error que crece hacia el final | 0 y 1 |
| Focal en milímetros con sensor distinto | Encuadre un 3 % más abierto o cerrado | 1 (campo) |
| Campo horizontal tomado por vertical | Encuadre muy distinto en vertical | 1 (campo, puntos) |
| Proporción de la cámara no actualizada al redimensionar | Imagen estirada | 1 (puntos), 2 |
| Claves simplificadas por un optimizador | Error entre muestras, no en ellas | 1 (instantes intermedios) |
| Signo del cuaternión invertido entre claves | Giro brusco de un fotograma | 1 (orientación) |
| Suavizado del scroll aplicado dos veces | La cámara llega tarde al ancla | No lo detecta: es de integración; se mide aparte |

## 8. Qué no cubre este documento

- El resultado de ejecutar los scripts está en `EJECUCION.md` (dos ejecuciones) y resumido en `TRASPASO.md`.
- La reproducción en el navegador (niveles 1 y 2).
- El suavizado del scroll y el descanso en anclas (integración, Laboratorio 2).
- La trayectoria de las piezas (documento 03, §8): son datos de escena, no de cámara. Desde la ronda 3 su fórmula está también en `trayectoria.py`, porque el despeje de la cámara se mide contra ellas; no se exportan en el GLB.

## Fuentes

Las mismas claves que en el documento 01: **F1** Aether 1 en Codrops; **F6** código fuente de three.js (`PerspectiveCamera`, `AnimationMixer`); **F7** esquemas JSON de glTF 2.0 de Khronos (`camera.perspective`, `animation.channel.target`, `animation.sampler`) y lectura parcial de la especificación en https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html (solo se pudo leer hasta la sección de transformaciones); **F10** fuente de la especificación glTF 2.0, https://raw.githubusercontent.com/KhronosGroup/glTF/main/specification/2.0/Specification.adoc, sección Animations leída literalmente el 2026-12-09 (el tramo final del archivo, con los apéndices, no se leyó).

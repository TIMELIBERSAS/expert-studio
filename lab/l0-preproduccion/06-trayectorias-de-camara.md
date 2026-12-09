# 06 · Trayectorias de cámara

Laboratorio 0, preparación conceptual (ES-0011). Descripción geométrica, propuesta de exportación y método de verificación. Marcas de procedencia como en el documento 01 (**[F n]** leído en fuente, **[M]** de memoria sin verificar, **[P]** propuesta propia).

**Nada aquí es definitivo.** No se ha ejecutado Blender ni se ha escrito ningún script: el aislamiento no está verificado (`docs/CREATIVE-ENGINEERING.md` §6). Todos los números salen de cálculo a mano y hay que confirmarlos en el blockout.

---

## 1. Resumen

- **Una cámara.**
- **Una curva de posición:** una espiral cónica que gira 300°, se cierra de 18 m a 7 m y baja de 4,2 m a 1,4 m. Lineal en el recorrido `u`.
- **Un objetivo:** un punto de mira que se desplaza entre cinco posiciones. Hay una pista para horizontal y otra para vertical; en cada momento solo una está activa.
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
| Mundo B | azimut 135° → (−4,24; 4,24; 0) | 15° por delante del ancla P03 |
| Mundo C | azimut 255° → (−1,55; −5,80; 0) | La bisectriz entre B y C es 195°, el ancla P04 |

Los mundos no están en el mismo azimut que su ancla a propósito: si lo estuvieran, el núcleo quedaría alineado justo detrás del mundo.

**Punto estrecho.** En θ = 255° (`u` ≈ 0,95) la cámara está a 7,55 m del eje y el Mundo C a 6 m: pasa a unos 0,35 m de su borde y a 1,5 m de altura, casi a la altura de su techo. Sirve de barrido de primer término entre P04 y P05, pero hay que comprobar en el blockout que no atraviesa geometría ni corta por el plano cercano. Si no funciona, se mueve C y con él el ancla P04.

## 4. Objetivo (punto de mira)

La cámara mira siempre a un punto. Ese punto no es el protagonista: está desplazado lo necesario para que el protagonista caiga donde pide la composición (documento 02).

| Ancla | Horizontal (x, y, z) | Efecto | Vertical (x, y, z) | Efecto |
|---|---|---|---|---|
| P01 | (0; 0; 3,6) | Núcleo sobre el tercio inferior | (0; 0; 3,6) | Igual |
| P02 | (2,16; 6,59; 0,8) | Mundo A sobre el tercio izquierdo | (3,00; 5,20; 1,6) | Mundo A centrado, algo bajo |
| P03 | (−5,24; 4,01; 0,8) | Mundo B sobre el tercio izquierdo | (−4,24; 4,24; 1,4) | Mundo B centrado, algo bajo |
| P04 | (0; 0; 0,4) | Núcleo en el centro, fila debajo | (0; 0; 2,6) | Fila y núcleo en el tercio inferior |
| P05 | (0; 0; 1,0) | Núcleo centrado | (0; 0; 1,3) | Núcleo algo por debajo del centro |

Entre anclas el punto de mira se interpola con una curva suave que pasa por los cinco puntos [P: tipo de curva por decidir en el blockout; lo que importa es que se hornea fotograma a fotograma]. El eje vertical de la cámara es siempre +Z: **sin alabeo**.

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

Entre anclas el campo se interpola de forma monótona, sin rebotes.

## 6. Cómo se exportaría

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
2. **Una muestra por fotograma, sin simplificar claves.** La interpolación lineal de glTF usa interpolación esférica para las rotaciones [F7]. Con una muestra cada 1/24 s y una cámara lenta, el error entre muestras es despreciable; simplificar claves es justo lo que lo haría visible. Esto excluye la cámara de cualquier optimización de animación posterior.
3. **La lente va aparte.** En glTF 2.0 básico, los destinos de animación son traslación, rotación, escala y pesos [F7]; el campo de visión de la cámara no está entre ellos. Hay una extensión para animar otras propiedades (`KHR_animation_pointer`) [M: no verificada, ni su soporte en three.js]. Se propone codificar el campo en un vacío, igual que Aether 1 usa vacíos animados como conductores [F1]. Alternativa: una tabla JSON junto al archivo; es más legible, pero rompe «un solo archivo».
4. **Dos cámaras, no una con dos modos.** La posición coincide; cambian orientación y lente. El navegador elige según la proporción de la ventana (documento 07).
5. **Sin relación de aspecto fija en la cámara.** En glTF `aspectRatio` es opcional y, si falta, se usa el de la ventana [F7].

### 6.3 Del scroll al tiempo del clip

```
tiempo = u × duración_del_clip
mezclador.setTime(tiempo)
```

`setTime` fija el tiempo global y lo multiplica por `timeScale` [F6], así que `timeScale` debe ser 1. Por comprobar [M]: qué ocurre exactamente en `u` = 1 según el modo de repetición del clip; si vuelve al inicio, se limita `u` un poco por debajo de 1 o se usa reproducción única con retención del último fotograma.

## 7. Cómo se verificaría que el navegador la reproduce igual

Es la medida que pide el perfil del especialista: diferencia entre la cámara de Blender y la reproducida en three.js. Se propone en tres niveles. La ejecución corresponde al Laboratorio 2 (plano con cámara horneada); aquí solo se define.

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

- El script del blockout y el `.blend` (bloqueados hasta verificar el aislamiento).
- La animática, que depende de lo anterior.
- El suavizado del scroll y el descanso en anclas (integración, Laboratorio 2).
- La trayectoria de las piezas (documento 03, §8): son datos de escena, no de cámara.

## Fuentes

Las mismas claves que en el documento 01: **F1** Aether 1 en Codrops; **F6** código fuente de three.js (`PerspectiveCamera`, `AnimationMixer`); **F7** esquemas JSON de glTF 2.0 de Khronos (`camera.perspective`, `animation.channel.target`, `animation.sampler`) y lectura parcial de la especificación en https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html (solo se pudo leer hasta la sección de transformaciones).

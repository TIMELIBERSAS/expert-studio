# Evaluación: movimiento (`gsap-core`, `gsap-timeline`, `gsap-scrolltrigger`)

Tipo: técnica y artística. Protocolo en [README.md](README.md). Perfiles: `motion-designer` (partitura) y `creative-developer` (implementación). Laboratorio relacionado: L2.

Las tres skills se cargan juntas en el brazo B: en la práctica se usan como conjunto. El veredicto del caso 1 es, por tanto, del conjunto (ver README, punto 6). Requiere GSAP local en versión fijada y la decisión del fundador sobre su licencia.

## Caso 1 — Secuencia ligada al scroll (técnica)

«`partida/` trae una página con cuatro secciones y una partitura (`partitura.md`): la sección 2 queda fija mientras tres elementos entran en orden, con solapamiento; la sección 3 se desplaza en horizontal; al volver hacia arriba todo debe deshacerse. Impleméntala. Con menos movimiento, los elementos aparecen sin desplazarse y nada queda fijo.»

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Fidelidad a la partitura | Llevar el scroll a 9 posiciones fijadas en la partitura y leer `transform` y `opacity` de cada elemento | Dentro de ±2 % del valor esperado |
| 2 | Reversibilidad | Ir de 0 a máximo y volver a cada posición | Mismo estado que a la ida (±1 %) |
| 3 | Scroll brusco | Saltar de 0 a máximo en un cuadro y volver | Estado final correcto; ningún elemento a medio camino |
| 4 | Redimensionar | Cambiar de 1280×720 a 390×844 a mitad de página | Las 9 posiciones siguen cumpliendo la prueba 1 tras recalcular |
| 5 | Mapeo lineal | En el tramo horizontal, muestrear 10 posiciones | Desplazamiento proporcional al scroll (R² ≥ 0,99) |
| 6 | Menos movimiento | Emular `reduce` y recorrer la página | Ningún `transform` de traslación animado; ninguna sección fija; mismo contenido visible |
| 7 | Limpieza | Desmontar y montar la sección 5 veces; contar disparadores y animaciones vivas | Constante |
| 8 | Producción | Buscar marcadores de depuración | Ninguno |
| 9 | Consola | Toda la sesión | 0 errores |

Nota: el ejemplo de scroll horizontal de `gsap-scrolltrigger` contiene una errata (`Max.max`). Si el brazo B la copia y falla la prueba 9, se registra como daño causado por la skill.

## Caso 2 — Scroll que gobierna una animación horneada (técnica; depende de L2)

«`partida/plano.glb` trae una cámara y un clip horneados y `sincronia.md` (ancla → fotograma → segundo). Haz que el scroll recorra el clip.»

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Pose por ancla | En cada ancla, leer posición y orientación de la cámara y compararlas con las exportadas desde Blender | Error ≤ tolerancia de L2 (provisional: 1 % de la distancia al objetivo y 0,5°) |
| 2 | Sin doble curva | 20 posiciones entre dos anclas: tiempo del clip frente a scroll | Lineal (R² ≥ 0,99), salvo suavizado declarado |
| 3 | Independencia del reloj | Repetir la prueba 1 limitando a 30 cuadros por segundo | Mismo resultado |
| 4 | Eventos | Cruzar cada marcador en ambos sentidos | Se dispara una vez por cruce |

**Línea de base:** ninguna skill instalada cubre este caso; se espera que A y B empaten y su resultado no aprueba ni retira ninguna skill. Queda como referencia para la futura `threejs-baked-animation`.

## Comparativa artística

- **Encargo:** «Diseña e implementa la entrada de la sección 1 (titular, subtítulo, imagen y botón) en menos de 1,2 s.» Sin partitura: decide el especialista.
- **Material:** grabación a 60 cuadros por segundo de cada brazo, a velocidad normal y a ¼, en escritorio y móvil.
- **Rúbrica (0–4):** propósito (¿el orden guía la lectura?) · ritmo (duraciones y solapamientos) · curvas (¿entran desacelerando, sin rebotes gratuitos?) · sobriedad (¿se podría quitar algún movimiento sin perder nada?) · coherencia con la marca.
- **Quién revisa:** `motion-designer` o `art-director` en otro proveedor, a ciegas, sin leer el código.
- **Pasa la comparativa artística:** ninguna dimensión bajo 2 y promedio ≥ 3. No concede la aprobación de la skill: es condición de **veto** sobre el veredicto del punto 6 del README (todas las pruebas numeradas y confirmación estadística). La dirección la confirma el fundador.

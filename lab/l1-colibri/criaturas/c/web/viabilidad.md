# Viabilidad del plumaje en tiempo real — conclusión (ES-0034, entregable 7)

Cifras y capturas de la versión `5879041` de la página: garganta de 560 escamas en primer plano y una primaria.

## Qué se midió y con qué valor

Fuente: `medidas/barrido-capturas.json` (generado por `capturar.mjs --medir`, 2026-12-10 13:04 UTC, 0 errores).

- Categoría: **sin pantalla, GPU física** (Chromium 156 sin interfaz, ANGLE sobre AMD Radeon integrada, WebGL 2).
- El perfil «móvil» es **emulación** (lienzo de 780 × 1688, táctil, CPU ×4). La GPU no se emula.
- Equipo cargado (9–17 sobre 16 núcleos durante la medida): los milisegundos son ruidosos.
- **Ninguna cifra es de un equipo real ni de un móvil real.** No hay fps en este documento.

Escritorio, lienzo de 1440 × 900:

| Nivel | Escamas | Llamadas | Triángulos | Capas por píxel cubierto (sin / con profundidad) | Pantalla cubierta | Texturas propias |
|---|---|---|---|---|---|---|
| Héroe | 560 × 96 tri | 3 | 54.704 | 3,90 / 2,02 | 58 % | 4 MB |
| Medio | 560 × 12 tri | 3 | 7.268 | 3,58 / 1,98 | 58 % | 4 MB |
| Modesto | malla lisa + mapas | 2 | 2.050 | 1,01 / 1 | 67 % | 12 MB |
| Pila de 8 tarjetas | — | 1 | 16 | 5,57 / 5,57 | 87 % | 0,25 MB |

Llamadas y triángulos son iguales en el perfil móvil. Allí la muestra cubre menos pantalla (21 %, 21 %, 24 % y 47 %)
y las capas son casi las mismas (3,77 / 1,98; 3,48 / 1,94; 1,01 / 1; 5,20 / 5,20).

Coste relativo del material, en ms por cuadro forzado (cuarenta cuadros y una lectura que obliga a terminar).
Solo vale para comparar entre sí celdas del mismo perfil:

| Nivel | Película propia | `iridescence` | Control sin efecto |
|---|---|---|---|
| Héroe, escritorio / móvil emulado | 4,3 / 2,0 | 6,4 / 3,0 | 3,4 / 2,3 |
| Medio | 4,1 / 1,7 | 4,9 / 2,5 | 2,7 / 1,6 |
| Modesto | 1,7 / 1,0 | 3,2 / 2,0 | 2,0 / 2,0 |
| Pila | 9,1 / 6,7 | 21,2 / 11,5 | 9,3 / 8,0 |

El perfil móvil sale más barato que el escritorio solo porque la muestra ocupa menos píxeles en un lienzo vertical.
No dice nada de un móvil.

## Qué dicen las medidas

1. **Las llamadas de dibujo no son el problema.** Con instancias, toda la garganta es una llamada.
2. **Los triángulos casi no pesan.** Héroe y medio cubren los mismos píxeles con 54.704 y 7.268 triángulos y cuestan
   casi lo mismo con la película propia (4,3 y 4,1 ms en escritorio). Siete veces más geometría, sin diferencia fiable.
3. **El coste está en el píxel y en las capas.** El modesto, con una sola capa, cuesta menos de la mitad que el medio
   (1,7 frente a 4,1) cubriendo más pantalla. La pila, con 16 triángulos y cinco capas y media, es lo más caro medido.
4. **`iridescence` de `MeshPhysicalMaterial` es lo más caro en todos los niveles**: en la pila, 2,3 veces la película
   propia en escritorio (21,2 frente a 9,1) y 1,7 veces en el perfil móvil. La película propia queda cerca del material
   estándar sin efecto (por encima en héroe y medio, igual o por debajo en modesto y pila). Los factores exactos no
   son fiables con esta carga; el orden se repite en las dos tandas de medida.
5. **La prueba de profundidad ahorra la mitad de los fragmentos** en las escamas opacas (3,90 → 2,02 capas). **De las
   tarjetas recortadas no se puede concluir nada sobre la profundidad:** el contador sustituye los materiales por uno
   plano SIN la máscara de recorte, así que el 5,57 → 5,57 de la pila cuenta tarjetas completas, no la parte que
   sobrevive al recorte. Ese 5,57 vale como techo de los fragmentos que se rasterizan (el recorte descarta después de
   ejecutar parte del sombreador); cuánto ahorraría la prueba de profundidad con el recorte real, ordenando de
   delante hacia atrás o con una pasada previa de profundidad, no está medido.

## Juicio propio sobre el aspecto (no medido)

Mirando `capturas/matriz-escritorio-p015.jpg`, `-p050.jpg` y `-p085.jpg` (reducidas a 640 px; se juzgó sobre las
capturas originales de 1440 × 900):

- **Película propia, héroe**: ya se leen plumas redondeadas y solapadas, una a una, con base casi negra, cobalto y
  ultramar, y destello que cambia de sitio con el ángulo. La primaria muestra raquis, barbas estriadas y punta lila.
  Es la que se acerca al objetivo. Defectos: el filo lila de las escamas es demasiado claro y uniforme en las filas
  altas (tira a lavanda, no a rosado cálido); no hay reflejo cian marcado; las plumas flotan sin sombra entre ellas.
- **Película propia, medio**: se sostiene a este tamaño; las escamas son más angulosas y algunas dejan ver huecos.
- **Modesto**: **no funciona de cerca**. El mapa de normales se lee como bandas horizontales y tejas, no como plumas,
  y el borde pierde la silueta dentada. Vale como degradación lejana, no para la garganta.
- **`iridescence` estándar**: lavanda y azul claro sin negro en ningún ángulo; las escamas parecen esquirlas de
  plástico. En la prueba de grosores anterior (150–500 nm, versión `83da96e`) ninguno dio cobalto sobre sombra.
  **No sirve para la garganta.**
- En la matriz el parche queda cortado por el borde izquierdo de cada celda: defecto de encuadre de la página.
- Grosor, índice y paleta son ajuste a ojo, no cálculo. El color no está validado contra fotografía.

## Conclusión

**Aguanta el tiempo real** (con la reserva de que falta el equipo real):

- Un colibrí con escamas instanciadas de nivel medio en cabeza, garganta y pecho, alas y cola como pocas plumas largas
  con mapa de barbas, y sombreado propio de película. Orden de magnitud esperable: decenas de miles de triángulos y
  unas diez llamadas. Mientras el personaje ocupe una parte moderada de la pantalla, el coste por píxel queda contenido.
- El destello dependiente del ángulo: es la razón para hacerlo en tiempo real, porque responde al giro y al cursor,
  y un vídeo no.
- La geometría del nivel héroe es asumible en un plano medio; lo que hay que vigilar son las capas, no los triángulos.

**Pide prerender:**

- El primer plano de garganta con el acabado de las láminas de referencia: sombra propia entre plumas, luz que
  atraviesa los bordes, desenfoque. La página no tiene sombras ni oclusión real; añadirlas es otra pasada por píxel
  sobre lo que ya es el cuello de botella.
- Cualquier plano donde el plumaje llene la pantalla de un móvil con varias capas: es el caso de la pila, el más caro.
- Plumón, barbas sueltas y contraluz translúcido: exigirían mezcla alfa u ordenación, descartadas aquí.

**Recomendación**: híbrido, como apunta la investigación: los planos de lucimiento prerenderizados y el personaje
en tiempo real, con nivel medio y película propia, donde haya interacción. El nivel modesto solo para lejos.

## Qué falta medir en equipo real

1. Tiempo de cuadro con pantalla y refresco reales, en un portátil con gráfica integrada y en dos móviles (uno de
   gama media con dos o tres años). Con el personaje entero, no con un parche.
2. El caso de la pila en móvil: las GPU móviles por mosaicos tratan distinto el recorte (`discard`) y el
   sobredibujado; aquí no hay ningún dato sobre eso.
3. Coste de MSAA con `alphaToCoverage` en móvil y si el navegador concede el contexto con antialias.
4. Calentamiento y caída de rendimiento sostenida a los pocos minutos; consumo de batería.
5. Tiempo de compilación de sombreadores y de generación de mapas al cargar (aquí se generan en código al abrir).
6. Memoria de texturas con compresión real: los 12 MB del nivel modesto son sin comprimir.
7. Repetir este barrido con el equipo en reposo: los milisegundos de hoy solo ordenan, no cuantifican.

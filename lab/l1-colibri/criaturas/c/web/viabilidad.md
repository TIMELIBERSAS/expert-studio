# Viabilidad del plumaje en tiempo real — conclusión (ES-0034, entregable 7)

Estado: **provisional**. Las cifras son de la versión `83da96e` de la página (escamas pequeñas, muestra lejana).
La versión actual agranda las escamas y acerca la cámara: cambian triángulos, cobertura y sobredibujado, y hay que
volver a medir (comandos en `TRASPASO.md`). La dirección de la conclusión no depende de esas cifras; su tamaño sí.

## Qué se midió y con qué valor

Fuente: `medidas/barrido-capturas.json` (generado por `capturar.mjs --medir`, 2026-12-10).

- Categoría: **sin pantalla, GPU física** (Chromium 156 sin interfaz, ANGLE sobre AMD Radeon integrada, WebGL 2).
- El perfil «móvil» es **emulación** (tamaño, relación de píxeles, táctil, CPU ×4). La GPU no se emula.
- El equipo estaba **saturado** (carga 22–29 sobre 16 núcleos). Los milisegundos son ruidosos.
- **Ninguna cifra es de un equipo real ni de un móvil real.** No hay fps en este documento.

| Nivel | Escamas | Llamadas | Triángulos | Capas por píxel cubierto (sin / con profundidad) | Texturas propias |
|---|---|---|---|---|---|
| Héroe | 2.728 × 40 tri | 3 | 110.064 | 3,58 / 1,96 | 4 MB |
| Medio | 936 × 8 tri | 3 | 8.036 | 2,92 / 1,84 | 4 MB |
| Modesto | malla lisa + mapas | 2 | 2.050 | 1 / 1 | 12 MB |
| Pila de 8 tarjetas | — | 1 | 16 | 5,02 / 5,02 | 0,25 MB |

Llamadas, triángulos y capas son deterministas: no dependen de la carga del equipo. Son iguales en el perfil móvil
salvo la cobertura (la muestra ocupaba el 18 % de la pantalla en escritorio y el 15 % en el perfil móvil).

Coste relativo del material, en ms por cuadro forzado (cuarenta cuadros y una lectura que obliga a terminar).
Solo vale para comparar columnas y filas entre sí:

| Nivel | Película propia | `iridescence` | Control sin efecto |
|---|---|---|---|
| Héroe, escritorio / móvil emulado | 4,1 / 6,9 | 5,1 / 7,6 | 4,0 / 4,9 |
| Medio | 2,7 / 3,2 | 3,6 / 3,2 | 2,0 / 2,4 |
| Modesto | 1,4 / 1,4 | 3,6 / 2,0 | 1,7 / 1,2 |
| Pila (68 % de pantalla, 5 capas) | 6,1 / 6,9 | 15,0 / 16,6 | 8,6 / 8,1 |

## Qué dicen las medidas

1. **Las llamadas de dibujo no son el problema.** Con instancias, todo el parche es una llamada; el personaje entero
   cabría en una decena.
2. **Los triángulos tampoco, en el nivel medio.** 8.000 triángulos para 936 escamas es poco. El héroe (110.000 en un
   parche) no escala a un cuerpo entero sin reducir por distancia.
3. **El coste está en el píxel.** La pila lo aísla: 16 triángulos cuestan más que 110.000 porque cubren más pantalla
   con cinco capas. Es la medida que más importa y la que peor se traslada a un móvil.
4. **`iridescence` de `MeshPhysicalMaterial` cuesta en la pila unas 2,4 veces la película propia** (15,0 frente a
   6,1; 16,6 frente a 6,9). La película propia sale incluso por debajo del material estándar sin efecto, porque no
   muestrea el entorno. Diferencia grande y repetida en los dos perfiles; el factor exacto, no fiable con esta carga.
5. **La prueba de profundidad ahorra casi la mitad de los fragmentos** en las escamas opacas (3,58 → 1,96 capas).
   En las tarjetas recortadas no ahorra nada con el orden de envío actual (5,02 → 5,02): habría que ordenarlas de
   delante hacia atrás o dibujar antes una pasada de profundidad.

## Juicio propio sobre el aspecto (no medido)

Mirando `capturas/matriz-escritorio-p050.png` y `medidas/khr-escritorio-p050.png`:

- **Película propia**: da la base casi negra, el destello que se rompe y la primaria con barbas estriadas y punta
  lila. Es la que se acerca al objetivo. En la versión medida las escamas eran grano, no plumas: corregido, sin ver.
- **`iridescence` estándar**: lavanda lechosa y plana en los seis grosores probados (150–500 nm), sin negro. A 220 y
  430 nm vira a turquesa; ninguno da cobalto profundo sobre sombra. Es película de una capa sobre un metal que
  refleja todo el entorno: no puede apagarse. **No sirve para la garganta.** Podría servir, muy rebajada, para un
  satinado secundario, pero cuesta más que la propia.
- **Nivel modesto**: el mapa de normales se lee como tejido, no como plumas, y pierde la silueta dentada del borde.
  Vale para lejos o para el cuerpo en segundo plano, no para un primer plano de garganta.
- Los grosores y la paleta son ajuste a ojo, no cálculo. El color no está validado contra fotografía.

## Conclusión

**Aguanta el tiempo real** (con la reserva de que falta el equipo real):

- Un colibrí con escamas instanciadas de nivel medio en cabeza, garganta y pecho, alas y cola como pocas plumas largas
  con mapa de barbas, y sombreado propio de película. Orden de magnitud esperable: decenas de miles de triángulos y
  unas diez llamadas. El personaje ocupa una parte pequeña de la pantalla, que es lo que contiene el coste por píxel.
- El destello dependiente del ángulo: es la razón para hacerlo en tiempo real, porque responde al giro y al cursor,
  y un vídeo no.

**Pide prerender:**

- El primer plano de garganta con el acabado de las láminas de referencia: sombra propia entre plumas, luz que
  atraviesa los bordes, desenfoque, miles de escamas con relieve. La página no tiene sombras ni oclusión real;
  añadirlas es otra pasada por píxel sobre lo que ya es el cuello de botella.
- Cualquier plano donde el plumaje llene la pantalla en un móvil: es el caso de la pila, y es el más caro.
- Plumón, barbas sueltas y contraluz translúcido: exigirían mezcla alfa u ordenación, descartadas aquí.

**Recomendación**: híbrido, como apunta la investigación: los planos de lucimiento prerenderizados y el personaje
en tiempo real, con nivel medio y película propia, donde haya interacción; el nivel modesto como degradación.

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

# Mundo de Travel — «Telar de noches» (ES-0029)

Exploración de laboratorio. Nada aquí es dirección artística aprobada: la valida el fundador viéndola.
De Travel solo se afirma lo que dice el encargo: es un PMS hotelero. Todo lo demás es interpretación artística.

## La idea espacial, en cinco líneas

1. El espacio es un tejido hueco: la **urdimbre** son las noches (96 meridianos) y la **trama** son las estancias, tramos de luz con principio y fin tendidos cada uno en su carril.
2. En un carril dos tramos nunca se pisan; entre ellos queda hilo desnudo. El orden del mundo es ese: duraciones medidas en noches que encajan sin solaparse.
3. Todo el tejido gira despacio a través de una única línea fija, la **costura**: «esta noche». Es lo único que no se mueve.
4. Lo que la costura atraviesa está habitado y es cálido (noches ya dormidas, llenas; noches que faltan, en contorno). Lo que aún no llega es contorno azul; lo que pasó es brasa azul que se apaga hacia la espalda.
5. De lejos es un grano azul con una hebra cálida; a media distancia, un capullo de trazos iluminado solo por un costado; dentro, un túnel donde cada estancia se descompone en sus noches.

## Por qué solo puede ser Travel

Juicio propio. La materia de este mundo no es el objeto (no hay nada hotelero dibujado) sino la unidad con la que trabaja quien usa un PMS: **la noche de una habitación**, que caduca al pasar y no admite dos ocupantes. De ahí salen las tres reglas que dan la forma y que no sirven igual a otro producto: los tramos se miden en noches enteras, no se solapan en su carril, y existe un único «ahora» que es una noche y lo divide todo en por venir, habitado y pasado. Un servicio que se mide en minutos o un proceso que se ramifica pedirían otra gramática. El acento cálido tampoco es decorativo: marca lo único que está ocurriendo de verdad esta noche.

## Las tres direcciones y la elección

| | Dirección | Qué organiza el espacio | Captura |
|---|---|---|---|
| A | Telar de noches | Tramos con principio y fin sobre un tejido que gira a través de «esta noche» | `capturas/boceto-a-escritorio-p050.png` |
| B | Umbrales | Velos concéntricos entreabiertos, más cálidos hacia dentro | `capturas/boceto-b-escritorio-p050.png` |
| C | Lluvia suspendida | Hilos verticales detenidos; un plano horizontal enciende los que cruza | `capturas/boceto-c-escritorio-p050.png` |

**Elegida: A.** Es la única en la que la forma sale de cómo se trabaja (noches, carriles, un ahora) y no de cómo se siente llegar; y la única con silueta propia a media distancia.
B habla del huésped y con otro color sería el «núcleo» de cualquier producto; C se lee como lluvia o como torres y no tiene silueta.

## Tres escalas (capturas en `capturas/`)

- **Lejano** (`alto-escritorio-p000`, `bajo-movil-p000`): halo azul tenue y una hebra cálida inclinada, la costura. No se resuelve el tejido.
- **Medio** (`alto-escritorio-p050`): tonel de trazos, brillante junto a la costura y oscuro en la espalda. La boca deja ver el interior.
- **Dentro** (`alto-escritorio-p100`, `bajo-movil-p100`): la costura como línea de fuga; cada cinta muestra sus noches como celdas. La mitad oscura del encuadre es el sitio del colibrí.

## El colibrí y los anclajes

Entraría por la boca (`llegada`), volando sobre el eje a contracorriente del giro, y quedaría suspendido junto a la costura (`esta-noche`): el azul del personaje contra el único punto cálido y quieto. El mundo exporta cinco `anclajes` con posición y dirección: `llegada`, `esta-noche`, `porvenir`, `memoria`, `salida`. Un hilo hacia otro mundo saldría de `porvenir` y uno que llega entraría por `memoria`. Son enganches **artísticos**: no describen ninguna integración ni flujo de datos entre productos.

## Presupuesto

Geometría por cuadro del módulo (contada por `renderer.info`, restando el fondo de la página). Llamadas de dibujo: 5 en los tres niveles.

| Nivel | Estancias | Triángulos | Segmentos de línea | Puntos |
|---|---|---|---|---|
| alto | 859 | 13 794 | 5 120 | 1 800 |
| medio | 599 | 7 238 | 3 072 | 900 |
| bajo | 380 | 3 090 | 1 216 | 320 |

Cuadro medido con `capturar.mjs --gpu --medir` (3 s por paso; Chromium **sin pantalla** con GPU física AMD Radeon integrada; **ninguna cifra es equipo real ni móvil real**):

| Nivel · perfil | Cuadros por segundo (lejos / medio / dentro) | Carga del equipo | Archivo |
|---|---|---|---|
| alto · escritorio 1440×900 | 60 / 59,67 / 60 | 12–14 | `capturas/alto-capturas.json` |
| bajo · móvil emulado 390×844, CPU ×4 | 60 / 60 / 60 | 12–14 | `capturas/bajo-capturas.json` |
| medio · escritorio | 35,14 / 38,03 / 37,54 | 37–48 (saturado) | `medidas/medio-capturas.json` |
| medio · móvil emulado | 54,34 / 43,91 / 41,13 | 37–48 (saturado) | `medidas/medio-capturas.json` |
| bajo · móvil emulado, **por software** | – / 2,58 / 2,57 | — | `medidas/bajo-software-capturas.json` |

La fila de «medio» no es comparable con las otras: se midió dos veces y las dos coincidieron con el equipo saturado por otros procesos (carga 37–48 con 16 núcleos lógicos). No demuestra que medio sea más lento que alto; hay que repetirla en reposo. El coste de `render()` en el hilo principal fue de 0,25–0,43 ms en alto y 0,74–1,37 ms en bajo con CPU ×4. El límite de 60 es el refresco: no se sabe cuánto margen queda por encima.

## Qué es provisional

- **Calidez**: en el nivel bajo el ámbar se lee rosado y apagado junto a la costura. El tono exacto del acento está sin cerrar.
- **Silueta**: el tonel aún puede leerse como «cilindro de datos». La inclinación, el deshilachado de las bocas y la proporción son primeras decisiones.
- **Halo lejano**: el grano azul es demasiado redondo; el carácter lo pone solo la hebra.
- **Chispa lima** de llegada: existe (en 4 de cada 10 llegadas, unos 5 s mientras el tramo cruza la costura) pero no aparece en ninguna captura fija; no está juzgada.
- **Reparto de estancias**: duraciones y huecos son una distribución inventada con semilla fija (20261210). No representa datos de ningún hotel.
- **Movimiento**: una noche cruza la costura cada 7 s. No se ha visto en vídeo, solo en fotogramas.
- Sin lector de pantalla ni prueba con personas. Movimiento reducido: el mundo queda en una fase fija (comprobado solo que no da errores).

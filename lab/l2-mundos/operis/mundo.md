# ES-0030 · Mundo de Operis — «El devanado»

Exploración de laboratorio. Nada aquí es dirección aprobada: la valida el fundador viéndola.
De Operis solo se afirma lo que dice el encargo: formación en pensamiento por procesos con IA.

## La idea espacial, en cinco líneas

1. **Materia:** solo hay filamentos, es decir, trayectorias. Ninguna superficie, ningún objeto: pensar es recorrer.
2. **Organización:** un nudo (todo a la vez) que no se corta; se hace pasar por cinco pasos. En cada paso el haz se aprieta y sale un poco más peinado, hasta quedar en secuencia.
3. **Luz:** no hay lámparas; la luz viaja por los filamentos. En el nudo chispea sin compás; después avanza un paso, se detiene, avanza otro, y todo el mundo late a la vez.
4. **Escala y ritmo:** el nudo es denso y pequeño; los pasos se suceden cada vez más juntos y el último tramo es largo y despejado. Aprender deja espacio: el aire (las motas) se limpia paso a paso.
5. **Movimiento:** el desorden respira (vaivén lento, proporcional a cuánto desorden queda); lo ordenado está quieto y solo lo recorre la luz.

## Tres direcciones y por qué A

| | Dirección | Boceto |
|---|---|---|
| A | **El devanado**: nudo → pasos → secuencia | `capturas/boceto-a-escritorio-p050.png` |
| B | **El punto de vista**: una nube que solo se ordena vista desde el eje de llegada | `capturas/boceto-b-escritorio-p050.png` |
| C | **Las vueltas**: una sola trayectoria que, vuelta a vuelta, se asienta en espiral | `capturas/boceto-c-escritorio-p050.png` |

Criterio: A es la única cuya silueta ya es un proceso (un antes, unos pasos, un después), se lee a las tres escalas y se puede recorrer en la dirección de llegada.
B muere con la órbita libre y no tiene silueta; C se lee como un objeto (un muelle) y habla de repetir, no de ordenar. A hereda lo mejor de B: desde dentro, mirando a lo largo, los filamentos se alinean.

## Por qué solo puede ser Operis

No ilustra un aula ni un diagrama: su forma es una metáfora artística del pensamiento por procesos (no una promesa que Operis haga: de Operis solo consta su descripción de una línea), y con otro color seguiría significando «lo enredado se vuelve secuencia pasando por pasos». Un punto de venta o un hotel no son eso. Juicio propio; falta que lo confirme alguien que no haya leído este texto.

## Las tres escalas (capturas con `?evidencia`, ver TRASPASO)

- **Lejano** (`mundo-escritorio-p000`, `mundo-bajo-movil-p000`): un punto azul con una cuenta brillante y un cuello: no es redondo, apunta hacia donde se devana.
- **Medio** (`…-p050`): nudo, cinturas que se amortiguan y abanico que se abre; cabos sueltos arriba y abajo.
- **Dentro** (`…-p100`): entre las capas del tramo despejado, mirando hacia atrás; lo cercano es limpio y lo lejano (pasos y nudo) se hunde en la oscuridad.

## Color

Azul de marca como identidad (toda la materia). Acento propio y contenido: un **arena cálido** que solo lleva la luz que ya ha pasado por algún paso; nunca en el nudo. Lima: un único filamento, y solo donde ya hay orden. Sin floración ni posprocesado.

## El colibrí y los anclajes

El colibrí entraría de lado para que se vea la silueta, giraría hacia el extremo abierto y se metería entre las dos capas centrales siguiendo el filamento lima, hasta quedar suspendido en `suspension`, mirando hacia el nudo. No se posa: no hay dónde.

`anclajes` (coordenadas locales, exportados por el módulo): `origen` (detrás del nudo, por donde llegaría lo enredado), `suspension`, `salida-alta` y `salida-baja` (cabos ordenados que se sueltan hacia otro mundo), `fin` (continuación del viaje). Son relaciones **artísticas**: no representan ningún flujo de datos ni integración entre productos.

## Presupuesto

| Nivel | Filamentos | Triángulos | Puntos | Llamadas | Texturas |
|---|---|---|---|---|---|
| alto | 168 | 73 586 | 2 240 | 4 | 0 |
| medio | 112 | 35 618 | 1 260 | 4 | 0 |
| bajo | 64 | 13 954 | 580 | 4 | 0 |

Cuadro medido (`medidas/*-capturas.json`, Chromium **sin pantalla con GPU física**; el perfil móvil es **emulación**; ninguna cifra es equipo real ni móvil real). Cuadros por segundo en lejano / medio / dentro:

| Nivel | Escritorio 1440×900 | Móvil emulado 390×844 (lienzo a 1,5×) |
|---|---|---|
| alto | 38 / 31 / 20 | 37 / 25 / 41 |
| medio | 42 / 57 / 47 | 39 / 34 / 50 |
| bajo | 31 / 49 / 42 | 46 / 33 / 48 |

**Estas cifras no sirven para decidir:** el equipo estaba saturado por otros trabajos (carga ≈ 39 según `carga_del_sistema`) y varían sin relación con la escena (el nivel bajo en móvil con movimiento reducido dio 60 en la misma sesión). El coste de `render()` en el hilo principal fue de 0,5–2,6 ms en medio y dentro, en escritorio, para los tres niveles. Queda pendiente medir con el equipo libre y en un teléfono físico (lo hace el orquestador).

## Qué es provisional

- Todo el color y el brillo: afinados a ojo sobre capturas, sin pantalla real.
- La vista interior: visto a lo largo, el tramo desordenado dibuja quiebros angulosos (sobre todo en nivel bajo, 110 muestras por filamento). La niebla los aleja; no los resuelve.
- El punto lejano tiene carácter pero poca cola: a esa distancia el abanico casi no aporta luz.
- La orientación en vertical (el cauce sube) la pone la página, no el módulo.
- El número de pasos (cinco) es compositivo: no corresponde a ningún temario ni método del producto.
- El nombre «el devanado» es de trabajo.

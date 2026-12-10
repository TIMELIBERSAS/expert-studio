# Mundo de Gastro — la celda de servicio (ES-0028)

Exploración de laboratorio. No es dirección artística definitiva: la valida el fundador viéndola.
De Gastro solo se afirma lo que es: POS y carta digital para restaurantes.

## La idea espacial, en cinco líneas

1. El espacio es **una vuelta**, no un lugar: corrientes cerradas que nunca se detienen ni se van.
2. Suben **calientes** por una garganta estrecha y retorcida (el fuego), cruzan un umbral fino de ondas (el pase) y se abren.
3. Se **enfrían** sobre una bóveda amplia y lenta (el salón), donde encienden pequeños corros al pasar, y vuelven a entrar por abajo.
4. La celda es **excéntrica**: un lado largo, suelto y tranquilo; otro corto, denso y rápido. La garganta no está en el centro.
5. El ritmo son **oleadas**: los pulsos corren deprisa por la garganta, se demoran en el salón y hacen cola antes del fuego.

## Por qué solo puede ser Gastro (juicio propio)

- La forma la causa el **calor**: una celda de convección es lo que hace la materia cuando se calienta por un lado. Sin fuego no hay forma. Con otro color no sirve para un hotel ni para un curso.
- Lo que el producto es para quien lo usa es **el pase**: el umbral fino entre dos regímenes (sala tranquila, cocina apretada) por el que todo cruza dos veces. Aquí el pase es literalmente la frontera donde la corriente cambia de temperatura, de velocidad y de anchura.
- La asimetría sala/cocina, la espera antes del fuego y la sobremesa (el corro que tarda en apagarse) son relaciones del servicio, no adornos. Cada corro tiene un hueco: siempre falta alguien.
- No hay ningún objeto: ni mesas, ni platos, ni edificio. Los «corros» son anillos de puntos; el «hogar» es una luz.

## Las tres direcciones (capturas en `capturas/boceto-*.png`)

| | Dirección | Gramática | Veredicto |
|---|---|---|---|
| A | La celda de servicio | Vuelta cerrada movida por el calor | **Elegida** |
| B | Los pliegues de la carta | Hojas en abanico desde un lomo, con renglones | Se lee como pluma o libro: ilustra el objeto |
| C | La sobremesa | Corros dispersos y caminos entre ellos, sin centro | Sin silueta a distancia; serviría para cualquier red |

**Criterio de elección:** A es la única cuya forma tiene una causa propia de Gastro (el calor y la vuelta) y se sostiene en las tres escalas: de lejos un corazón cálido descentrado en un halo azul, a media distancia una silueta ladeada, dentro una columna con bóveda. De C se rescatan los corros, ya dentro de A.

## Tres escalas

- **Lejano:** un punto azul con una veta cálida descentrada (`escritorio-p000.png`).
- **Medio:** silueta ovoide ladeada; garganta cobre a un lado, salón largo con corros al otro (`*-p050.png`).
- **Dentro:** la cámara queda en el hueco de la celda mirando la columna; arriba, las ondas del pase (`*-p100.png`, sin versionar por peso).

## Paleta

Oscuridad; azul `#2450c4` (identidad) y `#a9c4ff` (pulso frío); acento propio **brasa** `#c9743a` / `#f0b27a`, contenido en la garganta y el hogar; lima `#b7d64c` solo en cinco chispas del pase. Sin posprocesado ni resplandor de pantalla completa.

## Presupuesto (del módulo, sin la página)

| Nivel | Corrientes × tramos | Triángulos | Puntos | Llamadas |
|---|---|---|---|---|
| alto | 420 × 128 | 107 652 | 5 704 | 4 |
| medio | 260 × 96 | 50 052 | 2 528 | 4 |
| bajo | 110 × 80 | 17 732 | 850 | 4 |

Triángulos y puntos: leídos de `renderer.info` (escena completa menos los 960 triángulos, 260 puntos y 2 llamadas de la página). Sin texturas, sin luces, sin sombras.

**Cuadro medido** (`capturas/capturas.json`, `medidas/medio-capturas.json`; Chromium **sin pantalla** con GPU integrada AMD, 3 s por paso; **no es equipo real ni móvil real**):

| Nivel y perfil | Lejano | Medio | Dentro |
|---|---|---|---|
| alto · escritorio 1440×900 | 59,7 c/s | 54,0 c/s | 28,8 c/s |
| medio · escritorio 1440×900 | 58,7 c/s | 55,7 c/s | 55,6 c/s |
| medio · móvil **emulado** 390×844 | 60,0 c/s | 58,7 c/s | 41,1 c/s |
| bajo · móvil **emulado** 390×844 | 46,3 c/s | 59,4 c/s | 60,0 c/s |

Es una sola pasada por nivel y el equipo se comparte con otros procesos (la carga está en `carga_del_sistema` de cada JSON): no hay repeticiones versionadas, así que estas cifras no dan ni media ni dispersión. La única caída clara de la tabla es el interior en nivel alto. **Hipótesis, no medida:** se debe al sobredibujado de las cintas aditivas cercanas más que a la geometría; ninguna medición aportada aísla esa causa (haría falta repetir el mismo encuadre variando solo la resolución o solo el número de corrientes). Que el nivel bajo «sirve para móvil» es una expectativa razonable por presupuesto, **no medida en un teléfono**.

## El colibrí y los anclajes

El colibrí llegaría por el lado largo, bajando sobre la bóveda del salón, y se suspendería **sobre el pase** (`boca`), en la corriente tibia que sale de la garganta: como ante una corola. La cámara sigue de largo y entra por el hombro (`umbral`) hasta el hueco.

`anclajes` (posición y dirección en el espacio de `grupo`, actualizadas en cada `actualizar`): `boca`, `umbral`, `salon` (punta larga: salida natural de un filamento), `fuego` (bajo el hogar: entrada natural), `trastienda` (lado corto, secundario). Son enganches **artísticos**: no representan ninguna integración real entre productos.

## Qué es provisional

- Todos los valores de intensidad, anchura y color: ajustados a ojo sobre capturas sin pantalla.
- El encuadre «dentro» sigue denso; pide menos corrientes cerca de la cámara o desenfoque real. No se tocó en la ronda 2: aligerarlo cambia el sombreador y dejaría sin valor las capturas y medidas versionadas, así que no es un cambio pequeño. Queda declarado.
- La silueta media puede leerse como ovoide genérico según el ángulo; la vista alta (se ve la boca) es la que la distingue.
- El recorrido de cámara es del banco de pruebas, no de la película.
- Sin colibrí en escena: su entrada está descrita, no probada.

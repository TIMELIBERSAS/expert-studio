# Láminas de la malla V2 (ES-0019, ronda 2)

Las genera `fuentes/modelado-v2/v2_render.py`. Arcilla gris en Workbench salvo donde se indica Cycles (≤ 32 muestras). Ninguna contiene el isotipo. Sin rótulos: el orden de las teselas es el de esta tabla. «R1» = la V2 de la ronda 1 (commit c6c0e75); «R2» = la de ahora.

| Lámina | Qué muestra |
|---|---|
| `01-giro-v1-v2.png` | Giro de 8 vistas cada 45° (0° = perfil con el pico a la derecha; 90° = de frente). Filas 1 y 2: V1. Filas 3 y 4: V2 |
| `02-frente-espalda.png` | V2. Arriba: frente y espalda a la altura de los ojos. Abajo: lo mismo desde 35° por encima |
| `03-union-ala-rasante-v1-r1-r2.png` | Cycles, laca gris, sol casi rasante. Columnas: V1, R1, R2. Arriba el hombro por fuera, abajo desde atrás |
| `04-cebra-espejo.png` | Cycles, espejo con entorno de franjas. Arriba: V1, R1 y R2 enteras. Abajo: el hombro de cerca, R1 a la izquierda y R2 a la derecha |
| `05-alambre.png` | Arriba: jaula de control (es el nivel lejano) y nivel móvil. Abajo: héroe, hombro y horquilla tentáculo–cola de cerca |
| `06-ventosas-de-cerca.png` | Cycles, luz rasante: las dos filas de ventosas hundidas, a dos distancias |
| `07-heroe-16x9.png`, `08-heroe-9x16.png` | Cycles, laca azul provisional sobre negro: el ave con su caja al ≈ 10 % del cuadro |
| `09-aleteo.png` | Pesos de prueba. Columnas: −70°, reposo, +35°, +70°. Arriba de frente, abajo tres cuartos |
| `10-flexion.png` | Pesos de prueba. Columnas: tentáculo enroscado (+40°, lado +20°), reposo, abierto (−40°, −20°), cuello (cuello 18° + cabeza 14°, giro 25°, tentáculo de lado 30°). Arriba perfil, abajo tres cuartos delantero |
| `11-uv.png` | Izquierda: atlas UV (azul cuerpo, verde ala izquierda, naranja ala derecha). Derecha: damero sobre el héroe |
| `12-muescas-v1-v2.png` | Cycles, luz rasante. Las muescas entre plumas del ala derecha: V1 a la izquierda, V2 a la derecha. Arriba la cara exterior; abajo el fondo de las muescas más cerca, con la luz desde atrás |

Salen respecto a la ronda 1: `03-union-ala-rasante-v1-v2.png` (la sustituye la 03 nueva) y `12-niveles.png` (el nivel lejano ya se ve en la 05; su sitio lo ocupa la 12 de muescas).

Lo que se ve (lectura propia):

- `03` y `04`: en R1 la raíz del ala es una zona áspera que rompe las franjas; en R2 el ala nace con un acuerdo liso y las franjas la cruzan. Queda un quiebro pequeño en la esquina delantera de la raíz, junto al cuello.
- `02`: de espaldas el lomo entre las alas queda algo cuadrado.
- `09`, primera columna: a −70° las alas se atraviesan entre sí. Está a propósito: es el límite que falla.
- `12`: en la V1 cada muesca acaba en un surco con un pliegue brillante; en la V2 acaba en una membrana lisa. La tesela inferior derecha queda oscura por la orientación del ala.
- `11`: el damero no tiene tamaño uniforme.

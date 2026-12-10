# ES-0031 · Relaciones: cómo se ve una relación

Exploración de laboratorio. Nada aquí es dirección artística definitiva. Lo que no sale de un JSON
de `medidas/` o `capturas/` es **juicio propio**, formado mirando las capturas fijas (no he visto
la escena en movimiento: ver «Límites»).

## Propuesta en una frase

Una relación no es una línea entre dos cosas: es **un haz de hebras que crece desde el colibrí
hasta un mundo y ordena el polvo que tiene cerca**. Nada viaja por el haz. Se lee como tejido o
corriente, no como cable.

## Qué es real y qué es artístico

Fuentes (solo lectura, otro repositorio): **V** = `docs/03_REFERENCE/verticales.md`,
**E** = `docs/comunicacion-entre-verticales/ESPEC_COMUNICACION.md` (inventario fechado 2026-10-30).

| Relación | ¿Consta? | Dónde |
|---|---|---|
| Gastro, Travel y Operis son verticales de la misma casa (producción, producción, prevalidación) | Sí | V L30, L34, L48 |
| Gastro y Travel usan la identidad común | Sí | E L87 |
| Gastro y Travel usan el servicio común de comunicaciones (y reciben sus avisos) | Sí | E L96, L98 |
| Gastro y Travel usan el servicio común de dominios | Sí | E L105–106 |
| El servicio de pagos reenvía cobros a Gastro y a Travel | Sí | E L117 |
| La consola de operaciones consulta a Gastro y a Travel | Sí | E L129 |
| Solo Gastro: calendario, domicilios y registro de personas | Sí | E L89, L108, L109–110 |
| **Gastro ↔ Travel, directa** | **No consta** | ninguna fila del inventario las une (E L84–135) |
| **Operis ↔ Gastro o Travel** | **No consta** | E L139: Operis no llama a otra vertical |
| Operis con la identidad común | Dudoso | E L139 dice que sí la llama; E L147 y L518, que tiene identidad propia |
| Un bus o canal por el que pase todo | No existe | E L70; cada aviso tiene un solo destinatario (E L277) |

**Regla de diseño resultante**

1. Un filamento une **el colibrí con un mundo**, nunca dos mundos entre sí. Lo único que afirma es
   «esto es de la misma casa». El módulo lo hace así por defecto (del punto 0 a cada uno de los demás).
2. **Nada recorre el filamento**: ni pulsos, ni puntos que viajan, ni flechas. Eso se lee como dato
   en tránsito y afirmaría una integración. Las partículas se posan junto a la hebra y se quedan.
3. El colibrí es la marca, no un servidor: no se rotula ni se dibuja como centro que reparte.
4. Gastro y Travel pueden tener haces de igual vigor (comparten servicios de verdad). El de Operis
   va más fino (`vigores: [1, 1, 0.6]`): solo consta que es de la casa y que está en prevalidación.
5. Si un texto acompaña al plano, habla de la casa común; no de «conectado» ni «sincronizado».

## Los cuatro estudios (abrir `index.html?estudio=…`)

| Estudio | Qué se ve | Hallazgo (juicio propio) |
|---|---|---|
| `filamentos` | Un haz entre dos anclajes: nace, se tensa y se retira con el progreso | Cinco hebras trenzadas con una principal más gruesa se leen orgánicas; una sola hebra es una línea. Nace con una yema (único lima) y engorda por detrás de la cabeza. Se retira adelgazando hebra a hebra: la primera en llegar es la última en irse. Del todo tenso parece diagrama: el módulo no pasa de 0,45 |
| `profundidad` | Tres haces idénticos a 8, 17 y 30 unidades | Con las tres pistas activas el haz lejano se lee lejano: más fino, más apagado y más azul oscuro; las partículas desenfocadas dan el primer término. No capturé cada pista por separado: `?niebla=0`, `?atenua=0` y `?apertura=0` las quitan para compararlas en vivo |
| `particulas` | Un haz y su medio; el progreso sube la atracción | Con 120 partículas el halo parece suciedad; con 300 ya se lee como polvo posado (`?n=120`, `?n=300`). Mínimo propuesto: unas 16 partículas ligadas por unidad de longitud del haz (300 × 0,45 ÷ 8,4) |
| `campo` | El mismo campo mece haces y orienta partículas; pasa un volumen y deja estela | Alargar la partícula en la dirección del campo hace visible la corriente sin añadir nada. La estela a fuerza normal casi no se nota en imagen fija; exagerada (`?fuerzaEstela=3`) dobla el haz cercano. El progreso calma: menos deriva, más tensión |
| `sintesis` | Colibrí (relleno), tres mundos, tres haces que nacen uno tras otro | Es la combinación que propongo. En vertical caben los tres mundos pero quedan pequeños: mejor un mundo por encuadre |

Capturas (`capturas/`, 12 PNG): `filamentos-escritorio-p030/p060/p090` (crece con yema, completo,
retirándose) · `profundidad-escritorio-p050` · `particulas-escritorio-p000/p100` (sin y con
atracción) · `campo-escritorio-p010/p090` (medio agitado, medio calmado) ·
`sintesis-escritorio-p035/p100` · `sintesis-vertical-movil-p100` · `bajo-reducido-movil-p100`
(nivel bajo, movimiento reducido).

## Módulo `relaciones.js`

`crearRelaciones({ THREE, puntos, calidad }) → { grupo, actualizar(t, progreso), liberar() }`.
Opcionales: `enlaces`, `vigores`, `semilla`, `movimientoReducido`, `particulas`, `colores`;
`actualizar` acepta un tercer argumento `{ crecimientos, retiros, ave }`; además `ajustar()` e `info()`.

- **Dos llamadas de dibujo** en total: una malla con todas las hebras y una nube de puntos.
- Sin estela (sin pasar `ave`), no hay estado que integrar: la imagen es función de (semilla, t,
  progreso) y el scroll hacia atrás devuelve la misma imagen. Con estela sí hay estado: guarda
  muestras anteriores de la posición del ave, así que la imagen depende también de la trayectoria
  y de las actualizaciones previas. No se comprobó por hash en ninguno de los dos casos.
- Campo ABC (tres senos, sin divergencia) compartido por hebras y partículas.
- **Movimiento reducido**: instante congelado, deriva 0, sin estela, partículas redondas. El
  progreso sigue revelando.
- Sin `Math.random()`: generador con semilla y tres flujos separados (curvas, hebras, partículas).

| Nivel | Hebras × segmentos | Partículas | Estela | Desenfoque | Partícula alargada |
|---|---|---|---|---|---|
| alto | 5 × 64 | 1400 | 4 muestras | sí | sí |
| medio | 3 × 40 | 700 | 2 muestras | sí | sí |
| bajo | 2 × 24 | 280 | no | no | no |

## Coste

Triángulos, puntos y llamadas son exactos (de `window.__medidas`, en `medidas/gpu-*-capturas.json`).
«Solo relaciones» es el módulo; «cuadro» incluye los volúmenes de relleno de la página.

| Estudio · nivel | Solo relaciones: triángulos / puntos / llamadas | Cuadro: triángulos / llamadas |
|---|---|---|
| filamentos · alto | 640 / 0 / 1 | 3072 / 3 |
| profundidad · alto | 1920 / 1400 / 2 | 9216 / 8 |
| partículas · alto | 640 / 1400 / 2 | 3072 / 4 |
| campo · alto | 1920 / 1400 / 2 | 8000 / 7 |
| síntesis · alto | 1920 / 1400 / 2 | 6784 / 6 |
| síntesis · medio | 720 / 700 / 2 | 5584 / 6 |
| síntesis · bajo | 288 / 280 / 2 | 1440 / 6 |

**Tiempo de cuadro: no concluyente.** Se midió sin pantalla con la GPU física del equipo (ni equipo
real ni móvil real) mientras la carga del sistema era de 37 sobre 16 núcleos. La escena más simple
(filamentos, 3 llamadas) dio 24 c/s y la síntesis dio 47 (alto), 59 (medio) y 45 (bajo) en
escritorio: el orden no sigue al coste. La saturación del equipo es la explicación más probable (hipótesis, no demostrada). Las
cifras quedan en los JSON; hay que repetirlas con el equipo libre y en un navegador con pantalla.
Lo que sí se puede decir: el módulo son 2 llamadas y menos de 2000 triángulos; dónde está su coste
(se sospecha del relleno de píxeles por la mezcla aditiva y las partículas desenfocadas) queda sin medir.

## Límites

- Solo he visto imágenes fijas. Ritmo del vaivén, estela y crecimiento están sin juzgar en movimiento.
- El colibrí y los mundos son volúmenes de relleno. El haz llega a la cara visible del mundo y,
  sobre una esfera lisa, parece clavarse; con mundos reales habrá que decidir dónde toca.
- El lima (`#c6f24e`) y los azules son provisionales: no leí los tokens de marca en este encargo.
- Nivel bajo en móvil emulado se ve dentado (relación de píxeles 1, sin suavizado): es decisión de
  la página, no del módulo.
- Igualdad por semilla sin prueba por hash: solo consta que dos tandas de la misma captura
  (síntesis, p 0,35, tiempo congelado) dieron el mismo tamaño en bytes.
- `--movimiento-reducido`, `--gpu` y `window.__irA` de `capturar.mjs` funcionaron.

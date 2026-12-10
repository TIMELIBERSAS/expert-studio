# ES-0032 · Colibrí natural — hoja de personaje, anatomía y materiales (diseñador «a»)

Manda el objetivo artístico del fundador (2026-12-10). Entregables 1, 2 y 4. Las imágenes mandan;
esto es solo su pie. Sin tentáculo ni apéndices, independiente del isotipo, sin emisión en el ave.

| Entregable | Imagen | Qué enseña |
|---|---|---|
| 1 · Hoja de personaje | `personaje-640.png` | Un mismo modelo: frontal y dorsal con alas extendidas, tres cuartos, perfil, primer plano de cabeza. Fondo azul noche, contraluz rosado. |
| 1 · Teselas (solo en la jaula, no versionadas) | `n-trescuartos.png`, `n-cabeza.png`, `n-dorsal.png` | Las tres vistas que mejor se sostienen solas, a 640×480. Están dentro de la hoja de personaje. |
| 2 · Estudio anatómico | `anatomia-640.png` | Esqueleto simplificado del ala sobre la silueta dorsal (húmero 5 %, radio-cúbito 6 %, mano 27 %, primarias más allá del hueso 62 % de la envergadura de un ala), reparto del largo (cola 31 %, tronco 27 %, cabeza y cuello 19 %, pico 23 %) y tractos por color. |
| 4 · Materiales | `materiales-640.png` | Laca azul tinta, cristal contenido, plumaje óptico de iridiscencia tenue y satinado técnico, mismo modelo, misma luz y misma paleta. |

Versionadas en esta carpeta: `personaje-640.png`, `anatomia-640.png` y `materiales-640.png` (las copia
el orquestador desde la jaula). Las teselas sueltas se quedan en la jaula por el tope de peso.

Las proporciones son las del modelo (`anatomia.json`, escrito por el script): decisiones de diseño
orientadas por la investigación, no medidas de un espécimen.

## Cómo está hecho
- Nada modelado a mano: cada pluma es una lámina instanciada por script (1 554 de contorno y 455 de
  garganta, cifras impresas por la ejecución; 10 primarias, 6 secundarias, 10 rectrices por diseño).
- El detalle de pluma es sombreado, no geometría: barbas en espiga por relieve, raquis, borde
  deshilachado por transparencia, color según el ángulo de visión roto pluma a pluma, puntas que viran
  a violeta a lo largo de la pluma.
- Paleta: cobalto y ultramar en el cuerpo, cian solo en garganta y mejilla, violeta en puntas de ala y
  cola, sombras azul casi negro. Sin verde.

## Distancia a la vara de acabado (franca)
Lejos todavía. La silueta, la paleta y la lectura de alas y cola ya son las del objetivo; el acabado no.
- El plumaje del cuerpo se lee como escamas rígidas, casi piña: son láminas con canto duro. Falta
  blandura (plumón, bordes que se funden, capas que se pierden unas en otras).
- La cabeza es lo más flojo: coronilla quemada por la luz, ojo como bola con poco brillo vivo, pico como
  varilla encajada, sin comisura ni narina.
- La garganta cian es una banda estrecha, no un destello que recorre garganta y mejilla.
- El ala conserva un canto oscuro en el borde de ataque y las primarias son demasiado limpias y planas.
- En la vista frontal las alas quedan casi de canto y enseñan poco.
- El violeta de las puntas domina más de lo que pide la lámina; el contraluz rosado apenas se nota.
- Los cuatro materiales se distinguen poco entre sí a este tamaño: laca y cristal casi iguales.
- El esqueleto del ala es tan corto que en el estudio apenas se ve: es fiel, pero pide un detalle ampliado.

Por qué: es una escultura de concepto hecha solo con script, sin esculpido, sin pelo/plumón por curvas y
con 600 s por ejecución en CPU. Para cerrar la distancia hace falta plumón por sistema de curvas o
tarjetas con alfa, cabeza esculpida aparte y texturas de pluma pintadas.

## Riesgos para web
Unas 2 000 plumas con alfa son caras de ordenar en tiempo real; la iridiscencia por ángulo y el
deshilachado son de Cycles. El «satinado técnico» es el único de los cuatro que un material físico de
navegador da tal cual.

## Lo anterior (se conserva como aprendizaje)
Conceptos 1 «Naturalista escultórico» (primera pasada laca y vidrio) y 2 «Joya nocturna» (sílfide negra
de cola larga, cerrado al cambio de dirección): `a1`–`a4` los regeneran. El concepto 1 ya no sale igual
porque sus parámetros evolucionaron al colibrí natural; su material viejo queda en `mats_final(11)`.
Aprendizajes: el ala plegada debe nacer fuera del manto; las marginales de base ancha solo sirven con el
ala abierta; la luz principal baja y lateral enciende la garganta; un ala azul uniforme se lee como papel.

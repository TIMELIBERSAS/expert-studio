# Guion — prototipo cinematográfico integrado (ES-0035, sobre ES-0027)

Una sola toma. El scroll nativo es el avance `p` (0 → 1), suavizado y reversible; el colibrí, los
mundos y los filamentos se animan por tiempo. Los mundos y las relaciones ya son los módulos reales
(`lab/l2-mundos/*`, `lab/l2-relaciones/`), enchufados por `escena.json`. La composición vive en
`camino.js`, por formato (`escritorio`, `movil`). Los textos siguen siendo **provisionales**.

## Gramática: lejano → medio → dentro

Cada mundo tiene tres momentos atados a su tramo de scroll, y recibe un `progreso` acorde:

- **Lejano** (aproximación, progreso 0 → ~0,4): el mundo asoma pequeño, con su silueta entera.
- **Medio** (la parada, con el texto; progreso 0,5–0,6): el colibrí llega, se vuelve unos 60° y
  queda **de perfil** en primer término a la izquierda; el mundo al centro; el texto a la derecha
  (abajo en móvil). Al llegar **crece el filamento** colibrí → anclaje del mundo.
- **Dentro** (progreso 1): el filamento se retira y el colibrí atraviesa el mundo sin frenar,
  camino del siguiente. Al salir, ese mundo deja de dibujarse.

| Tramo (p) | Qué se ve | Cámara | Colibrí y relaciones |
|---|---|---|---|
| 0 · Apertura | Oscuridad con polvo. El colibrí suspendido. «El valor está en las relaciones.» | Tres cuartos frontal, lente larga, quieta | Clip `reposo` |
| 0 → 0,14 | El colibrí de frente y luego de perfil | Gira a frontal y a lateral | Despega en p 0,13 (1,5 s por tiempo) |
| 0,2 · Partida | El colibrí se aleja; Gastro asoma lejos, arriba a la izquierda. «Tres mundos, uno a uno.» | Pasa a su espalda y se abre | Clip `avance` + aleteo |
| 0,4 · Gastro | «La celda de servicio» al centro, con su núcleo cobre | A la espalda de la línea colibrí → mundo | De perfil; filamento hasta el anclaje `fuego` |
| 0,5 | Dentro de Gastro: las trazas pasan alrededor | Lente más abierta, pegada al colibrí | Filamento retirado |
| 0,6 · Travel | «Telar de noches»: la retícula y su franja ámbar | Igual que en Gastro | Filamento hasta `esta-noche` |
| 0,7 | Dentro de Travel | — | — |
| 0,8 · Operis | «El devanado»: el haz que baja y se anuda | Igual | Filamento hasta `origen`, más fino (vigor 0,6) |
| 0,87 | Dentro de Operis | — | — |
| 0,88 → 1 | Vuelven los tres mundos, lejos | Sigue a la espalda; se abre y sube el encuadre | El colibrí se aparta, se posa (p 0,965) y **se vuelve hacia el visitante** |
| 1 · Relaciones | Los tres mundos repartidos y tres filamentos que nacen uno tras otro del colibrí. Repite el mensaje | Tres cuartos frontal del colibrí, mundos detrás | Clip `reposo`; un haz de tres filamentos |

Regla de las relaciones (ES-0031), respetada: siempre colibrí → mundo, nunca mundo ↔ mundo, y nada
viaja por el filamento. Es una conexión **artística**, no un flujo de datos entre productos.

## Escritorio y vertical no son el mismo plano

- **Escritorio**: los mundos forman una «V» (Gastro y Operis cerca y a los lados, Travel al fondo).
  El cierre los reparte en horizontal sobre el colibrí; el texto, abajo a la izquierda.
- **Móvil vertical**: el viaje desciende y los mundos quedan en columna (Gastro lejos y arriba,
  Travel en medio, Operis cerca); en las paradas, mundo arriba, colibrí debajo, texto al pie. En el
  cierre el colibrí queda abajo y los filamentos suben hacia los tres.

## Coste: qué está montado y qué se dibuja

Cada mundo se monta (módulo, geometría y sombreadores compilados) cuando el avance llega a 0,12 de
su primera aparición: Gastro en p 0,04, Travel en 0,34, Operis en 0,54. Fuera de su tramo queda
**congelado**: invisible, sin actualizar, cero llamadas. No se libera en marcha, porque el cierre
los necesita a los tres; solo al cambiar de calidad, de formato o de preferencia de movimiento.
Cifras por tramo y nivel en TRASPASO.md.

## Sin movimiento

Con «reducir movimiento» (o `?reducido=1`): seis estados fijos, uno por ancla, con corte seco; los
mundos y los filamentos reciben `movimientoReducido` y quedan quietos. El botón «Detener
animaciones» congela el tiempo sin quitar la navegación. Sin WebGL (o `?estatico=1`) queda el
documento legible con los seis fotogramas.

## Los tres acentos cálidos, juntos (juicio propio, no medido)

Mirados en `capturas/escritorio-p100.png` (los tres a la vez) y en las paradas p040, p060 y p080:

- **Cobre (Gastro) y ámbar (Travel) se distinguen en la parada**: el cobre es un núcleo grande,
  rosado-anaranjado y saturado; el ámbar, una franja fina, dorada y pálida.
- **De lejos (cierre) se acercan**: los dos quedan como un destello cálido claro, casi blanco en el
  centro. Lo que los separa ahí es la forma del mundo, no el tono.
- **La arena (Operis) casi no se ve**: unos pocos puntos tostados dentro del haz azul; en el cierre
  no se percibe. No se confunde con los otros porque apenas está: Operis se lee como el mundo
  «sin acento», no como el tercero de tres.

## Juicio propio (no medido)

- Lo más logrado: las tres paradas de escritorio (colibrí de perfil, mundo, filamento, texto) y el
  cierre de escritorio.
- Lo más flojo: el cierre en móvil (Operis queda débil y detrás de los filamentos); p 0,86–0,90,
  donde durante un instante solo hay colibrí y polvo; el filamento de Travel, corto, porque el
  anclaje `esta-noche` queda en la cara cercana; y el colibrí, que visto por detrás (p 0,2) se
  lava en blanco con la luz provisional.
- El recorrido se ha visto en fotogramas sueltos, no en movimiento.

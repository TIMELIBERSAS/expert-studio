# Guion — prototipo cinematográfico del sitio (ES-0027, L2)

Una sola toma. El scroll nativo es el avance `p` (0 → 1), suavizado y reversible; el colibrí se
anima por tiempo. La cámara no corta nunca: gira alrededor del colibrí siempre en el mismo sentido
(58° → −320°, una vuelta completa) mientras él recorre el camino. Todos los valores están en
`camino.js`, por formato (`escritorio`, `movil`).

Todo el texto y los tres mundos son **provisionales**; la página lo dice arriba a la izquierda.

| Tramo (p) | Qué se ve | Cámara | Colibrí | Provisional |
|---|---|---|---|---|
| 0 · Apertura | Oscuridad con polvo en profundidad. El colibrí suspendido, sin base. «El valor está en las relaciones.» | Tres cuartos frontal (58°), lente larga (27°; 40° en móvil), quieta | Clip `reposo`, sin aleteo | Mensaje; «TimeLiber» en texto, sin logotipo ni isotipo |
| 0 → 0,14 | El mismo colibrí, de frente y luego de perfil | Gira a frontal (p 0,08) y a lateral (p 0,14) acercándose | En p 0,13 despega: 1,5 s por tiempo, aleteo que arranca lento | — |
| 0,2 · Partida | El colibrí se aleja; el primer mundo asoma lejos y apagado. «Tres mundos, uno a uno.» | Pasa a posterior (−160°), se abre | Clip `avance` + aleteo; inclina en los giros | Frase |
| 0,4 · Gastro | Primer mundo delante, el colibrí abajo a la izquierda mirándolo. «POS y carta digital para restaurantes.» | Seguimiento por detrás, alineada con la línea colibrí → mundo | Frena y queda suspendido ante el mundo | Marcador (anillos) y texto |
| 0,6 · Travel | Segundo mundo; nace el primer filamento hacia Gastro. «PMS hotelero.» | Seguimiento; entre mundos se cierra sobre el colibrí | Vuela, frena | Marcador (retícula de cubos) y texto |
| 0,8 · Operis | Tercer mundo; segundo filamento. «Formación en pensamiento por procesos con IA. En prevalidación.» | Seguimiento | Vuela, frena | Marcador (malla de alambre) y texto |
| 0,8 → 1 | La cámara termina la vuelta y se abre | De posterior a frontal por el otro lado (−192° → −320°), lente más abierta, menos niebla | Se aparta de los mundos y se posa en el aire (p 0,965) | — |
| 1 · Relaciones | Los tres mundos unidos por filamentos; el colibrí en primer término. Repite «El valor está en las relaciones.» | Tres cuartos frontal otra vez: la toma se cierra como empezó | Clip `reposo` | Filamentos: conexión **artística**, no un flujo de datos entre productos |

## Escritorio y vertical no son el mismo plano

- **Escritorio**: los mundos se reparten a los lados del camino; el colibrí a la izquierda y el
  texto a la derecha. Cierre visto de costado: los tres mundos en fila horizontal.
- **Móvil vertical**: los mundos van casi en línea y descendiendo; colibrí centrado, mundo encima,
  texto abajo. Lente más abierta. Cierre en picado: los mundos apilados en vertical bajo el colibrí.

## Luz y espacio

Un solo protagonista por encuadre: fuera de las paradas la niebla apaga los mundos que no tocan.
La luz es un entorno de paneles que acompaña a la cámara (truco declarado en TRASPASO.md), para
que la laca tenga reflejo en toda la vuelta. Lima solo en el núcleo de cada marcador.

## Sin movimiento

Con «reducir movimiento» (o `?reducido=1`) no hay cámara animada ni aleteo: seis estados fijos, uno
por ancla, que se cambian con el scroll, el teclado o los seis puntos de navegación. El botón
«Detener animaciones» congela el aleteo y el polvo sin quitar la navegación. Sin WebGL (o
`?estatico=1`) queda un documento legible con los seis fotogramas.

## Juicio propio (no medido)

- Lo más logrado: la apertura y el cierre de escritorio, y que la vuelta completa se lee como una
  sola toma.
- Lo más flojo: en las paradas el colibrí se ve de espaldas y pequeño, y su silueta dorsal dice
  poco; en móvil la retícula de Travel pierde forma vista casi de frente; el filamento a medio
  trazar en p 0,6 parece un corte, no un gesto.
- Los marcadores están hechos para sustituirse, no para gustar.

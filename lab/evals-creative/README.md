# Evaluaciones comparativas de skills creativas (diseño)

Estado: **protocolos pendientes, sin ejecutar** (ES-0010, 2026-12-09). Aún no hay carpetas de partida, scripts de medición ni resultados: ninguna skill cumple todavía el requisito 7 de [`docs/ESTANDAR-DE-SKILLS-CREATIVAS.md`](../../docs/ESTANDAR-DE-SKILLS-CREATIVAS.md). Ningún número de estos archivos es una medición: los umbrales marcados «provisional» se calibran en la primera ejecución.

| Archivo | Skills | Tipo |
|---|---|---|
| [escena-3d.md](escena-3d.md) | `threejs-scene` | Técnica |
| [shaders.md](shaders.md) | `threejs-shaders` | Técnica y artística |
| [interaccion.md](interaccion.md) | `threejs-interaction` | Técnica |
| [rendimiento.md](rendimiento.md) | `threejs-performance`, `gsap-performance` | Técnica |
| [accesibilidad-3d.md](accesibilidad-3d.md) | `threejs-accessibility` | Técnica |
| [movimiento.md](movimiento.md) | `gsap-core`, `gsap-timeline`, `gsap-scrolltrigger` | Técnica y artística |
| [arte-generativo.md](arte-generativo.md) | `algorithmic-art` | Técnica y artística |

## Protocolo común

1. **Dos brazos, mismo encargo.** Brazo A sin la skill, brazo B con la skill cargada. Mismo proveedor, modelo, perfil de especialista, texto del encargo, archivos de partida y presupuesto (vueltas, minutos, tokens). Cada brazo en un worktree limpio distinto; ninguno ve el resultado del otro.
2. **Tres repeticiones por brazo** como mínimo exploratorio. Tres no bastan para separar una diferencia del azar del modelo: sirven para ver si hay señal. Se informa cada repetición, no solo el promedio, y no se concluye «la skill mejora» sin más repeticiones y una regla de decisión escrita antes de correr.
3. **Partida fija.** Cada caso indica su carpeta de partida (`partida/`) con los recursos ya dentro. Sin red durante la ejecución; bibliotecas en versión fijada y servidas localmente.
4. **Medición por otro agente.** Quien mide no es quien produjo. Las pruebas técnicas las corre un script contra la página entregada; las artísticas las puntúa un revisor de **otro proveedor**, a ciegas (las entregas se rotulan X e Y al azar).
5. **Registro por repetición:** resultado de cada prueba, vueltas usadas, minutos, tokens y costo, versión de cada herramienta y semilla si la hay. Formato: una fila por repetición en `resultados.tsv` dentro de la carpeta de la ejecución.
6. **Veredicto de la skill, en dos fases.**
   - *Exploración (3 repeticiones por brazo):* solo produce «hay señal» o «no hay señal». **Nunca aprueba.** Sin señal, la skill queda `reforzar` o `retired`.
   - *Confirmación (8 repeticiones nuevas por brazo, solo si hubo señal):* la regla se escribe antes de correr y es esta: prueba exacta de Fisher a una cola sobre «supera el umbral / no lo supera», con p < 0,05. Con 8 por brazo eso equivale, por ejemplo, a B 7 de 8 frente a A 2 de 8 (p = 0,020); B 7 frente a A 3 no alcanza (p = 0,059). Además B no puede costar más del 25 % adicional (provisional). Solo entonces `approved`.
   - *Resultado binario de una repetición:* «supera» solo si pasa **todas** las pruebas numeradas de la tabla de ese caso, con los umbrales congelados por escrito antes de la confirmación (los «provisional» se fijan con lo visto en la exploración y ya no se mueven). Si un archivo tiene dos casos, cada caso es una evaluación aparte, con su propia tabla de contingencia. Una prueba que no se pudo medir cuenta como no superada. Las comprobaciones manuales y la comparativa artística no entran en este cómputo: se informan aparte y solo pueden vetar una aprobación, nunca concederla.
   - *Qué puede aprobar cada caso:* lo que su archivo declare como contenido del brazo B, y nada más. Si B carga una sola skill, el resultado es de esa skill. Si B carga varias juntas (`movimiento.md`, caso 1: las tres de GSAP), el resultado es del **conjunto**: se aprueban o no las tres a la vez y así se anota; separar el aporte de una exige una evaluación propia con solo esa skill en B. Un caso marcado como **línea de base** (`movimiento.md`, caso 2: ninguna skill instalada lo cubre) no aprueba ni retira nada: solo deja la referencia para comparar una skill futura.
   - Sin diferencia que pase esa regla, la skill no se aprueba aunque «parezca útil». El cambio de `eval_status` en `registry/skills.tsv` lo hace quien administra el registro, con `resultados.tsv` como evidencia.

## Lo que falta para poder ejecutarlas

- **Navegador automatizado** para las pruebas técnicas (Playwright o Chrome sin interfaz): no instalado ni autorizado; requiere la auditoría de `AGENTS.md`.
- **Recursos de partida:** un GLB con cámara y clip horneados (sale del Laboratorio 2) y Three.js en versión fijada y local. Hasta entonces los casos que los usan no pueden correr.
- **Receta de aislamiento** pendiente en `docs/CREATIVE-ENGINEERING.md` §6.
- Las pruebas se describen como especificación (entradas, pasos, aserción). Escribir el script es el primer paso de quien ejecute, y se guarda junto al resultado.

## Rúbrica artística común (0–4)

La de `docs/CREATIVE-ENGINEERING.md` §8, limitada a las dimensiones que cada archivo indique. 0 ausente · 1 fallido · 2 aceptable · 3 bueno · 4 excelente. El revisor justifica cada nota en una frase y señala en qué fotograma lo ve. La dirección la aprueba el fundador; el revisor no.

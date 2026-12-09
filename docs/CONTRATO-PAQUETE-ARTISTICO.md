# Contrato del paquete de producción artística

El traspaso entre arte y desarrollo no es un GLB suelto: es un paquete versionado y regenerable. Lo cierra `technical-artist`. Se construye por etapas en secuencia, con **un solo responsable de escritura por tarea**.

```
<recurso>-v<MAYOR.MENOR>/
  manifiesto.json      identidad, versión, autores (modelo y proveedor), presupuesto y resultado, hashes
  LICENCIAS.md         procedencia y licencia de cada recurso externo; «propio» si se generó aquí
  conceptos/           siluetas, valores, color, hoja de modelo y su fuente reproducible
  previs/              storyboard, tabla de planos, blockout, animáticas horizontal y vertical
  fuentes/             .blend editable y los scripts que lo regeneran
  renders/             malla/ (juego fijo de vistas), referencia/ (lookdev), registro de vueltas
  animaciones/         clips horneados y marcadores de eventos, con su tabla de nombres
  exportaciones/       GLB optimizado y texturas
  respaldo/            imagen o secuencia estática para cuando no hay WebGL o se pide menos movimiento
  validacion/          informe del validador, antes/después de optimizar, medición en navegador
```

## Propiedad y traspaso

Las etapas son tareas distintas y consecutivas, cada una en su worktree y con un único escritor. Nadie escribe en la carpeta de otro.

| Etapa | Único escritor | Escribe | Recibe como solo lectura |
|---|---|---|---|
| Concepto | `concept-artist` | `conceptos/` (con su `TRASPASO.md`) | dirección artística |
| Previs | `cinematic-designer` | `previs/` (con su `TRASPASO.md`) | `conceptos/` |
| Modelado | `modeling-artist` | `fuentes/modelado/` (script y `.blend`), `renders/malla/` | `conceptos/`, `previs/` |
| Apariencia | `lookdev-artist` | `fuentes/lookdev/` (su script y un `.blend` derivado que enlaza la geometría), texturas, `renders/referencia/` | `fuentes/modelado/` |
| Arte técnico | `technical-artist` | `animaciones/`, `exportaciones/`, `respaldo/`, `validacion/`, `manifiesto.json`, `LICENCIAS.md` | todo lo anterior |

- **Traspaso:** cada escritor cierra su etapa dejando `TRASPASO.md` dentro de su propia carpeta (por ejemplo `previs/TRASPASO.md`), en el mismo commit que su entrega: qué entrega, cómo regenerarlo, límites conocidos y procedencia de lo añadido. Nadie más escribe ese archivo.
- **Aprobación:** el veredicto del revisor independiente queda en el PR de esa etapa (`veredicto: aprobado · <modelo> · <ronda>`); no se escribe en el paquete. La etapa está aprobada cuando ese PR se fusiona.
- **Cómo llega a la siguiente tarea:** el contrato de la tarea siguiente cita el commit fusionado y el PR de la etapa anterior. Sin esa cita no se lanza.
- **Consolidación:** al final, `technical-artist` (único escritor de `manifiesto.json`) copia a `traspasos[]` lo que ya consta en cada `TRASPASO.md` y en los PR: etapa, escritor, commit, PR y fecha. El manifiesto resume; no es el registro en vivo.
- **Sin edición cruzada:** `lookdev-artist` no modifica el `.blend` de modelado; trabaja sobre un archivo derivado. Si necesita un cambio de geometría, lo pide como una tarea nueva de modelado, que sube la versión.
- **Procedencia por carpeta:** va en el `TRASPASO.md` de cada etapa; `technical-artist` la consolida en `LICENCIAS.md`.

## Reglas

1. **Regenerable.** Un comando documentado en el manifiesto reconstruye `exportaciones/` desde `fuentes/`. Lo que no se puede regenerar no se acepta.
2. **Nombres como interfaz.** Nodos, clips, cámaras y marcadores siguen la tabla del manifiesto. Renombrar es un cambio mayor de versión.
3. **Versión semántica.** Mayor: cambia la interfaz (nombres, cámaras, duración). Menor: cambia el aspecto sin romper la integración.
4. **Presupuesto dentro del manifiesto.** Triángulos, llamadas de dibujo, peso y memoria de texturas: objetivo y resultado medido.
5. **Sin licencia registrada no entra.** Solo recursos propios o con licencia compatible anotada.
6. **Binarios.** Las fuentes y scripts se versionan en git; los binarios pesados siguen la política del repositorio consumidor (pendiente de decisión para Expert Studio: hoy solo caben en `lab/` binarios pequeños).
7. **Sin secretos ni rutas personales** en scripts o manifiesto.

## Campos mínimos de `manifiesto.json`

`id`, `version`, `fecha`, `direccion_artistica` (ruta), `autores[]` (`rol`, `proveedor`, `modelo`), `regenerar` (comando), `herramientas[]` (`nombre`, `version`), `interfaz` (`nodos[]`, `clips[]`, `camaras[]`, `marcadores[]`), `presupuesto` y `medido` (`triangulos`, `draw_calls`, `bytes_glb`, `bytes_texturas`), `validacion` (`errores`, `advertencias`, `informe`), `respaldo` (ruta), `archivos[]` (`ruta`, `sha256`), `traspasos[]` (`etapa`, `escritor`, `commit`, `pr`, `fecha`), `revision` (`proveedor`, `veredicto`, `ronda`).

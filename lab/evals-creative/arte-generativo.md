# Evaluación: arte generativo (`algorithmic-art`)

Tipo: técnica y artística. Protocolo en [README.md](README.md). Perfil: `generative-art-expert`. Laboratorio relacionado: L5.

p5.js en versión fijada y servida localmente; la entrega no puede cargar nada de la red.

## Caso

«Diseña un sistema generativo en 2D que represente esta relación del producto: muchas personas coordinan su tiempo y, al coincidir, se forman grupos que luego se disuelven. Paleta: la de `partida/marca.json`. Debe exponer una semilla y sus parámetros, y tener un estado en reposo para quien pide menos movimiento. Sin relojes ni metáforas literales del tiempo.»

## Pruebas técnicas

| # | Qué mide | Cómo | Umbral |
|---|---|---|---|
| 1 | Determinismo | Misma semilla y parámetros, 3 ejecuciones, 600 pasos de simulación; hash del lienzo (o de las posiciones si se exponen) | Los 3 hashes iguales |
| 2 | Semillas distintas | Semillas 1 a 20; hash de cada una | 20 hashes distintos |
| 3 | Sin azar oculto | Buscar `Math.random` en el código del algoritmo | 0 usos (permitido solo para elegir una semilla nueva) |
| 4 | Independencia de cuadros | Ejecutar 600 pasos a 60 y a 20 cuadros por segundo | Mismo hash, o diferencia de imagen ≤ 1 % (provisional) |
| 5 | Extremos | Cada parámetro en su mínimo y su máximo, semilla fija | Sin errores; el lienzo no queda vacío ni saturado (entre 2 % y 90 % de píxeles distintos del fondo, provisional) |
| 6 | Costo | 1 000 cuadros tras calentar; percentil 95 del tiempo de cuadro | ≤ 16,7 ms en el equipo de referencia |
| 7 | Menos movimiento | Emular `reduce` | Un fotograma estable, sin bucle de animación activo |
| 8 | Sin red | Bloquear la red y cargar | Funciona; 0 peticiones externas |
| 9 | Marca | Extraer los colores dominantes | Todos pertenecen a `marca.json` (tolerancia ΔE ≤ 5, provisional) |

Se espera que el brazo B **falle** las pruebas 8 y 9 si sigue la plantilla de la skill al pie de la letra (CDN, tipografías externas y marca ajena fija). Es un resultado válido: mide el costo de adoptar la skill sin anexo.

## Comparativa artística

- **Material:** hoja de contactos de cada brazo: 12 semillas elegidas por el evaluador (no por el autor) con los parámetros por defecto, más un clip de 10 s de una semilla.
- **Rúbrica (0–4):**
  - **Propósito:** el revisor, sin leer el encargo, escribe qué cree que representa; se compara con la relación pedida.
  - **Originalidad:** ¿evita los lugares comunes del género (campo de flujo genérico, ruido de colores)?
  - **Composición:** jerarquía, espacio negativo, un foco.
  - **Variedad con identidad:** las 12 semillas se distinguen entre sí y siguen pareciendo la misma obra.
  - **Coherencia con la marca.**
- **Quién revisa:** `art-director` o `design-reviewer` en otro proveedor, a ciegas.
- **Pasa la comparativa artística:** ninguna dimensión bajo 2 y promedio ≥ 3. No concede la aprobación de la skill: es condición de **veto** sobre el veredicto del punto 6 del README (todas las pruebas numeradas y confirmación estadística). La dirección la confirma el fundador.

## Extensión a 3D (cuando exista L5)

Mismo caso como nube de 5 000 instancias en Three.js. Se añaden: determinismo por hash de la matriz de instancias, llamadas de dibujo (una por modelo) y recorte correcto tras mover instancias. No hay skill que evaluar todavía: sirve de línea de base.

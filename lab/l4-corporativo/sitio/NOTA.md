# Recorrido completo (ES-0044) — borrador, no publicado

Una sola cámara que avanza con el scroll por apertura, universo, Gastro, Travel, Operis y ecosistema, con los hilos en vivo. Ver: servir `lab/` y abrir `l3-direccion/recorrido/`. `?medir=1` muestra los cuadros por segundo reales del aparato; `?s=3` abre en un momento concreto.

## Qué usa hoy cada momento (`momentos.json`)

| Momento | Imagen provisional | Se queda corta en |
|---|---|---|
| Apertura | Ave articulada del híbrido, de tu referencia | No es 4K: la referencia mide 1672 px |
| Universo | Ninguna: aire calculado e hilos en vivo | Más sencillo que tu fotograma 02 |
| Gastro, Travel, Operis | Recortes de la lámina del ecosistema, ampliados | Blandos (Travel y Operis casi 3×); traen hilos pintados |
| Ecosistema | La lámina completa, sin su texto ni su logotipo | 1672 px; el ave no se mueve |

Mientras un momento sea provisional, la página lo rotula.

## Cuando llegue una entrega en 4K

    cp -r <jaula>/entrega/capas/<momento> <mi jaula>/entrega/
    python3 herramientas/importar.py <mi jaula>/entrega <carpeta de la página>

Genera 1280/1920/2560/3840 px (vertical: 720/1080/1440/2160) y reescribe ese momento en `momentos.json`. La página elige: probado con una entrega simulada, un móvil pidió 1080, un portátil 1280 y solo la pantalla 4K pidió 3840 (el fondo, desenfocado, se quedó en 1920). En móviles el tope es 2560.

## Textos

Propuesta, para que los cambies en `index.html`. Salen de tu hoja de fotogramas, sin «perfecta» en Gastro; de cada producto solo se dice qué es, y Operis va marcado «en prevalidación». No hay enlaces ni contacto: falta decidir a dónde llevan.

## Comprobado y no comprobado

Chromium 156 sin pantalla, WebGL por software, tamaños **emulados** (1280×800, 800×1280, 390×844, 1920×1080 a doble densidad): los seis momentos, las transiciones, clic en la navegación y scroll hasta el final y de vuelta; sin errores de consola ni peticiones externas. Primera carga 2,4 MB sin comprimir (casi todo Three.js; el servidor debe comprimir). **No** probado en tableta ni móvil físicos: no hay cifra de fluidez ni prueba de toque real.

## Antes de publicar

1. Que lo veas y digas que sí.
2. Capas finales de los seis momentos.
3. Confirmar textos y destino del contacto.
4. Quitar `noindex` de `index.html`.
5. Subir también `local/` (Three.js r187, MIT, e imágenes): no está en git.

Los provisionales se regeneran con `herramientas/provisionales.py` y las capturas con `herramientas/foto.py`, ambos en la jaula.

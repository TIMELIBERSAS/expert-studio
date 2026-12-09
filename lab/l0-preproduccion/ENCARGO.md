# Laboratorio 0 — Preproducción cinematográfica (encargo)

Estado: encargo aprobado por el fundador el 2026-12-09; **sin ejecutar**. Responsable de escritura: `cinematic-designer`. Dirige: `art-director`. Revisa: otro proveedor.

## Objetivo

Demostrar que Expert Studio puede diseñar una película tridimensional explorable antes de producir un solo recurso definitivo.

## Alcance

Geometría provisional (cajas grises) y recursos sintéticos. Tres a cinco planos, no la experiencia completa. Nada de esto decide la web corporativa: la maqueta maestra la valida el fundador.

## Entregables (carpeta `previs/` del paquete artístico)

1. Guion de intención por tramo.
2. Storyboard en fotogramas.
3. Tabla de planos: id, propósito, protagonista, lente, movimiento, duración, ancla de scroll, transición.
4. Blockout espacial: `.blend` y el script que lo genera.
5. Trayectorias de cámara exportables.
6. Animática horizontal y vertical (adaptación móvil).
7. Nota de ritmo y continuidad, y lista de recursos que la película exigiría.

## Criterios de aceptación

- Cumple `docs/DIRECCION-ARTISTICA-CINEMATOGRAFICA.md`: un protagonista por plano, espacio negativo, continuidad espacial.
- Un revisor de otro proveedor describe la animática sin leer el guion y coincide con la intención.
- El script regenera el blockout con código de salida 0, con Blender en segundo plano, aislado y sin red.
- La versión vertical mantiene al protagonista en cuadro.

## Presupuesto

Tope de 5 vueltas de refinamiento; vistas a baja resolución; registrar tiempo, tokens y número de vueltas. Si no se alcanza la aceptación dentro del tope, se informa y se replantea: no se amplía solo.

## Fuera de alcance

Materiales finales, el colibrí definitivo (Laboratorio 1), integración web (Laboratorio 2), cualquier cambio en un repositorio consumidor.

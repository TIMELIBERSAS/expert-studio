# Piloto controlado
1. Registrar caso, ref, datos sintéticos y viewport. Capturar estado base.
2. Ejecutar diagnóstico con y sin skill auditada usando el mismo modelo y presupuesto.
3. Registrar resultados, tiempo, tokens y hallazgos falsos. Repetir si hay variabilidad.
4. Revisor independiente puntúa claridad, jerarquía, densidad, coherencia, accesibilidad, interacción y adecuación (0–4 por dimensión; no es prueba de usabilidad).
5. Comparar alternativas con tareas representativas. No aprobar regresiones ni cambios de marca no autorizados.
6. Fundador selecciona dirección; implementación en worktree del producto; validar navegador, CI y revisión.
7. Registrar aprendizaje generalizable y decidir mantener, adaptar o retirar skill.

## Aprendizajes de la primera intervención real (panel de restaurante, dic-2026)
- **El revisor de otro proveedor bloquea de verdad.** Atrapó regiones vivas que repetían avisos, foco perdido al reintentar, selección indicada solo por color y una receta duplicada en la app en vez del paquete. Accesibilidad obligatoria, regresión funcional, seguridad y arquitectura bloquean; lo genuinamente menor (P3) se anota y no frena.
- **Toolchain First gana a la documentación a mano.** Una matriz de adopción generada desde el código y trinquetes con línea base que solo baja (pesos, grises, piezas a mano) evitan retrocesos mejor que una guía.
- **Lo generalizable va al paquete, apagado por omisión si cambia a otros consumidores**; un segundo consumidor real (validación transversal acotada) prueba que no hacen falta parches locales.
- **Comparar en condiciones equivalentes:** datos sintéticos, 320–1280 px, claro y oscuro, misma escala de letra; medir (px, piezas, señales) antes y después.
- **Operación:** colas por implementador con avisos «LISTO» y un coordinador que integra; esperas automáticas sin bloqueos cruzados (un candado de fila, no procesos que se buscan entre sí); nada durable en directorios temporales; antes de desplegar, comprobar que el frontend no pide al servidor en producción nada que no tenga y leer la versión viva (otro equipo puede desplegar a la vez).
- **Decisiones:** las de detalle visual las toma el especialista con evidencia; al responsable humano se le llevan prioridades, marca, producción y alcance.

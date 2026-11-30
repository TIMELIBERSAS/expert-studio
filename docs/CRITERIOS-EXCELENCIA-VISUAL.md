# Criterios de Excelencia Visual y Evaluación Multidimensional

## 1. Criterios diferenciados por tipo de producto

- **Paneles administrativos:** densidad operativa útil, jerarquía clara (escala de grises antes de color), tipografía tabular (`>=14px` en operación), productividad (atajos `/`, filtros instantáneos), estados optimistas/error, consistencia con tokens del consumidor y baja carga cognitiva. Prohibido 3D/animación decorativa que frene tareas.
- **Landing pages:** dirección artística coherente con la marca, narrativa clara (`storybrand-messaging` + `made-to-stick`, propuesta comprensible en `<5s`), originalidad sin copiar estética ajena, tipografía editorial, composición responsive, conversión medible y Core Web Vitals saludables.
- **Creative Engineering:** arte generativo, geometría procedural, partículas, shaders (`threejs-*`, `algorithmic-art`, `gsap-*`) y visualización interactiva **solo cuando explican el producto o relaciones del sistema**. Presupuesto de FPS, `prefers-reduced-motion` y fallback estático obligatorios.

## 2. Ponderación multidimensional (rúbrica 0–4 por dimensión)

| Dimensión | Panel Admin | Landing Page | Creative Eng. | Tipo de verificación |
|---|---:|---:|---:|---|
| Usabilidad | **25%** | 15% | 15% | Gate + revisión experta / pruebas usuario |
| Accesibilidad (WCAG 2.2 AA) | **20%** | **20%** | **15%** | Gate obligatorio (teclado, foco, contraste) |
| Calidad visual / Jerarquía | 15% | **20%** | 15% | Revisión experta + capturas |
| Originalidad / Dirección artística | 5% | **20%** | **25%** | Revisión experta (sin copia de terceros) |
| Rendimiento | 15% | 15% | **20%** | Métrica objetiva (consola, FPS, CWV) |
| Propósito y coherencia | 10% | 10% | 10% | Revisión independiente vs contrato |
| Productividad / Eficiencia | **10%** | — | — | Tarea representativa cronometrada |

> **Regla:** Los **gates obligatorios** (0 errores de consola, 0 bloqueantes WCAG 2.2 AA, `prefers-reduced-motion`, cero regresiones funcionales) bloquean aprobación independientemente del promedio ponderado.

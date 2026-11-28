# Metodología IPERC del proyecto

## Marco

La Ley N.° 29783 obliga al empleador a identificar peligros, evaluar riesgos y establecer medidas de
control; su artículo 57 (verificado en el corpus cargado) exige actualizar la evaluación de riesgos al
menos una vez al año o cuando cambien las condiciones de trabajo. El D.S. N.° 005-2012-TR desarrolla
esas obligaciones.

Este proyecto **no reproduce un formato oficial específico** de matriz IPERC. Aplica una matriz 3×3 de
uso extendido en la práctica peruana, configurable en `app/services/iperc_service.py`
(`LEVEL_MATRIX`). Cualquier cambio del formato debe actualizar este documento y las pruebas.

## Matriz de evaluación

| Probabilidad \ Severidad | Ligeramente dañino | Dañino | Extremadamente dañino |
|---|---|---|---|
| **Baja** | Trivial | Tolerable | Moderado |
| **Media** | Tolerable | Moderado | Importante |
| **Alta** | Moderado | Importante | Intolerable |

Existe una diferencia entre `Moderado` y `Importante`: el primero admite plazos; el segundo exige
acción prioritaria. `Intolerable` implica no iniciar o detener la actividad.

## Criterios de probabilidad

Se evalúa la exposición real en el puesto, no la historia del sector:

- **Baja**: exposición ocasional, controles existentes evidentes, tarea esporádica.
- **Media**: exposición recurrente durante la jornada, controles parciales o dependientes de conducta.
- **Alta**: exposición permanente o diaria, ausencia visible de control, tarea crítica sin barrera.

## Criterios de severidad

- **Ligeramente dañino**: lesión sin incapacidad permanente (golpe menor, irritación leve).
- **Dañino**: lesión con incapacidad temporal o secuelas reversibles (fractura, quemadura, corte profundo).
- **Extremadamente dañino**: muerte, amputación, incapacidad permanente o daño a varias personas.

## Regla de información insuficiente

Si la evidencia visual no permite justificar probabilidad o severidad, el campo queda `null`, el nivel
queda `null` y la fila se marca `requires_review: true`. **No se completa por defecto ni por analogía.**
El nivel se recalcula siempre en el backend a partir de la matriz; un nivel propuesto por el modelo que
no coincida se descarta y se registra en `observations`.

## Riesgo residual

Se calcula con la misma matriz después de aplicar los controles propuestos. Solo se completa si los
controles justifican la reducción; si no, queda pendiente. No se asume una reducción automática por
"haber propuesto controles".

## Jerarquía de controles

Orden obligatorio: Eliminación → Sustitución → Ingeniería → Administrativo → EPP. Una propuesta que
solo contiene EPP se marca como insuficiente (`observations`) y requiere revisión.

## Estadísticas del MTPE: qué NO son

El dataset contiene únicamente **notificaciones de accidentes mortales 2012–2024**. Sirve como contexto
agregado por actividad, región y forma del accidente. **No es la probabilidad de que ocurra un accidente
en el establecimiento analizado** y no se usa para asignar probabilidad en la matriz, tal como exige el
AGENTS.md. Tampoco permite afirmar cuántos trabajadores fallecieron: no hay identificador de evento ni
de persona, y se conservan 191 filas duplicadas exactas por esa misma razón.

## Límites de la propuesta

- Basada en evidencia visual parcial (un video de ~20 s o hasta 4 fotos).
- No inspecciona instalaciones, documentos ni condiciones no visibles.
- No reemplaza la evaluación de un profesional competente de SST ni la aprobación del empleador.
- Toda salida se entrega como propuesta preliminar con `disclaimer` y `requires_review: true`.

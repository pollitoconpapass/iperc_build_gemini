# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Dueños y encargados de Seguridad y Salud en el Trabajo (SST) de PYMES peruanas: talleres, almacenes, obras.
Graban unos 20 s del local con el celular y luego suben el material, revisan la matriz y descargan el Excel
desde una laptop o PC de oficina (confirmado por el usuario).

## Product Purpose

IPERC al Toque convierte un video corto (≤ 30 s) o hasta 4 fotos de un entorno laboral en una **propuesta
preliminar** de matriz IPERC: peligros visibles con evidencia, estadísticas oficiales del MTPE, referencias
normativas peruanas (Ley 29783, D.S. 005-2012-TR), matriz 3×3, charla de seguridad de ~5 minutos y Excel.
Éxito: una PYME obtiene en minutos un punto de partida defendible que antes requería asesoría pagada.

## Positioning

Cruza lo que se ve en el video del propio local con datos oficiales del MTPE y con la norma peruana, y muestra
cada fuente por separado (evidencia visual, estadística oficial, referencia normativa, recomendación de IA).

## Operating Context

Flujo Streamlit de 5 pantallas: inicio → datos del establecimiento → video o fotos → análisis → resultados
(tabs de peligros, estadísticas, normativa, matriz y charla) → descarga de Excel de 3 hojas.

## Capabilities and Constraints

- Stack fijo: Python + Streamlit + Gemini (google-genai, Vertex AI). Sin React, Next.js ni backend aparte.
- El dataset del MTPE cubre solo accidentes mortales 2012–2024; los conteos no son totales.
- La probabilidad queda "Pendiente" cuando la evidencia no la justifica; nunca se rellena a mano.
- Las tareas de diseño cambian solo lo visual; la lógica interna y el flujo se mantienen.

## Brand Commitments

- Nombre: **IPERC al Toque**.
- Advertencia obligatoria y visible: los resultados son propuestas preliminares de IA y no reemplazan la
  evaluación de un responsable competente de SST.
- Estilo pedido por el usuario: ventana de app macOS, con la paleta de colores y la tipografía de Gemini.

## Evidence on Hand

- `data/Dataset__Noti_AT_Mort_SAT_0.csv` (MTPE), `data/legal/` (Ley 29783, D.S. 005-2012-TR).
- No hay testimonios, clientes ni métricas de uso: no inventarlos.

## Product Principles

1. Nunca presentar como exitoso un análisis que no lo fue.
2. Separar siempre qué vio la IA, qué dice la estadística y qué dice la norma.
3. Lo preliminar se dice en voz alta, no en letra chica.
4. Hablar el español de una PYME peruana, no jerga de consultora.

# IPERC al Toque

Genera una **propuesta preliminar** de matriz IPERC a partir de un video corto o hasta 4 fotos de un
entorno laboral. La IA identifica peligros visibles, los cruza con notificaciones de accidentes mortales
del MTPE y con normativa peruana, y entrega matriz, charla de seguridad y Excel.

> Propuesta preliminar generada con IA. No reemplaza la evaluación, validación ni aprobación del
> responsable competente de Seguridad y Salud en el Trabajo.

## Requisitos

- Python 3.11+
- Google Cloud CLI (`gcloud`) con Vertex AI y credenciales ADC
- `ffmpeg`/`ffprobe` (duración y compresión del video)
- `tesseract` con idioma `spa` solo si algún PDF normativo es escaneado

## Puesta en marcha

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # GOOGLE_CLOUD_PROJECT=ge-upc-hack-02, GOOGLE_CLOUD_LOCATION=global
gcloud auth application-default login
gcloud auth application-default set-quota-project ge-upc-hack-02
python scripts/inspect_dataset.py          # regenera docs/MTPE_DATASET_ANALYSIS.md
python scripts/ingest_documents.py         # embeddings + índice local (requiere API)
streamlit run app/main.py
```

La app arranca aunque falten servicios: muestra el diagnóstico en la pantalla de inicio. No presenta un
análisis como exitoso si Vertex AI no está disponible.

## Qué hay en el repositorio

| Ruta | Contenido |
|---|---|
| `app/main.py` | Flujo Streamlit de 5 pantallas |
| `app/services/` | Visión, estadísticas, IPERC, charla y Excel |
| `app/rag/` | Ingesta, embeddings, índice local y recuperación |
| `data/legal/` | Ley 29783 y D.S. 005-2012-TR con su procedencia |
| `data/` | CSV original del MTPE (no se modifica) |
| `docs/` | Arquitectura, análisis del dataset y metodología IPERC |
| `tests/` | pytest con mocks; no llama a servicios externos |

## Flujo

1. Datos del establecimiento (actividad y región se eligen del catálogo del dataset).
2. Carga de un video (≤ 30 s) o hasta 4 fotos.
3. Análisis: peligros → estadísticas MTPE → normativa → matriz 3×3 → charla.
4. Resultados separados por origen: evidencia visual, estadística oficial, referencia normativa e IA.
5. Descarga del Excel (3 hojas).

## Límites conocidos

- El dataset cubre **solo accidentes mortales 2012–2024**; los conteos no son totales de accidentes ni de
  fallecidos. Ver `docs/MTPE_DATASET_ANALYSIS.md`.
- La probabilidad de la matriz queda pendiente cuando la evidencia no la justifica; no se rellena a mano.
- El índice vectorial es local. La migración a Vertex AI Vector Search está documentada en
  `docs/ARCHITECTURE.md` y requiere autorización de costo.
- El corpus legal actual no tiene reglas específicas de riesgo eléctrico ni trabajos en altura: las citas
  para esos peligros son obligaciones generales (ver `docs/ARCHITECTURE.md`).
- Un análisis completo tarda ~1–1,5 min (la charla es la etapa más lenta, ~35 s).

## Pruebas

```bash
pytest
```

# IPERC al Toque

Genera una **propuesta preliminar** de matriz IPERC a partir de un video corto o hasta 4 fotos de un
entorno laboral. La IA identifica peligros visibles, los cruza con notificaciones de accidentes mortales
del MTPE y con normativa peruana, y entrega matriz, medidas preventivas y Excel.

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

| Ruta            | Contenido                                              |
| --------------- | ------------------------------------------------------ |
| `app/main.py`   | Flujo Streamlit de 5 pantallas                         |
| `app/services/` | Visión, estadísticas, IPERC, anotación y Excel         |
| `app/rag/`      | Ingesta, embeddings, índice local y recuperación       |
| `data/legal/`   | Ley 29783 y D.S. 005-2012-TR con su procedencia        |
| `data/`         | CSV original del MTPE (no se modifica)                 |
| `docs/`         | Arquitectura, análisis del dataset y metodología IPERC |
| `tests/`        | pytest con mocks; no llama a servicios externos        |

## Flujo

1. Datos del establecimiento (actividad y región se eligen del catálogo del dataset).
2. Carga de un video (≤ 30 s) o hasta 4 fotos.
3. Análisis: peligros → estadísticas MTPE → normativa → matriz 3×3.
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
- Un análisis completo tarda ~30–40 s (la matriz es la etapa más lenta, ~15 s).

## Pruebas

```bash
pytest
```

## Demostración de resultados

<p align="center"><img src="./public/image-0.png" width="800" alt="Captura de prueba de estrés 1"></p>
<p align="center"><img src="./public/image-1.png" width="800" alt="Captura de prueba de estrés 2"></p>
<p align="center"><img src="./public/image-2.png" width="800" alt="Captura de prueba de estrés 3"></p>
<p align="center"><img src="./public/image-3.png" width="800" alt="Captura de prueba de estrés 4"></p>
<p align="center"><img src="./public/image-4.png" width="800" alt="Captura de prueba de estrés 5"></p>
<p align="center"><img src="./public/image-5.png" width="800" alt="Captura de prueba de estrés 6"></p>

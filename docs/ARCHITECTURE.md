# Arquitectura — IPERC al Toque

## Flujo

```
Streamlit (app/main.py)
  └─ ui/home → ui/upload → ui/analysis → ui/results
        análisis:
          1. vision_service      → Gemini multimodal (Vertex, inline) → HazardReport (Pydantic)
          2. iperc_service       → mtpe_tools → mtpe_service (pandas, CSV local)
          3. rag/retriever       → embeddings (Gemini) + NumpyStore (coseno)
          4. iperc_service       → Gemini estructurado + matriz 3x3 + merge determinístico
          5. annotation_service  → marcos de color (PIL, sin Gemini)
          6. excel_service       → openpyxl (3 hojas)
```

Módulos y responsabilidades:

| Módulo | Responsabilidad |
|---|---|
| `app/config.py` | Variables de entorno y diagnóstico de dependencias |
| `app/services/mtpe_service.py` | Única capa de lectura y normalización del CSV |
| `app/tools/mtpe_tools.py` | Esquemas + validación de argumentos; puerta única a las consultas |
| `app/services/gemini_service.py` | Cliente Vertex AI (ADC), multimedia inline y salida estructurada |
| `app/services/video_service.py` | Validación de extensión, tamaño y duración (ffprobe) |
| `app/services/vision_service.py` | Prompt anti-alucinación + esquema de peligros |
| `app/services/pipeline.py` | Orquestación del análisis, sin Streamlit (testeable) |
| `app/services/iperc_service.py` | Metodología, recálculo de niveles, merge y observaciones |
| `app/services/annotation_service.py` | Marcos numerados sobre foto o fotograma |
| `app/services/excel_service.py` | Exportación XLSX |
| `app/rag/*` | Ingesta, embeddings, almacén vectorial, recuperación |

## Decisiones (y por qué)

- **Vertex AI con ADC**, no API key: la key de la cuenta responde 403 sobre `generativelanguage.googleapis.com`.
  Proyecto `ge-upc-hack-02`, location `global`, modelo `gemini-3.5-flash` (probado con imagen y video).
- **Un solo modelo multimodal** (`GEMINI_MODEL`). No se justifica separar visión y razonamiento para este volumen.
- **Multimedia inline**: Vertex no ofrece Files API; el video se recomprime con ffmpeg a 720p/900 kbps si
  supera 8 MB, y el total inline se mantiene bajo 20 MB.
- **Sin bucle de function calling**: el flujo peligro → consulta es determinístico. Gemini nunca construye filtros ni ve SQL (AGENTS.md §20.2).
- **RAG local en memoria** (`numpy`, coseno) con `text-embedding-005` a 768 dimensiones (único modelo de embeddings disponible en `global`). Menos de 300 fragmentos; no se necesita infraestructura. Prohibido ChromaDB/FAISS (AGENTS.md §20.3).
- **Sin DuckDB**: 2 172 filas, pandas sobra.
- **OCR de respaldo** con `tesseract -l spa` + `pypdfium2` cuando el PDF no trae capa de texto. La copia escaneada de la Ley 29783 se reemplazó por una versión con texto.
- **El nivel de riesgo se recalcula en el backend** con la matriz 3×3; lo que propone el modelo solo aporta probabilidad y severidad, y se descarta si es inconsistente.
- **Sin categoría MTPE equivalente** (orden y limpieza, "Other", o filtros sin registros) se muestra la
  referencia general de la actividad/región, rotulada como tal; nunca se atribuye al peligro.
- **Las referencias legales nunca las genera el modelo**: se copian del índice para el peligro correspondiente. Si no hay recuperación, se dice explícitamente.

## Datos

- `data/Dataset__Noti_AT_Mort_SAT_0.csv`: 2 172 notificaciones de accidentes **mortales** (SAT–MTPE, 2012–2024), leído con `skiprows=2`, `sep="|"`, `encoding="latin-1"`. Detalle en `docs/MTPE_DATASET_ANALYSIS.md`.
- `data/legal/`: Ley N.° 29783 y D.S. N.° 005-2012-TR, descargados de gob.pe el 2026-11-28. URLs y fecha en `metadata.json`.
- `data/index/`: `chunks.json` + `vectors.npy`, generados por `scripts/ingest_documents.py`. No se versiona.
- Corpus actual: 272 fragmentos. **No contiene disposiciones específicas de riesgo eléctrico ni trabajos en
  altura**; las referencias recuperadas para esos peligros son obligaciones generales (Ley 29783 arts. 54-79).
  Para citas sectoriales habría que añadir el reglamento de construcción (D.S. 011-2019-TR) y normativa eléctrica.

## Ejecución

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # GOOGLE_CLOUD_PROJECT + location
gcloud auth application-default login
gcloud auth application-default set-quota-project ge-upc-hack-02
python scripts/inspect_dataset.py
python scripts/ingest_documents.py --dry-run   # verifica troceado sin API
python scripts/ingest_documents.py             # embeddings + índice
streamlit run app/main.py
pytest
```

Requisitos del sistema: `ffprobe` (validación de video) y, solo si algún PDF es escaneado, `tesseract` con idioma `spa`.

## Migración a Vertex AI Vector Search

El adaptador debe implementar `build(chunks, vectors)` y `search(vector, k)` de `app/rag/vector_store.py` y devolver `(chunk, score)` con la misma forma.

1. Proyecto ya disponible: `ge-upc-hack-02` (Vertex AI activo en location `global`).
2. ADC configurado (ya usado por Gemini y embeddings).
3. Crear índice con dimensión **768** y métrica coseno; desplegarlo en un endpoint (esto es lo que genera costo por hora).
4. Regenerar los vectores: la dimensionalidad y el modelo de embeddings deben coincidir con el índice.
5. Configurar `GOOGLE_CLOUD_PROJECT`, `GOOGLE_CLOUD_LOCATION`, `VERTEX_AI_INDEX_ENDPOINT_ID`, `VERTEX_AI_DEPLOYED_INDEX_ID`, `VERTEX_AI_INDEX_ID`.
6. Verificar con `scripts/` una consulta de prueba antes de cambiar la app.

No se aprovisiona ningún recurso cloud sin autorización explícita del responsable (AGENTS.md §20.6).

## Seguridad y trazabilidad

- No hay API key: se usan credenciales ADC del usuario o de un service account, nunca en el repositorio.
- Los archivos subidos van a un directorio temporal y se eliminan al iniciar otro análisis o reiniciar el flujo.
- Caps: 1 video o 4 fotos, 100 MB, 30 s de duración.
- Cada resultado conserva su origen: evidencia visual (Gemini), estadística (MTPE), normativa (RAG) y recomendación (IA).
- El Excel y la UI muestran siempre el aviso de propuesta preliminar.

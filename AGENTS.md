# AGENTS.md — IPERC al Toque

## 1. Contexto del proyecto

Estás desarrollando **IPERC al Toque**, una aplicación web basada en inteligencia artificial que permite generar propuestas preliminares de matrices IPERC (Identificación de Peligros, Evaluación de Riesgos y Medidas de Control) a partir de videos o fotografías de entornos laborales.

El proyecto está orientado principalmente a pequeñas y medianas empresas (PYMES) peruanas que necesitan identificar peligros laborales y establecer medidas preventivas de acuerdo con la normativa peruana de Seguridad y Salud en el Trabajo.

### Problema

La Ley N.º 29783 establece obligaciones relacionadas con la identificación de peligros y evaluación de riesgos laborales.

Muchas PYMES tienen dificultades para elaborar y mantener sus matrices IPERC debido a la complejidad del proceso y al costo de contratar asesoría especializada.

IPERC al Toque busca simplificar la identificación inicial de peligros mediante inteligencia artificial multimodal, complementando el análisis con estadísticas oficiales del MTPE y documentación normativa.

### Objetivo principal

Permitir que un usuario grabe un video de aproximadamente 20 segundos de su taller, almacén, obra u otro entorno laboral y obtenga:

1. Identificación preliminar de peligros.
2. Evidencia visual de los peligros identificados.
3. Estadísticas relacionadas con accidentes laborales del MTPE.
4. Referencias normativas relevantes.
5. Propuesta de matriz IPERC.
6. Exportación de la matriz a Excel.
7. Charla de seguridad de aproximadamente cinco minutos.

**Advertencia obligatoria:** Los resultados son propuestas preliminares generadas mediante IA. No reemplazan la evaluación, validación ni aprobación de un profesional o responsable competente de Seguridad y Salud en el Trabajo.

---

## 2. Stack tecnológico obligatorio

El proyecto se desarrollará desde cero utilizando las siguientes tecnologías:

| Componente                         | Tecnología                     |
| ---------------------------------- | ------------------------------ |
| Lenguaje                           | Python                         |
| Interfaz web                       | Streamlit                      |
| IA multimodal                      | Google Gemini API              |
| SDK de Gemini                      | google-genai                   |
| IA de razonamiento                 | Gemini                         |
| Procesamiento de videos e imágenes | Gemini Multimodal              |
| Function Calling                   | Gemini Function Calling        |
| Dataset estadístico                | CSV del MTPE                   |
| Procesamiento de datos             | Pandas                         |
| Consultas eficientes               | DuckDB, si resulta conveniente |
| RAG                                | Vertex AI Vector Search        |
| Embeddings                         | Modelo compatible de Google    |
| Validación de datos                | Pydantic                       |
| Exportación Excel                  | openpyxl                       |
| Configuración                      | python-dotenv                  |
| Pruebas                            | pytest                         |

No introducir frameworks adicionales sin una justificación técnica.

No utilizar React, Next.js, Flutter ni desarrollar un backend independiente mediante FastAPI para el MVP.

Streamlit será responsable de la interfaz y de invocar los servicios Python mediante módulos independientes.

La arquitectura interna debe permanecer modular para permitir separar el frontend y backend en el futuro si fuera necesario.

---

## 3. Arquitectura general

La aplicación tendrá cuatro componentes principales:

### 3.1. Streamlit

Será la interfaz principal.

Responsabilidades:

- Mostrar la pantalla inicial.
- Recopilar información del establecimiento.
- Permitir cargar videos y fotografías.
- Mostrar vistas previas.
- Iniciar el análisis.
- Mostrar el progreso del procesamiento.
- Visualizar los peligros identificados.
- Mostrar estadísticas del MTPE.
- Presentar referencias legales.
- Mostrar la matriz IPERC.
- Mostrar la charla de seguridad.
- Permitir descargar el Excel.

La interfaz debe ser intuitiva y estar diseñada para una demostración durante una hackathon.

No implementar lógica compleja de negocio directamente dentro de los archivos de interfaz.

### 3.2. Gemini

Utilizar la API oficial de Google Gemini mediante `google-genai`.

Responsabilidades:

- Análisis multimodal de videos y fotografías.
- Identificación preliminar de peligros.
- Descripción de evidencia visual.
- Clasificación de peligros.
- Function Calling para consultar estadísticas.
- Interpretación de información recuperada por RAG.
- Generación estructurada de la matriz IPERC.
- Generación de la charla de seguridad.

Configurar el modelo mediante variables de entorno.

No asumir que es necesario utilizar modelos diferentes para visión y razonamiento. Evaluar primero un único modelo multimodal que soporte las funcionalidades necesarias.

Si se utilizan modelos diferentes, mantenerlos configurables.

### 3.3. Dataset del MTPE

El proyecto cuenta con un archivo CSV local que contiene información sobre accidentes de trabajo.

Este dataset es una fuente estructurada y debe consultarse mediante código Python.

Responsabilidades:

- Inspeccionar el dataset.
- Identificar sus columnas.
- Normalizar los campos necesarios.
- Realizar filtros por actividad económica.
- Realizar filtros por región.
- Consultar tipos o categorías de accidentes.
- Calcular estadísticas.
- Proporcionar resultados a Gemini mediante Function Calling.

No utilizar RAG ni embeddings para calcular estadísticas del CSV.

### 3.4. RAG con Vertex AI Vector Search

El sistema RAG se utilizará exclusivamente para recuperar documentación normativa y fundamentar las recomendaciones.

Tecnología obligatoria: Google Cloud Vertex AI Vector Search.

Responsabilidades:

- Procesar documentos legales.
- Extraer texto.
- Dividir documentos en chunks.
- Generar embeddings.
- Crear y consultar un índice vectorial.
- Recuperar fragmentos normativos.
- Proporcionar contexto verificable a Gemini.

No implementar ChromaDB ni FAISS como sustitutos de Vertex AI Vector Search.

---

## 4. Configuración de Gemini

Utilizar:

`google-genai`

Variable obligatoria:

`GEMINI_API_KEY`

Modelos configurables:

`GEMINI_MODEL`
`GEMINI_VISION_MODEL`

No escribir credenciales directamente en el código.

La API Key debe permanecer exclusivamente en el entorno del backend de Streamlit.

Documentación oficial:

https://ai.google.dev/gemini-api/docs

Consultar la documentación oficial antes de implementar:

- Análisis de video.
- Procesamiento de imágenes.
- Files API.
- Generación estructurada.
- Function Calling.
- Configuración de modelos.
- Manejo de archivos multimedia.

### Reglas de integración

- Implementar un servicio independiente `gemini_service.py`.
- Implementar un servicio independiente `vision_service.py`.
- Controlar errores y límites de solicitudes.
- Implementar validación de respuestas.
- Evitar llamadas innecesarias a Gemini.
- Utilizar respuestas estructuradas cuando sea posible.
- Registrar errores sin exponer credenciales.
- Considerar el consumo y costo de tokens.

No asumir que Gemini tiene acceso directo al CSV o a Vertex AI.

Las consultas deben ejecutarse mediante herramientas Python y los resultados deben entregarse explícitamente al modelo.

---

## 5. Procesamiento del dataset del MTPE

Antes de desarrollar las consultas, inspeccionar el CSV disponible.

No asumir:

- Nombres de columnas.
- Formato de fechas.
- Categorías de accidentes.
- Nombres de regiones.
- Existencia de datos de fallecimientos.
- Existencia de información sobre actividades económicas.

### Primera tarea obligatoria

Crear un script de exploración del dataset que permita identificar:

1. Número de filas.
2. Número de columnas.
3. Nombre de cada columna.
4. Tipo de dato.
5. Valores nulos.
6. Valores duplicados.
7. Valores únicos de las columnas categóricas.
8. Rango de fechas.
9. Distribución geográfica.
10. Distribución por actividad económica.
11. Distribución por categoría o tipo de accidente.

Documentar los resultados en:

`docs/MTPE_DATASET_ANALYSIS.md`

No modificar el archivo original.

Crear una capa de procesamiento independiente para normalizar los datos.

### Consultas estadísticas

Implementar herramientas Python que Gemini pueda invocar.

Contratos iniciales sugeridos:

`get_accident_statistics(activity, region, accident_type, start_year, end_year)`

Consulta estadísticas de accidentes según los filtros disponibles.

`get_activity_statistics(activity, region)`

Obtiene información estadística general de una actividad económica.

`get_accident_type_distribution(activity, region)`

Obtiene la distribución de accidentes por categoría.

`get_available_categories()`

Devuelve las categorías disponibles en el dataset.

Adaptar estos contratos a las columnas reales.

Cada resultado debe incluir:

- Cantidad de registros.
- Filtros aplicados.
- Periodo consultado.
- Actividad económica.
- Región.
- Tipo de accidente.
- Fuente.
- Limitaciones.

No presentar el total de notificaciones como total de trabajadores accidentados o fallecidos si el dataset no permite establecerlo.

No extrapolar cantidades ni inventar estadísticas.

Si no existen registros para una consulta, indicarlo claramente.

---

## 6. IA multimodal: identificación de peligros

El usuario podrá cargar:

- Un video de aproximadamente 20 segundos.
- Una o varias fotografías.

Priorizar videos cortos para la demostración.

Validar:

- Extensión.
- MIME type.
- Tamaño.
- Duración.
- Resolución cuando sea posible.

Utilizar las capacidades multimodales de Gemini.

Si se utiliza la Files API, gestionar correctamente la carga, disponibilidad y eliminación de archivos temporales.

### Peligros que deben poder identificarse

- Riesgos eléctricos.
- Cables expuestos.
- Ausencia de protecciones visibles.
- Trabajos en altura.
- Ausencia de protección contra caídas visible.
- Objetos en zonas de tránsito.
- Herramientas mal almacenadas.
- Maquinaria aparentemente peligrosa.
- Productos químicos sin rotulación visible.
- Riesgos ergonómicos.
- Deficiencias visibles de orden y limpieza.
- Posibles riesgos de incendio.

No limitar el análisis exclusivamente a esta lista.

### Resultado esperado

Gemini debe devolver una estructura JSON validable.

Ejemplo:

{
"detected_hazards": [
{
"id": "hazard_001",
"name": "Cable eléctrico expuesto",
"description": "Se observa un cable aparentemente deteriorado.",
"hazard_category": "Electrical",
"visual_evidence": "Cable visible en el suelo junto a una zona de circulación.",
"location_in_scene": "Sector izquierdo",
"timestamp_seconds": 8.5,
"confidence": 0.91,
"potential_consequences": [
"Descarga eléctrica",
"Caída al mismo nivel"
],
"requires_human_verification": true
}
]
}

Los valores son ilustrativos.

### Reglas de análisis

- No identificar personas.
- No inferir información personal.
- No asegurar que una persona carece de EPP si la imagen no permite comprobarlo.
- No afirmar que una instalación cumple la normativa solamente porque parece estar en buenas condiciones.
- No inventar actividades laborales.
- Diferenciar observaciones visuales de inferencias.
- Indicar cuando una evidencia es insuficiente.
- Incluir timestamps cuando el video permita identificar el momento de la evidencia.
- Utilizar confidence como estimación del modelo, no como probabilidad estadística calibrada.

---

## 7. Function Calling

Implementar Function Calling mediante Gemini.

Las herramientas deben estar definidas en módulos Python independientes.

Directorio:

`app/tools/`

Archivo:

`mtpe_tools.py`

Gemini puede decidir qué herramienta invocar, pero nunca debe ejecutar directamente consultas SQL arbitrarias ni modificar el dataset.

El backend debe:

1. Definir los esquemas de las herramientas.
2. Enviar las herramientas disponibles a Gemini.
3. Recibir la solicitud de invocación.
4. Validar sus argumentos.
5. Ejecutar la función Python correspondiente.
6. Devolver el resultado.
7. Permitir que Gemini utilice la información obtenida.

Limitar el número de iteraciones de Function Calling.

Validar todos los parámetros antes de ejecutar una consulta.

Los resultados deben conservar su procedencia.

---

## 8. RAG con Vertex AI Vector Search

Implementar un sistema RAG basado en Google Cloud Vertex AI Vector Search.

### Documentos iniciales

- Ley N.º 29783.
- Decreto Supremo N.º 005-2012-TR.
- Modificaciones normativas relevantes.
- Documentación oficial complementaria relacionada con SST, cuando corresponda.

Utilizar documentos oficiales y verificar su vigencia.

### 8.1. Preparación documental

Implementar:

`app/rag/ingestion.py`

Responsabilidades:

1. Leer documentos PDF.
2. Extraer texto.
3. Limpiar encabezados y pies de página.
4. Detectar artículos y secciones.
5. Dividir el contenido en chunks.
6. Conservar metadatos.
7. Preparar los documentos para generar embeddings.

Cada fragmento debe conservar:

- `document_name`
- `document_type`
- `law_number`
- `article_number`
- `chapter`
- `page_number`
- `source`
- `content`
- `chunk_id`

Evitar dividir artículos legales de manera que pierdan su contexto.

### 8.2. Embeddings

Utilizar un modelo de embeddings compatible con Vertex AI Vector Search.

Evaluar el modelo de embeddings de Google que mejor se adapte al idioma español y al contenido jurídico.

Configurar:

- Modelo de embeddings.
- Dimensionalidad.
- Identificador del proyecto.
- Región.
- Identificador del índice.

La dimensionalidad debe coincidir exactamente con la configuración del índice vectorial.

No cambiar el modelo de embeddings sin considerar la necesidad de regenerar los vectores existentes.

### 8.3. Vertex AI Vector Search

Utilizar Vertex AI Vector Search como almacenamiento y mecanismo de búsqueda vectorial.

Crear módulos independientes:

`app/rag/embeddings.py`

`app/rag/vector_store.py`

`app/rag/retriever.py`

Responsabilidades:

- Generar embeddings.
- Preparar datapoints.
- Crear o utilizar el índice.
- Insertar vectores.
- Consultar vecinos similares.
- Recuperar metadatos y contenido asociado.

Utilizar los recursos de Google Cloud mediante credenciales apropiadas.

No asumir que la API Key de Gemini proporciona acceso a Vertex AI Vector Search.

### 8.4. Configuración de Google Cloud

Variables de entorno sugeridas:

`GOOGLE_CLOUD_PROJECT=`
`GOOGLE_CLOUD_LOCATION=`
`VERTEX_AI_INDEX_ENDPOINT_ID=`
`VERTEX_AI_DEPLOYED_INDEX_ID=`
`VERTEX_AI_INDEX_ID=`
`VERTEX_AI_EMBEDDING_MODEL=`
`GOOGLE_APPLICATION_CREDENTIALS=`

Utilizar Application Default Credentials cuando sea posible.

En desarrollo local, configurar autenticación mediante Google Cloud CLI o el mecanismo oficial correspondiente.

No subir archivos de credenciales al repositorio.

Documentar los pasos necesarios para:

1. Configurar el proyecto de Google Cloud.
2. Habilitar las APIs necesarias.
3. Configurar permisos IAM.
4. Crear el índice.
5. Desplegar el índice en un endpoint.
6. Insertar los embeddings.
7. Consultar el índice.

Antes de crear recursos de pago, explicar los requisitos y posibles costos.

No crear recursos cloud ni realizar operaciones que generen costos sin autorización explícita del desarrollador.

### 8.5. Recuperación normativa

Cuando Gemini identifique un peligro, generar una consulta contextual para recuperar fragmentos legales relevantes.

Ejemplo:

Peligro: cable eléctrico expuesto.

Consulta:

"Obligaciones de prevención de riesgos eléctricos, instalaciones seguras, mantenimiento y protección de trabajadores".

Recuperar los fragmentos más relevantes.

Incluir:

- Documento.
- Artículo.
- Fragmento.
- Página.
- Fuente.
- Identificador del fragmento.

No utilizar únicamente similitud semántica como prueba de aplicabilidad legal.

Verificar que el artículo recuperado realmente respalde la recomendación.

Si no se recupera documentación relevante, informar que no se encontró respaldo suficiente.

---

## 9. Generación de la matriz IPERC

Crear:

`app/services/iperc_service.py`

Este servicio combinará:

1. Peligros detectados por Gemini.
2. Actividad económica del establecimiento.
3. Estadísticas del MTPE.
4. Información normativa recuperada por RAG.

### Metodología de evaluación

Antes de implementar los cálculos de riesgo, investigar y documentar la metodología IPERC que utilizará el proyecto.

No inventar una matriz de probabilidad y severidad.

La metodología debe definir:

- Criterios de probabilidad.
- Criterios de severidad.
- Matriz de evaluación.
- Clasificación del nivel de riesgo.
- Criterios de riesgo residual.
- Tratamiento de información insuficiente.

La metodología debe ser configurable y quedar documentada en:

`docs/IPERC_METHODOLOGY.md`

Cuando falte información para evaluar el riesgo, dejar el campo pendiente de validación.

No confundir estadísticas históricas del MTPE con la probabilidad individual de que ocurra un accidente en el establecimiento analizado.

### JSON de salida

Definir esquemas Pydantic para validar la matriz.

Estructura conceptual:

{
"project": {
"name": "IPERC al Toque",
"activity": "Construcción",
"region": "Lima",
"generated_at": "ISO-8601"
},
"hazards": [
{
"id": "hazard_001",
"activity": "Trabajos eléctricos",
"task": "Manipulación de instalaciones",
"hazard": "Cable eléctrico deteriorado",
"risk": "Contacto eléctrico",
"consequences": [
"Electrocución",
"Quemaduras"
],
"visual_evidence": "Descripción de la evidencia",
"confidence": 0.91,
"initial_risk": {
"probability": null,
"severity": null,
"level": null
},
"controls": [
{
"hierarchy_level": "Eliminación",
"description": "Retirar de servicio la instalación deteriorada."
},
{
"hierarchy_level": "Ingeniería",
"description": "Implementar las protecciones eléctricas correspondientes."
},
{
"hierarchy_level": "Administrativo",
"description": "Establecer procedimientos de inspección."
}
],
"residual_risk": {
"probability": null,
"severity": null,
"level": null
},
"legal_references": [],
"mtpe_statistics": {
"available": false,
"value": null,
"period": null,
"filters": {}
},
"requires_review": true
}
],
"disclaimer": "Propuesta preliminar. Requiere evaluación y validación por el responsable competente de SST."
}

El esquema definitivo debe implementarse mediante modelos Pydantic.

### Jerarquía de controles

Priorizar:

1. Eliminación.
2. Sustitución.
3. Controles de ingeniería.
4. Controles administrativos.
5. Equipos de protección personal.

No generar recomendaciones limitadas exclusivamente al uso de EPP.

---

## 10. Generación de charla de seguridad

Crear:

`app/services/safety_talk_service.py`

Generar una charla de aproximadamente cinco minutos basada en los peligros identificados.

Estructura:

1. Título.
2. Objetivo.
3. Introducción.
4. Peligros identificados.
5. Consecuencias potenciales.
6. Medidas preventivas.
7. Recomendaciones prácticas.
8. Pregunta para los trabajadores.
9. Conclusión.

Utilizar lenguaje sencillo y directo.

Evitar afirmaciones alarmistas.

La charla debe estar relacionada con el establecimiento analizado y no ser una explicación genérica de seguridad laboral.

---

## 11. Exportación a Excel

Crear:

`app/services/excel_service.py`

Utilizar `openpyxl`.

El Excel debe contener tres hojas:

### Hoja 1: Matriz IPERC

- Actividad.
- Tarea.
- Peligro.
- Categoría.
- Riesgo.
- Consecuencias.
- Probabilidad.
- Severidad.
- Nivel de riesgo inicial.
- Medidas de control.
- Nivel de riesgo residual.
- Referencias normativas.
- Evidencia visual.
- Observaciones.

### Hoja 2: Estadísticas MTPE

- Tipo de accidente.
- Actividad económica.
- Región.
- Cantidad de registros.
- Periodo.
- Filtros aplicados.
- Fuente.

### Hoja 3: Referencias legales

- Documento.
- Artículo.
- Descripción.
- Fuente.
- Página.

Aplicar:

- Encabezados diferenciados.
- Filtros.
- Anchos de columnas.
- Ajuste de texto.
- Formato de fechas.
- Colores según niveles de riesgo calculados.

Streamlit debe permitir descargar el archivo mediante `st.download_button`.

---

## 12. Interfaz Streamlit

Crear una aplicación visualmente atractiva, moderna y sencilla.

La experiencia debe priorizar una demostración rápida.

### Pantalla 1: Inicio

- Nombre IPERC al Toque.
- Descripción del producto.
- Explicación del proceso.
- Botón para iniciar análisis.

### Pantalla 2: Información del establecimiento

Campos:

- Actividad económica.
- Región.
- Nombre del establecimiento (opcional).
- Descripción de actividades (opcional).

Las opciones deben utilizar categorías compatibles con el dataset cuando sea posible.

### Pantalla 3: Carga multimedia

Utilizar:

- `st.file_uploader`
- Vista previa del archivo.
- Soporte para video y fotografías.
- Validación de archivos.
- Botón de análisis.

### Pantalla 4: Procesamiento

Utilizar `st.status`, `st.progress` o mecanismos equivalentes para mostrar las etapas reales:

1. Analizando video con Gemini.
2. Identificando peligros.
3. Consultando estadísticas del MTPE.
4. Recuperando normativa mediante Vertex AI.
5. Generando matriz IPERC.
6. Preparando charla de seguridad.

No mostrar etapas como completadas antes de terminar.

### Pantalla 5: Resultados

Presentar:

- Resumen del análisis.
- Peligros identificados.
- Evidencia visual.
- Confianza estimada.
- Estadísticas del MTPE.
- Referencias normativas.
- Matriz IPERC.
- Charla de seguridad.
- Descarga Excel.

Separar claramente:

- Observaciones visuales.
- Estadísticas oficiales.
- Recomendaciones generadas por IA.

Utilizar componentes nativos de Streamlit cuando sean suficientes.

No sobrecargar la interfaz con información técnica innecesaria.

---

## 13. Estructura del proyecto

Crear desde cero una estructura modular.

Estructura sugerida:

project/
│
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
│
├── app/
│ ├── main.py
│ ├── config.py
│ │
│ ├── ui/
│ │ ├── home.py
│ │ ├── upload.py
│ │ ├── analysis.py
│ │ └── results.py
│ │
│ ├── services/
│ │ ├── gemini_service.py
│ │ ├── vision_service.py
│ │ ├── video_service.py
│ │ ├── mtpe_service.py
│ │ ├── pipeline.py
│ │ ├── iperc_service.py
│ │ ├── annotation_service.py
│ │ └── excel_service.py
│ │
│ ├── tools/
│ │ └── mtpe_tools.py
│ │
│ ├── schemas/
│ │ ├── hazard.py
│ │ ├── iperc.py
│ │ └── statistics.py
│ │
│ ├── rag/
│ │ ├── ingestion.py
│ │ ├── embeddings.py
│ │ ├── vector_store.py
│ │ └── retriever.py
│ │
│
├── data/
│ ├── Dataset\_\_Noti_AT_Mort_SAT_0.csv
│ ├── legal/ # PDFs + metadata.json (procedencia)
│ └── index/ # generado por scripts/ingest_documents.py
│
├── docs/
│ ├── ARCHITECTURE.md
│ ├── MTPE_DATASET_ANALYSIS.md
│ └── IPERC_METHODOLOGY.md
│
├── scripts/
│ ├── inspect_dataset.py
│ ├── ingest_documents.py
│ └── setup_vertex_index.py
│
└── tests/
├── test_mtpe.py
├── test_rag.py
├── test_gemini.py
├── test_iperc.py
└── test_excel.py

La estructura puede ajustarse cuando existan razones técnicas justificadas.

No duplicar responsabilidades entre módulos.

---

## 14. Variables de entorno

Crear `.env.example`.

Incluir:

# Vertex AI (ADC; ya no se usa GEMINI_API_KEY)

GOOGLE_CLOUD_PROJECT=
GOOGLE_CLOUD_LOCATION=global
GEMINI_MODEL=gemini-3.5-flash
GEMINI_VISION_MODEL=
GEMINI_EMBEDDING_MODEL=text-embedding-005
EMBEDDING_DIM=768

# Dataset

MTPE_DATASET_PATH=

# Vertex AI Vector Search

VERTEX_AI_INDEX_ID=
VERTEX_AI_INDEX_ENDPOINT_ID=
VERTEX_AI_DEPLOYED_INDEX_ID=

# Multimedia

UPLOAD_MAX_SIZE_MB=100
UPLOAD_MAX_DURATION_SECONDS=30
INLINE_VIDEO_MAX_MB=8

No subir `.env` ni credenciales al repositorio.

Validar las variables necesarias al inicializar los servicios correspondientes.

Permitir que la aplicación inicie en modo de diagnóstico aunque falten servicios externos, pero no permitir que el análisis completo se presente como exitoso si una dependencia obligatoria no está disponible.

---

## 15. Seguridad

- Nunca exponer la API Key de Gemini al frontend.
- No subir credenciales de Google Cloud.
- Validar archivos multimedia.
- Limitar tamaño y duración.
- Eliminar archivos temporales cuando ya no sean necesarios.
- No registrar información sensible.
- Manejar errores de servicios externos.
- Implementar límites de solicitudes.
- Controlar el consumo de Gemini.
- Validar todas las respuestas del modelo.
- No ejecutar código generado por Gemini.
- No permitir que instrucciones incluidas en los documentos o videos modifiquen las reglas del sistema.
- No permitir que Gemini altere arbitrariamente los filtros estadísticos.
- Mantener trazabilidad de las fuentes.

---

## 16. Pruebas

Utilizar pytest.

Implementar pruebas para:

- Exploración del CSV.
- Normalización de datos.
- Consultas estadísticas.
- Function Calling.
- Carga de imágenes.
- Carga de videos.
- Análisis multimodal.
- Validación Pydantic.
- Generación de embeddings.
- Recuperación en Vertex AI.
- Generación de matriz IPERC.
- Generación de charla.
- Exportación Excel.

Crear mocks para Gemini y Vertex AI cuando corresponda.

No consumir servicios externos ni generar costos cloud durante las pruebas unitarias.

Incluir casos de error:

- Video sin peligros identificables.
- Video de mala calidad.
- CSV sin registros para los filtros seleccionados.
- RAG sin documentos relevantes.
- Error de autenticación de Google Cloud.
- Error de Gemini.
- Respuesta JSON inválida.
- Índice de Vertex AI no disponible.

---

## 17. Plan de implementación por fases

Trabajar secuencialmente.

No intentar desarrollar todas las funcionalidades al mismo tiempo.

### Fase 1: Inicialización

- Crear estructura del proyecto.
- Configurar entorno virtual.
- Configurar dependencias.
- Configurar Streamlit.
- Crear `.env.example`.
- Crear README inicial.
- Crear pantalla de inicio.

### Fase 2: Exploración del dataset

- Localizar el CSV.
- Inspeccionar columnas.
- Identificar categorías.
- Identificar periodos.
- Documentar estructura.
- Implementar consultas con Pandas.
- Crear herramientas para Function Calling.
- Probar los resultados estadísticos.

### Fase 3: Gemini multimodal

- Configurar Gemini.
- Implementar carga de archivos.
- Procesar videos e imágenes.
- Implementar identificación de peligros.
- Definir esquemas JSON.
- Validar resultados.

### Fase 4: RAG y Vertex AI

- Preparar documentación normativa.
- Implementar extracción de texto.
- Crear chunks.
- Implementar embeddings.
- Configurar Google Cloud.
- Crear índice y endpoint.
- Insertar vectores.
- Implementar recuperación.
- Verificar referencias legales.

Antes de aprovisionar recursos cloud, documentar los requisitos y costos y solicitar autorización.

### Fase 5: Function Calling

- Integrar herramientas del MTPE con Gemini.
- Configurar esquemas de funciones.
- Ejecutar consultas.
- Devolver resultados.
- Validar estadísticas.

### Fase 6: Generación IPERC

- Definir metodología.
- Crear modelos Pydantic.
- Combinar resultados de visión, estadísticas y RAG.
- Generar matriz.
- Validar resultados.
- Generar charla.

### Fase 7: Interfaz y exportación

- Implementar flujo completo en Streamlit.
- Mostrar procesamiento.
- Mostrar resultados.
- Integrar Excel.
- Mejorar experiencia de usuario.

### Fase 8: Pruebas y demostración

- Ejecutar pruebas.
- Corregir errores.
- Verificar fuentes.
- Preparar video de prueba.
- Preparar escenario en vivo.
- Documentar ejecución.

---

## 18. Reglas para el agente de programación

1. Trabajar desde cero respetando la arquitectura definida.
2. Antes de desarrollar, inspeccionar los archivos disponibles.
3. Buscar el CSV local antes de solicitar que se vuelva a proporcionar.
4. No asumir la estructura del dataset.
5. No modificar el CSV original.
6. No inventar datos estadísticos.
7. No inventar referencias legales.
8. Mantener separado el procesamiento estadístico del RAG.
9. Utilizar Vertex AI Vector Search como tecnología vectorial.
10. Utilizar Gemini mediante el SDK oficial.
11. Utilizar Streamlit como interfaz principal.
12. No introducir FastAPI ni React en el MVP.
13. Mantener módulos independientes y reutilizables.
14. Documentar las decisiones técnicas.
15. No aprovisionar recursos cloud con costo sin autorización.
16. Ejecutar pruebas después de cada fase.
17. Mantener actualizado el README.
18. No declarar terminada una funcionalidad que no haya sido probada.
19. No utilizar datos simulados como si fueran datos oficiales.
20. Si falta información indispensable, solicitarla antes de realizar suposiciones importantes.

### Primera instrucción de ejecución

Al comenzar a trabajar:

**NO IMPLEMENTES TODA LA APLICACIÓN INMEDIATAMENTE.**

Primero:

1. Inspecciona el entorno y verifica que el proyecto esté vacío o identifica los archivos existentes.
2. Localiza el CSV del MTPE.
3. Analiza su estructura y contenido.
4. Identifica qué información estadística puede obtenerse realmente.
5. Identifica qué documentos legales están disponibles.
6. Presenta un diagnóstico técnico.
7. Propón el plan de implementación definitivo.

Después de presentar el diagnóstico, comienza con la Fase 1 y continúa secuencialmente.

No esperes confirmación para tareas rutinarias que ya estén definidas en este documento.

Solicita confirmación únicamente para decisiones importantes no especificadas, especialmente creación de recursos de Google Cloud que puedan generar costos.

---

## 19. Criterio de éxito

La aplicación estará lista para la demostración cuando un usuario pueda:

1. Abrir IPERC al Toque.
2. Seleccionar su actividad económica y región.
3. Cargar o grabar un video de su establecimiento.
4. Obtener peligros identificados por Gemini.
5. Consultar estadísticas reales del dataset del MTPE.
6. Recuperar referencias normativas mediante Vertex AI Vector Search.
7. Generar una propuesta de matriz IPERC.
8. Visualizar las medidas de control.
9. Obtener una charla de seguridad de cinco minutos.
10. Descargar un archivo Excel.

Todos los resultados deben conservar su trazabilidad y distinguir claramente la evidencia visual, los datos estadísticos y las recomendaciones generadas por IA.

La aplicación debe indicar siempre que la matriz es preliminar y requiere validación por el responsable competente de SST.

---

## 20. Decisiones de implementación aprobadas (2026-11-28)

Estas decisiones fueron acordadas con el responsable del proyecto. Donde exista conflicto con una sección anterior, **prevalece esta sección**.

### 20.1 Dataset real del MTPE

- Archivo: `data/Dataset__Noti_AT_Mort_SAT_0.csv`. No renombrar ni modificar.
- Formato real: ISO-8859-1, separador `|`, **2 líneas de cabecera** (leer con `skiprows=2`).
- 2 172 registros, 9 columnas, periodo 2012–2024 (2024 incompleto).
- Contiene **exclusivamente notificaciones de accidentes mortales** (SAT–MTPE, corte 2024-07-18).
  Nunca presentar los conteos como total de accidentes, de trabajadores accidentados ni de fallecidos.
- No existe fecha del evento (solo año y mes), edad, hora ni gravedad: el modelo no puede inferirlas.
- 191 filas duplicadas exactas. Se **conservan**, porque no son distinguibles de dos víctimas del mismo evento; se documentan como limitación.
- Las categorías vienen sin normalizar (23 actividades, 27 regiones, `MAYO`/`Mayo`, etc.). Toda consulta pasa por la capa de normalización de `app/services/mtpe_service.py`.
- **No se usa DuckDB** en el MVP: pandas es suficiente para 2 172 filas.

### 20.2 Function Calling (sustituye el flujo de la sección 7)

- No se implementa el bucle de function calling. El flujo es determinístico: el backend decide qué consulta ejecutar.
- `app/tools/mtpe_tools.py` conserva los esquemas y la validación de argumentos, y es la única puerta de entrada a las consultas estadísticas. Gemini nunca construye filtros ni ve SQL.
- Motivo: mismo resultado con menos latencia, menos costo y sin riesgo de que el modelo altere los filtros.

### 20.3 RAG (ajusta la sección 8)

- **Demo:** índice local en memoria (`numpy`) en `data/index/`, embeddings `text-embedding-005` con 768 dimensiones vía Vertex AI (ADC). No genera costo de infraestructura.
- `app/rag/vector_store.py` define una interfaz única (`add` / `search`). El adaptador **Vertex AI Vector Search** se implementa cuando el responsable autorice proyecto, facturación y costo de índice + endpoint.
- Al migrar a Vertex AI se regeneran los vectores (la dimensionalidad debe coincidir con el índice).
- Prohibido ChromaDB y FAISS, también en la fase local.

### 20.4 Documentos legales

- Se descargan de fuente oficial (El Peruano / gob.pe) a `data/legal/` junto con `metadata.json` (URL y fecha de descarga).
- La lista de documentos se presenta al responsable **antes** de indexar.

### 20.5 Gemini (Vertex AI) — reemplaza `GEMINI_API_KEY` de §4 y §14

Verificado el 2026-11-28: la key creada en Google Cloud Console responde `403 ACCESS_DENIED` sobre
`generativelanguage.googleapis.com` (servicio no habilitado o key restringida), mientras la cuenta sí
tiene Vertex AI operativo. Por tanto:

- Se usa **Vertex AI con Application Default Credentials**: `genai.Client(vertexai=True, project=..., location="global")`.
  No se usa API key.
- Proyecto `ge-upc-hack-02`, location `global`, modelo `gemini-3.5-flash` (probado con imagen y video de 20 s,
  salida estructurada). `gemini-2.5-flash`/`-pro` **no** están disponibles en ese proyecto.
- `GEMINI_VISION_MODEL` es opcional y cae a `GEMINI_MODEL`.
- Los embeddings usan `text-embedding-005` (768 dims), el único que responde en `global`.
- La Files API es exclusiva de la API pública: el multimedia viaja **inline** y el video se recomprime
  con ffmpeg a 720p (900 kbps, sin audio) si supera `INLINE_VIDEO_MAX_MB` (8 MB).
- Respuestas estructuradas vía `response_schema` con modelos Pydantic.
- Antes de la demo: `gcloud auth application-default login` y
  `gcloud auth application-default set-quota-project ge-upc-hack-02`. Para uso continuo, service account.

### 20.6 Costos y límites

- Ningún recurso de Google Cloud se aprovisiona sin autorización explícita.
- Cada análisis consume como máximo: 1 llamada multimodal, 1 llamada de razonamiento (IPERC) y 1 lote de embeddings para la consulta normativa.
- Los archivos multimedia se validan (extensión, MIME, tamaño, duración) y se eliminan del entorno temporal al terminar el análisis.

### 20.7 Fuera de alcance del MVP

- DuckDB, bucle de function calling, deduplicación del CSV, autenticación de usuarios, base de datos persistente y despliegue cloud.

### 20.8 Sin charla de seguridad (reemplaza la sección 10 y el punto 9 de la sección 19)

- Se elimina `safety_talk_service` y la etapa de texto. En su lugar, la pestaña **Medidas preventivas**
  muestra los controles de la matriz IPERC con su jerarquía.
- Motivo: era la etapa más lenta (~37 s) y la que más tokens de salida consumía, sin aportar datos nuevos:
  los controles ya se generan en la matriz.
- El análisis queda en ~30–40 s. El Excel no cambia (nunca incluyó la charla).

### 20.9 Contexto de actividad cuando no hay estadística equivalente

- Si `get_hazard_context` no encuentra categoría equivalente (p. ej. orden y limpieza, "Other") o el filtro
  deja 0 registros, se añade `mtpe_context` con la estadística general de la actividad y región.
- Se muestra rotulado como **referencia general de la actividad, no de este peligro** (UI y Excel). Nunca
  se suma ni se presenta como si correspondiera al peligro detectado.

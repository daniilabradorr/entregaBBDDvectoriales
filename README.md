# RAG Noticias IA

Proyecto académico para la asignatura de **Bases de Datos Vectoriales**.

Implementa un sistema RAG para responder preguntas sobre **noticias recientes de Inteligencia Artificial** usando:
- `BAAI/bge-m3` para embeddings
- `Chroma` como base de datos vectorial local
- `gpt-4.1-mini` para generación de respuestas
- `Streamlit` como interfaz sencilla

## Estructura del proyecto

```bash
rag_noticias_ia/
├── app.py
├── config.py
├── ingest.py
├── query_cli.py
├── rag_pipeline.py
├── requirements.txt
├── .env
├── ENTREGA_EXPLICACION.md
├── docs/
│   └── arquitectura.md
├── data/
└── chroma_db/
```

## 1. Descomprimir el proyecto
Descomprime el ZIP en una carpeta, por ejemplo:

```bash
C:\Users\TuUsuario\Desktop\rag_noticias_ia
```

## 2. Abrir terminal en la carpeta del proyecto
Debes situarte en la carpeta donde están `app.py`, `ingest.py` y `requirements.txt`.

## 3. Crear entorno virtual

### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS
```bash
python -m venv venv
source venv/bin/activate
```

## 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

## 5. Configurar variables de entorno
Copia `.env.example` a `.env` y añade tu clave:

```bash
OPENAI_API_KEY=tu_clave_real
```

## 6. Ejecutar la ingesta inicial

```bash
python ingest.py
```

Esto descargará noticias desde RSS, limpiará el contenido, lo dividirá en chunks, generará embeddings y lo guardará en `Chroma`.

## 7. Probar una consulta rápida por terminal

```bash
python query_cli.py "¿Qué noticias recientes hay sobre OpenAI?"
```

## 8. Ejecutar la interfaz web

```bash
streamlit run app.py
```

Si no funciona, prueba:

```bash
python -m streamlit run app.py
```

## Notas importantes
- La **primera ejecución** puede tardar porque el modelo de embeddings se descarga en local.
- Necesitas **internet** para descargar RSS y para usar el modelo LLM vía API.
- Si no ejecutas antes `python ingest.py`, el sistema no tendrá contexto que recuperar.
- `chroma_db/` guarda la base vectorial local persistente.

## Flujo del sistema
1. Se descargan noticias recientes de IA desde RSS.
2. Se limpian y fragmentan en chunks.
3. Se generan embeddings con `BAAI/bge-m3`.
4. Se almacenan vectores y metadatos en `Chroma`.
5. La consulta del usuario también se transforma a embedding.
6. Se recuperan los chunks más relevantes.
7. Se construye un prompt con ese contexto.
8. `gpt-4.1-mini` genera la respuesta final.

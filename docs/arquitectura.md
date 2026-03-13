# Diagrama de arquitectura

```mermaid
flowchart TD
    A[Fuentes RSS / APIs de noticias IA] --> B[Pipeline de ingesta]
    B --> C[Limpieza y normalización]
    C --> D[Chunking + metadatos]
    D --> E[Embeddings con BAAI/bge-m3]
    E --> F[(Chroma Vector DB)]

    U[Usuario] --> Q[Pregunta]
    Q --> QE[Embedding de la consulta]
    QE --> F
    F --> R[Top-K chunks relevantes]
    R --> P[Construcción del prompt]
    P --> L[GPT-4.1 mini]
    L --> O[Respuesta final + fuentes]
```

## Componentes(LO PUEDES VER ENM MERMEID BIEN O EN LA FOTO png)
- **Fuentes RSS / APIs**: aportan noticias nuevas.
- **Pipeline de ingesta**: descarga artículos y normaliza campos.
- **Limpieza y normalización**: elimina HTML y ruido.
- **Chunking + metadatos**: divide el contenido para retrieval preciso.
- **Embeddings**: transforma chunks en vectores.
- **Chroma**: almacena vectores, documentos y metadatos.
- **Retrieval**: recupera los fragmentos más relevantes.
- **LLM**: genera la respuesta final usando el contexto recuperado.

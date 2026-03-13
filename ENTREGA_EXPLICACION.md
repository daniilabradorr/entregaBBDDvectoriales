# Entrega final - Diseño de un sistema RAG con información actualizada

## Tema elegido
Sistema RAG para responder preguntas sobre noticias recientes de Inteligencia Artificial.

---

## 1. Selección y justificación del modelo de embedding

El modelo elegido es **BAAI/bge-m3**.

### Justificación
- Es un modelo **multilingüe**, adecuado para un sistema donde las consultas del usuario estarán en español, pero las noticias pueden proceder de fuentes en inglés o en varios idiomas.
- Está orientado a tareas de **recuperación de información** y búsqueda semántica, que es justamente la base del componente de retrieval en un sistema RAG.
- Soporta textos relativamente largos, por lo que resulta útil en noticias, resúmenes extensos y chunks con contexto suficiente.
- Tiene muy buen equilibrio entre **calidad de recuperación**, flexibilidad y facilidad de integración en Python.
- Sobre todo lo elegí por su facilidad la verdad.

### ¿Haría fine-tuning?
Inicialmente **no**.

Para una primera versión para la entrega y funcional del sistema, usaría el modelo base sin ajuste fino, porque ya ofrece buenas prestaciones para recuperación semántica multilingüe.

Sí consideraría un fine-tuning en una fase "superior", usando:
- pares **pregunta → noticia relevante**,
- pares **consulta → chunk correcto**,
- ejemplos específicos del dominio de noticias de IA.

### Objetivo del fine-tuning futuro
- Mejorar la precisión de recuperación para vocabulario técnico propio de IA.
- Reducir falsos positivos entre noticias similares.
- Ajustar mejor la recuperación a preguntas muy concretas sobre lanzamientos, benchmarks, modelos y empresas.

---

## 2. Diseño y justificación de la base de datos vectorial

La base de datos vectorial elegida es **Chroma**.

### Justificación
Se elige Chroma porque:
- es fácil de configurar en local,
- tiene una integración sencilla con Python,
- permite almacenar embeddings, documentos y metadatos,
- facilita operaciones de inserción, consulta, actualización y borrado,
- es suficiente para un **MVP académico funcional** sin añadir complejidad de infraestructura.

### ¿Por qué Chroma y no Qdrant?
Qdrant también es una muy buena elección y además he aprendido a usarlo en clase, sobre todo en un entorno más profesional o de mayor escala.

Sin embargo, para esta entrega final prefiero Chroma porque:
- acelera el desarrollo,
- reduce el esfuerzo de despliegue,
- permite concentrarse en la lógica RAG y en la actualización del conocimiento,
- es más que suficiente para un volumen moderado de noticias (para lo que necesito para la entrega me vale).

### Tipo de índice de búsqueda
Inicialmente usaría un enfoque de **búsqueda exacta o brute-force**, siempre que el volumen de datos siga siendo pequeño o moderado.

### Justificación del índice inicial
- simplifica la implementación,
- facilita la validación del sistema,
- evita errores de configuración prematuros,
- da una recuperación muy fiable en colecciones no demasiado grandes.

### ¿Cambiaría el índice en el futuro?
Sí.

Si el sistema creciera mucho en volumen, pasaría a un índice **aproximado** para reducir latencia y mejorar escalabilidad.
También digo, si creciera mucho usaría al final de cuentas Qdrant como BBDD vectorial.

### Organización de los datos en la base vectorial
Cada artículo se dividirá en **chunks**. Cada chunk tendrá:
- `article_id`
- `chunk_index`
- `title`
- `url`
- `source`
- `published_at`
- `ingested_at`
- `content_hash`
- `is_active`

Esta estructura permite:
- buscar por similitud semántica,
- filtrar por metadatos,
- actualizar un artículo sin duplicar contenido,
- eliminar o invalidar chunks obsoletos.

---

## 3. Estrategia para mantener la información actualizada

### Adquisición y procesado de nuevas fuentes
La información se adquirirá mediante **fuentes RSS** y, en una versión futura, también mediante APIs o scraping controlado.

El pipeline será:
1. descargar nuevas noticias,
2. limpiar HTML y ruido,
3. normalizar campos,
4. generar chunks,
5. calcular embeddings,
6. insertar o actualizar en la base vectorial.

### Frecuencia de actualización
Para el prototipo, la actualización puede hacerse:
- manualmente desde la aplicación,
- o de forma programada cada pocas horas.

En producción, una frecuencia razonable sería cada **1 a 6 horas**, dependiendo del dinamismo de las fuentes.

### Generación de embeddings para nueva información
Cada vez que lleguen artículos nuevos o actualizados:
- se recalculan sus chunks,
- se generan embeddings con `BAAI/bge-m3`,
- se insertan con identificadores estables.

### Integración de nuevos embeddings
- Si el artículo es nuevo: **add/upsert**.
- Si el artículo ya existe y cambia: se borran sus chunks previos y se vuelven a insertar.
- Si el contenido queda obsoleto tras cierto tiempo: se elimina o se desactiva.

### Cómo evitar duplicación y obsolescencia
Se aplican varias medidas:
- uso de un `article_id` estable derivado de la URL,
- uso de `content_hash` para detectar cambios,
- borrado de chunks anteriores al actualizar un artículo,
- limpieza de registros antiguos mediante una política de retención,
- metadato `is_active` para controlar qué contenido entra en retrieval.

---

## 4. Integración con el modelo de lenguaje grande (LLM)

El LLM elegido es **GPT-4.1 mini**.

### Justificación
- Buen equilibrio entre calidad, coste y latencia.
- Muy adecuado para seguir instrucciones.
- Buen comportamiento usando contexto recuperado.
- Muy apropiado para un prototipo RAG que necesita responder con claridad y sin excesiva complejidad operativa.

### Flujo completo del sistema RAG
1. El usuario formula una pregunta.
2. La pregunta se convierte en embedding con `BAAI/bge-m3`.
3. Se consulta Chroma para recuperar los chunks más relevantes.
4. Se filtra y ordena el contexto.
5. Se construye un prompt con la pregunta y el contexto recuperado.
6. El LLM genera la respuesta final usando solo la evidencia recuperada.
7. Se muestran también las fuentes utilizadas.

### Cómo optimizar la calidad del contexto recuperado
- usar chunking razonable,
- limitar el top-k a los fragmentos más relevantes,
- almacenar metadatos ricos,
- filtrar por actualidad,
- eliminar duplicados,
- usar prompts que obliguen al modelo a responder solo con evidencia,
- en una mejora futura, añadir reranking.

---

## 5. Arquitectura del sistema

### Descripción general
El sistema tendrá estos componentes:
- Fuentes de noticias (RSS/APIs)
- Pipeline de ingesta
- Módulo de limpieza y chunking
- Modelo de embeddings `BAAI/bge-m3`
- Base de datos vectorial `Chroma`
- Módulo de retrieval
- LLM `GPT-4.1 mini`
- Interfaz de usuario con Streamlit

### Diagrama textual
```text
Fuentes RSS / API
        ↓
Ingesta y normalización
        ↓
Limpieza + chunking + metadatos
        ↓
Embeddings con BAAI/bge-m3
        ↓
Base vectorial Chroma
        ↓
Pregunta del usuario
        ↓
Embedding de la consulta
        ↓
Búsqueda top-k
        ↓
Contexto recuperado
        ↓
GPT-4.1 mini
        ↓
Respuesta final con fuentes
```

---

## 6. Conclusión

La solución propuesta es viable, clara y adecuada para un sistema RAG sobre información dinámica.

Se ha elegido:
- **BAAI/bge-m3** como modelo de embeddings,
- **Chroma** como base de datos vectorial,
- **GPT-4.1 mini** como modelo generador,
- una estrategia de actualización basada en RSS, chunking, embeddings nuevos y upserts con control de duplicación.

Esta arquitectura permite construir un producto funcional, justificar cada decisión técnica y demostrar comprensión real de embeddings, bases vectoriales, retrieval y generación aumentada.

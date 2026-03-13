from __future__ import annotations

import streamlit as st

from rag_pipeline import collection_stats, generate_answer, ingest_latest_news, search_chunks

st.set_page_config(page_title='RAG Noticias IA', page_icon='🧠', layout='wide')
st.title('🧠 RAG de noticias recientes de IA')
st.write('Pregunta por noticias recientes de inteligencia artificial usando una base vectorial local con Chroma.')

with st.sidebar:
    st.header('Acciones')
    if st.button('Actualizar base vectorial'):
        with st.spinner('Descargando noticias y generando embeddings...'):
            result = ingest_latest_news()
        st.success(f"Actualización completada. Artículos: {result['articles']} | Chunks: {result['chunks']}")

    stats = collection_stats()
    st.caption(f"Colección: {stats['collection_name']}")
    st.caption(f"Registros: {stats['count']}")
    st.caption(f"Embeddings: {stats['embedding_model']}")
    st.caption(f"LLM: {stats['llm_model']}")

question = st.text_input('Escribe tu pregunta', placeholder='Ejemplo: ¿Qué noticias recientes hay sobre OpenAI?')

if st.button('Consultar') and question.strip():
    with st.spinner('Recuperando contexto y generando respuesta...'):
        raw_hits = search_chunks(question)
        result = generate_answer(question, raw_hits)

    st.subheader('Respuesta')
    st.write(result['answer'])

    st.subheader('Fuentes recuperadas')
    for idx, src in enumerate(result.get('sources', []), start=1):
        st.markdown(
            f"**[{idx}] {src['title']}**  \n"
            f"Fuente: {src['source']}  \n"
            f"Fecha: {src['published_at']}  \n"
            f"Score aprox.: {src['score']}  \n"
            f"URL: {src['url']}"
        )

    with st.expander('Ver contexto recuperado'):
        for idx, hit in enumerate(raw_hits, start=1):
            st.markdown(f"**Fragmento {idx}**")
            st.write(hit['document'])
            st.caption(hit['metadata'])

from __future__ import annotations

import hashlib
import html
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from typing import Any
from urllib.parse import urlparse

import chromadb
import feedparser
from bs4 import BeautifulSoup
from openai import OpenAI
from sentence_transformers import SentenceTransformer

from config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    LLM_MODEL,
    MAX_ARTICLES_PER_FEED,
    OPENAI_API_KEY,
    RSS_FEEDS,
    TOP_K,
)


@dataclass
class Article:
    article_id: str
    title: str
    url: str
    source: str
    published_at: str
    summary: str
    full_text: str
    content_hash: str


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@lru_cache(maxsize=1)
def get_embedder() -> SentenceTransformer:
    return SentenceTransformer(EMBEDDING_MODEL)


@lru_cache(maxsize=1)
def get_chroma_client() -> chromadb.PersistentClient:
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_DIR))


@lru_cache(maxsize=1)
def get_collection() -> Any:
    client = get_chroma_client()
    return client.get_or_create_collection(name=COLLECTION_NAME, metadata={'hnsw:space': 'cosine'})


@lru_cache(maxsize=1)
def get_openai_client() -> OpenAI:
    if not OPENAI_API_KEY:
        raise RuntimeError('Falta OPENAI_API_KEY en el archivo .env')
    return OpenAI(api_key=OPENAI_API_KEY)


def clean_html(raw_html: str) -> str:
    if not raw_html:
        return ''
    text = BeautifulSoup(raw_html, 'html.parser').get_text(' ', strip=True)
    text = html.unescape(text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def build_article_id(url: str) -> str:
    return hashlib.sha256(url.encode('utf-8')).hexdigest()[:24]


def build_content_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:24]


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    clean = f'{parsed.scheme}://{parsed.netloc}{parsed.path}'
    return clean.rstrip('/')


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    text = re.sub(r'\s+', ' ', text).strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end]
        if end < len(text):
            last_period = max(chunk.rfind('. '), chunk.rfind('! '), chunk.rfind('? '))
            if last_period > int(chunk_size * 0.6):
                end = start + last_period + 1
                chunk = text[start:end].strip()
        chunks.append(chunk.strip())
        if end >= len(text):
            break
        start = max(0, end - overlap)
    return [c for c in chunks if c]


def parse_published(entry: Any) -> str:
    if getattr(entry, 'published_parsed', None):
        dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        return dt.isoformat()
    return now_iso()


def fetch_rss_articles(feeds: list[str] | None = None, per_feed: int = MAX_ARTICLES_PER_FEED) -> list[Article]:
    feeds = feeds or RSS_FEEDS
    seen_urls: set[str] = set()
    articles: list[Article] = []

    for feed_url in feeds:
        parsed = feedparser.parse(feed_url)
        for entry in parsed.entries[:per_feed]:
            raw_url = getattr(entry, 'link', '')
            if not raw_url:
                continue
            url = normalize_url(raw_url)
            if url in seen_urls:
                continue
            seen_urls.add(url)

            title = clean_html(getattr(entry, 'title', 'Sin título'))
            summary = clean_html(getattr(entry, 'summary', ''))
            source = clean_html(getattr(getattr(entry, 'source', None), 'title', 'RSS')) or 'RSS'
            published_at = parse_published(entry)
            full_text = f'{title}. {summary}'.strip()
            content_hash = build_content_hash(full_text)

            articles.append(
                Article(
                    article_id=build_article_id(url),
                    title=title,
                    url=url,
                    source=source,
                    published_at=published_at,
                    summary=summary,
                    full_text=full_text,
                    content_hash=content_hash,
                )
            )
    return articles


def embed_texts(texts: list[str]) -> list[list[float]]:
    model = get_embedder()
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return embeddings.tolist()


def delete_existing_article_chunks(article_id: str) -> None:
    collection = get_collection()
    existing = collection.get(where={'article_id': article_id}, include=[])
    ids = existing.get('ids', []) if existing else []
    if ids:
        collection.delete(ids=ids)


def upsert_articles(articles: list[Article]) -> dict[str, int]:
    collection = get_collection()
    total_articles = 0
    total_chunks = 0

    for article in articles:
        if not article.full_text.strip():
            continue

        delete_existing_article_chunks(article.article_id)

        chunks = chunk_text(article.full_text)
        if not chunks:
            continue
        embeddings = embed_texts(chunks)
        ingested_at = now_iso()

        ids: list[str] = []
        metadatas: list[dict[str, Any]] = []
        documents: list[str] = []
        for idx, chunk in enumerate(chunks):
            ids.append(f'{article.article_id}::{idx}')
            documents.append(chunk)
            metadatas.append(
                {
                    'article_id': article.article_id,
                    'chunk_index': idx,
                    'title': article.title[:500],
                    'url': article.url[:500],
                    'source': article.source[:200],
                    'published_at': article.published_at,
                    'ingested_at': ingested_at,
                    'content_hash': article.content_hash,
                    'is_active': 'true',
                }
            )

        collection.upsert(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
        total_articles += 1
        total_chunks += len(chunks)

    return {'articles': total_articles, 'chunks': total_chunks}


def ingest_latest_news() -> dict[str, int]:
    articles = fetch_rss_articles()
    return upsert_articles(articles)


def search_chunks(question: str, top_k: int = TOP_K) -> list[dict[str, Any]]:
    question = question.strip()
    if not question:
        return []

    collection = get_collection()
    embedding = embed_texts([question])[0]
    results = collection.query(
        query_embeddings=[embedding],
        n_results=top_k,
        where={'is_active': 'true'},
        include=['documents', 'metadatas', 'distances'],
    )

    docs = results.get('documents', [[]])[0]
    metas = results.get('metadatas', [[]])[0]
    distances = results.get('distances', [[]])[0]

    payload: list[dict[str, Any]] = []
    for doc, meta, distance in zip(docs, metas, distances):
        score = round(1 - float(distance), 4) if distance is not None else None
        payload.append({'document': doc, 'metadata': meta, 'score': score})
    return payload


def build_context(results: list[dict[str, Any]]) -> str:
    blocks: list[str] = []
    for idx, item in enumerate(results, start=1):
        meta = item['metadata']
        blocks.append(
            (
                f'[{idx}] Título: {meta.get("title", "")}'
                f'\nFuente: {meta.get("source", "")}'
                f'\nFecha: {meta.get("published_at", "")}'
                f'\nURL: {meta.get("url", "")}'
                f'\nContenido: {item["document"]}'
            )
        )
    return '\n\n'.join(blocks)


def generate_answer(question: str, search_results: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    search_results = search_results or search_chunks(question)
    if not search_results:
        return {
            'answer': 'No encontré contexto suficiente en la base vectorial. Ejecuta antes la ingesta con python ingest.py.',
            'sources': [],
        }

    context = build_context(search_results)
    client = get_openai_client()
    instructions = (
        'Eres un asistente RAG académico. Responde en español de forma clara y breve. '
        'Usa únicamente la información del contexto recuperado. '
        'Si la evidencia es insuficiente, dilo explícitamente. '
        'Cita las fuentes al final con el formato [n] título - URL.'
    )
    prompt = (
        f'Pregunta del usuario: {question}\n\n'
        f'Contexto recuperado:\n{context}\n\n'
        'Redacta una respuesta basada solo en ese contexto.'
    )
    response = client.responses.create(
        model=LLM_MODEL,
        instructions=instructions,
        input=prompt,
    )
    answer_text = getattr(response, 'output_text', '').strip()
    sources = [
        {
            'title': item['metadata'].get('title', ''),
            'url': item['metadata'].get('url', ''),
            'source': item['metadata'].get('source', ''),
            'published_at': item['metadata'].get('published_at', ''),
            'score': item.get('score'),
        }
        for item in search_results
    ]
    return {'answer': answer_text, 'sources': sources, 'raw_context': context}


def collection_stats() -> dict[str, Any]:
    collection = get_collection()
    count = collection.count()
    return {
        'collection_name': COLLECTION_NAME,
        'count': count,
        'embedding_model': EMBEDDING_MODEL,
        'llm_model': LLM_MODEL,
    }

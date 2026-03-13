from __future__ import annotations

from rag_pipeline import ingest_latest_news, collection_stats


if __name__ == '__main__':
    result = ingest_latest_news()
    stats = collection_stats()
    print('Ingesta completada.')
    print(f"Artículos procesados: {result['articles']}")
    print(f"Chunks insertados: {result['chunks']}")
    print(f"Registros en colección: {stats['count']}")

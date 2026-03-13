from __future__ import annotations

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')

APP_TITLE = 'RAG Noticias IA'
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'BAAI/bge-m3')
LLM_MODEL = os.getenv('LLM_MODEL', 'gpt-4.1-mini')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')

CHROMA_DIR = BASE_DIR / 'chroma_db'
COLLECTION_NAME = os.getenv('COLLECTION_NAME', 'ai_news_chunks')
TOP_K = int(os.getenv('TOP_K', '4'))
CHUNK_SIZE = int(os.getenv('CHUNK_SIZE', '900'))
CHUNK_OVERLAP = int(os.getenv('CHUNK_OVERLAP', '150'))
MAX_ARTICLES_PER_FEED = int(os.getenv('MAX_ARTICLES_PER_FEED', '15'))

RSS_FEEDS = [
    'https://news.google.com/rss/search?q=artificial+intelligence&hl=en-US&gl=US&ceid=US:en',
    'https://news.google.com/rss/search?q=inteligencia+artificial&hl=es-419&gl=ES&ceid=ES:es-419',
    'https://news.google.com/rss/search?q=OpenAI+OR+Anthropic+OR+Google+DeepMind&hl=en-US&gl=US&ceid=US:en',
]

import asyncio
import logging
from functools import lru_cache

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.utility import Helperclass

logger = logging.getLogger(__name__)

text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)


@lru_cache(maxsize=1)
def get_embedding_model():
    """Construct the embedding client only when it is first needed."""
    return Helperclass().gemini_client()


def split_docs(documents):
    return text_splitter.split_documents(documents)


def embed_single_chunk(chunk):
    try:
        return get_embedding_model().embed_query(chunk.page_content)
    except Exception:
        logger.exception("Embedding failed")
        return None


async def embed_documents_parallel(chunks: list) -> list:
    return await asyncio.gather(*(asyncio.to_thread(embed_single_chunk, chunk) for chunk in chunks))

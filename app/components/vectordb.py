import os
from functools import lru_cache
from pathlib import Path
from typing import List

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

from app.utility import Helperclass

DB_PATH = Path(os.getenv("VECTOR_DB_PATH", "local_db"))
ALLOW_DANGEROUS_DESERIALIZATION = (
    os.getenv("ALLOW_FAISS_PICKLE_DESERIALIZATION", "false").lower() == "true"
)


@lru_cache(maxsize=1)
def get_embedding_model():
    """Construct the embedding client only when vector search is used."""
    return Helperclass().gemini_client()


def build_vector_db(chunks: List[Document]) -> FAISS:
    vstore = FAISS.from_documents(chunks, get_embedding_model())
    vstore.save_local(str(DB_PATH))
    load_vector_db.cache_clear()
    return vstore


@lru_cache(maxsize=1)
def load_vector_db() -> FAISS:
    if not DB_PATH.is_dir():
        raise FileNotFoundError("Vector DB directory not found.")
    # FAISS stores metadata in a pickle file. Only load an index produced by this app.
    return FAISS.load_local(
        str(DB_PATH),
        get_embedding_model(),
        allow_dangerous_deserialization=ALLOW_DANGEROUS_DESERIALIZATION,
    )


def search_vector_db(query: str, k: int = 3) -> List[Document]:
    return load_vector_db().similarity_search(query, k=k)

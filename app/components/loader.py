import asyncio
import logging
from pathlib import Path
from typing import List

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
)
from langchain_core.documents import Document

logger = logging.getLogger(__name__)

SUPPORTED_TYPES = {
    ".pdf": PyPDFLoader,
    ".txt": TextLoader,
    ".md": UnstructuredMarkdownLoader,
}


def get_loader(file_path: str):
    ext = Path(file_path).suffix.lower()
    loader_cls = SUPPORTED_TYPES.get(ext)
    return loader_cls(file_path) if loader_cls else None


async def load_file(file_path: str) -> List[Document]:
    loader = get_loader(file_path)
    if not loader:
        logger.warning("Unsupported file type for: %s", file_path)
        return []

    return await asyncio.to_thread(loader.load)


async def load_documents_parallel(source_dir: str) -> List[Document]:
    source_path = Path(source_dir)
    if not source_path.is_dir():
        raise FileNotFoundError(f"Directory '{source_dir}' does not exist.")

    all_files = [
        str(path)
        for path in source_path.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_TYPES
    ]

    logger.info("Found %s files to load.", len(all_files))
    results = await asyncio.gather(*(load_file(file_path) for file_path in all_files))

    docs = [doc for result in results for doc in result]
    logger.info("Loaded %s documents from %s", len(docs), source_dir)
    return docs

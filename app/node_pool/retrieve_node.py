from typing import Any, Dict

from app.components.vectordb import search_vector_db


def retriever_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("question")
    if not query:
        raise ValueError("Missing 'question' in state for retrieval.")

    state["retrieved_docs"] = [doc.page_content for doc in search_vector_db(query)]
    return state

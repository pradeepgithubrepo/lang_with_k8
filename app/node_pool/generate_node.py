from functools import lru_cache
from typing import Any, Dict

from langchain_core.messages import HumanMessage

from app.utility import Helperclass


@lru_cache(maxsize=1)
def get_llm():
    """Construct the chat client only when answer generation is used."""
    return Helperclass().openai_client()


def generate_node(state: Dict[str, Any]) -> Dict[str, Any]:
    question = state.get("question")
    retrieved_docs = state.get("retrieved_docs", [])

    context = "\n\n".join(retrieved_docs)
    prompt = f"""
    Answer the user's question based only on the context below.

    Context:
    \"\"\"
    {context}
    \"\"\"

    Question: {question}
    """

    response = get_llm().invoke([HumanMessage(content=prompt)])
    state["final_answer"] = response.content.strip()
    return state

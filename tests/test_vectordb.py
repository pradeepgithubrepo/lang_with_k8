from unittest.mock import Mock

from app.components import vectordb


def test_search_reuses_cached_vector_store(monkeypatch, tmp_path):
    store = Mock()
    store.similarity_search.side_effect = [["first"], ["second"]]
    load_local = Mock(return_value=store)
    monkeypatch.setattr(vectordb, "DB_PATH", tmp_path)
    monkeypatch.setattr(vectordb, "ALLOW_DANGEROUS_DESERIALIZATION", True)
    monkeypatch.setattr(vectordb, "get_embedding_model", Mock(return_value="embedding-model"))
    monkeypatch.setattr(vectordb.FAISS, "load_local", load_local)
    vectordb.load_vector_db.cache_clear()

    assert vectordb.search_vector_db("one") == ["first"]
    assert vectordb.search_vector_db("two") == ["second"]

    load_local.assert_called_once_with(
        str(tmp_path),
        "embedding-model",
        allow_dangerous_deserialization=True,
    )

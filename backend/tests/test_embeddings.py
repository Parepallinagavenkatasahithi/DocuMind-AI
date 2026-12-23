from app.retrieval.embeddings.provider import MockEmbeddingProvider
from app.retrieval.vector_store import cosine_similarity


def test_mock_embedding_preserves_lexical_similarity():
    provider = MockEmbeddingProvider(dimension=128)
    q = provider.embed_text("annual leave policy")
    related = provider.embed_text("paid annual leave entitlement policy")
    unrelated = provider.embed_text("kubernetes container orchestration metrics")

    assert len(q) == 128
    assert cosine_similarity(q, related) > cosine_similarity(q, unrelated)
    assert provider.embed_batch(["a", "b"])[0] == provider.embed_text("a")

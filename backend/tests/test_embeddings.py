from app.retrieval.embeddings.provider import MockEmbeddingProvider


def test_mock_embedding_provider():
    provider = MockEmbeddingProvider(dimension=128)
    vec1 = provider.embed_text("Hello World")
    vec2 = provider.embed_text("Hello World")
    vec3 = provider.embed_text("Different Text")

    assert len(vec1) == 128
    assert vec1 == vec2  # Deterministic
    assert vec1 != vec3

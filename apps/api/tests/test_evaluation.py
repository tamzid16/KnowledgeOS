from app.services.evaluation import answer_groundedness, retrieval_relevance


def test_retrieval_relevance_rewards_query_overlap():
    high = retrieval_relevance("vector retrieval evaluation", ["vector retrieval evaluation compares relevant chunks"])
    low = retrieval_relevance("vector retrieval evaluation", ["authentication cookies and file uploads"])
    assert high > low


def test_groundedness_is_bounded():
    score = answer_groundedness("Retrieval uses vector embeddings and metadata.", ["Vector embeddings support retrieval with metadata filters."])
    assert 0 <= score <= 1
    assert score > 0.4

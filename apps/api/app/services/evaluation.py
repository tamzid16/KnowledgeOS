import re


def token_set(text: str) -> set[str]:
    return {t.lower() for t in re.findall(r"[A-Za-z0-9_-]{3,}", text)}


def retrieval_relevance(query: str, contexts: list[str]) -> float:
    query_terms = token_set(query)
    if not query_terms or not contexts:
        return 0.0
    scores = [len(query_terms & token_set(c)) / len(query_terms) for c in contexts]
    return round(min(1.0, sum(scores[:5]) / max(1, min(len(scores), 5))), 4)


def answer_groundedness(answer: str, contexts: list[str]) -> float:
    answer_terms = token_set(answer)
    if not answer_terms or not contexts:
        return 0.0
    context_terms = token_set(" ".join(contexts))
    meaningful = {term for term in answer_terms if len(term) >= 4}
    if not meaningful:
        return 0.0
    return round(min(1.0, len(meaningful & context_terms) / len(meaningful)), 4)

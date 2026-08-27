import json
import re
from collections.abc import AsyncIterator

import httpx

from app.config import get_settings

settings = get_settings()


def _extractive_answer(query: str, contexts: list[str]) -> str:
    terms = {w.lower() for w in re.findall(r"[A-Za-z0-9_-]{3,}", query)}
    sentences: list[tuple[int, int, str]] = []
    for source_index, context in enumerate(contexts, start=1):
        for sentence in re.split(r"(?<=[.!?])\s+", context):
            sentence = sentence.strip()
            if len(sentence) < 25:
                continue
            words = {w.lower() for w in re.findall(r"[A-Za-z0-9_-]{3,}", sentence)}
            score = len(terms & words)
            sentences.append((score, source_index, sentence))
    ranked = sorted(sentences, key=lambda x: (x[0], len(x[2])), reverse=True)[:5]
    if not ranked:
        return "I could not find enough evidence in this collection to answer that question."
    return "Based on the retrieved sources:\n\n" + "\n\n".join(f"{sentence} [{source}]" for _, source, sentence in ranked)


async def rewrite_query(query: str, recent_user_messages: list[str]) -> str:
    if not recent_user_messages:
        return query.strip()
    pronouns = {"it", "this", "that", "they", "them", "those", "these", "he", "she"}
    words = set(re.findall(r"\b\w+\b", query.lower()))
    if words & pronouns and len(query.split()) < 18:
        context = recent_user_messages[-1][:300]
        return f"{context} — follow-up: {query.strip()}"
    return query.strip()


async def stream_grounded_answer(query: str, context_block: str, contexts: list[str]) -> AsyncIterator[str]:
    if not contexts:
        yield "I could not find enough evidence in this collection to answer that question."
        return
    prompt = (
        "You are KnowledgeOS, a retrieval-grounded assistant. Answer only from the supplied context. "
        "If evidence is insufficient, say so. Cite supported claims inline using the supplied source numbers like [1] or [2]. Do not cite sources that do not support the claim. "
        "Prefer concise, direct answers and preserve technical details.\n\n"
        f"QUESTION:\n{query}\n\nCONTEXT:\n{context_block}\n\nANSWER:"
    )
    if settings.ollama_enabled:
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            async with client.stream(
                "POST",
                f"{settings.ollama_base_url.rstrip('/')}/api/generate",
                json={"model": settings.ollama_model, "prompt": prompt, "stream": True},
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    payload = json.loads(line)
                    token = payload.get("response", "")
                    if token:
                        yield token
        return

    if settings.external_llm_base_url and settings.external_llm_api_key and settings.external_llm_model:
        headers = {"Authorization": f"Bearer {settings.external_llm_api_key}"}
        body = {
            "model": settings.external_llm_model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        async with httpx.AsyncClient(timeout=settings.llm_timeout_seconds) as client:
            response = await client.post(
                f"{settings.external_llm_base_url.rstrip('/')}/chat/completions",
                headers=headers,
                json=body,
            )
            response.raise_for_status()
            text = response.json()["choices"][0]["message"]["content"]
        for part in re.findall(r"\S+\s*", text):
            yield part
        return

    text = _extractive_answer(query, contexts)
    for part in re.findall(r"\S+\s*", text):
        yield part

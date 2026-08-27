# Retrieval-Augmented Generation Notes

Retrieval-augmented generation (RAG) separates knowledge access from answer generation. A retrieval system identifies relevant evidence from an external corpus and a generator produces an answer conditioned on that evidence.

## Retrieval pipeline

A practical pipeline parses source documents, splits them into coherent chunks, computes vector embeddings, stores those vectors with metadata, retrieves candidates by similarity, optionally combines lexical and semantic ranks, and reranks a smaller candidate set.

## Common failure modes

RAG can fail before generation. Poor chunk boundaries may separate a claim from its qualifiers. Embedding retrieval can miss exact terminology. Lexical retrieval can miss paraphrases. A corpus may be stale, incomplete, duplicated, or internally contradictory. Reranking helps prioritize candidates but cannot recover evidence that was never retrieved.

Generation introduces additional risk. A model can ignore retrieved evidence, over-generalize from a weak passage, combine incompatible sources, or state an unsupported claim confidently. Source citations and groundedness checks make these failures easier to inspect but do not guarantee factual correctness.

## Evaluation

Useful evaluation separates retrieval quality from generation quality. Retrieval relevance asks whether the selected passages match the question. Groundedness asks whether answer claims are supported by retrieved context. Latency and retrieved chunk count measure operational behavior. Human review remains important for high-stakes use cases.

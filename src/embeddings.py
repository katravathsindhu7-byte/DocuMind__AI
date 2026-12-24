
import faiss
import numpy as np
from functools import lru_cache
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"
MIN_SIMILARITY = 0.25


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(MODEL_NAME)


def create_vector_store(chunks):
    if not chunks:
        raise ValueError("No text chunks available for indexing.")

    model = get_embedding_model()

    texts = [
        str(chunk.get("text", "")).strip()
        for chunk in chunks
    ]

    valid = [
        (text, chunk)
        for text, chunk in zip(texts, chunks)
        if text
    ]

    if not valid:
        raise ValueError("No readable text found in chunks.")

    clean_texts = [item[0] for item in valid]
    clean_chunks = [item[1] for item in valid]

    embeddings = model.encode(
        clean_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return index, clean_chunks


def search_chunks(query, index, chunks, top_k=8):
    if not query or not query.strip():
        return []

    if index is None or not chunks:
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    search_count = min(max(top_k * 3, 12), len(chunks))

    scores, indices = index.search(
        query_embedding,
        search_count
    )

    results = []
    page_counts = {}

    for score, idx in zip(scores[0], indices[0]):
        if idx < 0 or idx >= len(chunks):
            continue

        similarity = float(score)

        if similarity < MIN_SIMILARITY:
            continue

        chunk = dict(chunks[idx])

        document = chunk.get("document", "Uploaded PDF")
        page = chunk.get("page", "Unknown")

        page_key = (document, page)

        # Allow at most two chunks from the same page.
        if page_counts.get(page_key, 0) >= 2:
            continue

        page_counts[page_key] = page_counts.get(page_key, 0) + 1

        chunk["similarity_score"] = round(similarity, 4)
        results.append(chunk)

        if len(results) >= top_k:
            break

    return results

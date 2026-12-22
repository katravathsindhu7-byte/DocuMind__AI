
from sentence_transformers import SentenceTransformer
import faiss


# LOAD EMBEDDING MODEL
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


# CREATE VECTOR DATABASE
def create_vector_store(chunks):

    if not chunks:
        raise ValueError("No text chunks available.")

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return index, chunks


# SEARCH RELEVANT CHUNKS
def search_chunks(query, index, chunks, top_k=16):

    if index is None or not chunks:
        return []

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = index.search(
        query_embedding,
        len(chunks)
    )

    candidates = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        result = dict(chunks[idx])
        result["similarity_score"] = float(score)
        candidates.append(result)

    query_lower = query.lower()

    comparison_terms = [
        "compare", "comparison", "across documents",
        "between documents", "all documents",
        "each document"
    ]

    comprehensive_terms = [
        "all", "every", "complete", "entire",
        "list all", "summarize all"
    ]

    is_comparison = any(
        term in query_lower for term in comparison_terms
    )

    is_comprehensive = any(
        term in query_lower for term in comprehensive_terms
    )

    # DOCUMENT-WIDE RETRIEVAL FOR COMPREHENSIVE QUESTIONS
    if is_comprehensive or is_comparison:

        per_document = {}

        for candidate in candidates:

            document = candidate.get(
                "document", "Uploaded PDF"
            )

            per_document.setdefault(document, []).append(candidate)

        selected = []
        max_per_document = 5 if is_comprehensive else 3

        for rank in range(max_per_document):

            for document_chunks in per_document.values():

                if rank < len(document_chunks):
                    selected.append(document_chunks[rank])

                if len(selected) >= top_k:
                    return selected

        return selected

    return candidates[:top_k]

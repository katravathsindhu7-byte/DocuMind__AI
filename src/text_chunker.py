
def create_chunks(pages, chunk_size=800, overlap=150):
    chunks = []

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size.")

    step = chunk_size - overlap

    for page in pages:
        text = page.get("text", "").strip()

        if not text:
            continue

        start = 0

        while start < len(text):
            end = min(start + chunk_size, len(text))

            # Try to end at a sentence or paragraph boundary
            if end < len(text):
                boundary = max(
                    text.rfind(".", start, end),
                    text.rfind("?", start, end),
                    text.rfind("!", start, end),
                    text.rfind("\n", start, end)
                )

                if boundary > start + int(chunk_size * 0.6):
                    end = boundary + 1

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "page": page.get("page", "Unknown"),
                    "document": page.get(
                        "document", "Uploaded PDF"
                    )
                })

            if end >= len(text):
                break

            start += step

    return chunks

import json
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from config import (
    DOCUMENT_DIR,
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


def split_text(text):

    text = " ".join(text.split())

    chunks = []
    start = 0

    while start < len(text):

        end = min(start + CHUNK_SIZE, len(text))

        if end < len(text):

            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(
            start + 1,
            end - CHUNK_OVERLAP
        )

    return chunks


def ingest():

    VECTOR_STORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    model = SentenceTransformer(
        EMBEDDING_MODEL,
        device="cpu"
    )

    documents = []

    for path in sorted(DOCUMENT_DIR.glob("*.txt")):

        text = path.read_text(encoding="utf-8")

        chunks = split_text(text)

        print(
            f"Loaded: {path.name} | "
            f"Chunks: {len(chunks)}"
        )

        for index, chunk in enumerate(chunks):

            documents.append({
                "chunk_id": f"{path.stem}_{index}",
                "source": path.name,
                "text": chunk
            })

    if not documents:
        raise ValueError("No documents found")

    texts = [
        doc["text"] for doc in documents
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.ascontiguousarray(
        embeddings,
        dtype=np.float32
    )

    dimension = embeddings.shape[1]

    # Inner product on normalized vectors
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    faiss.write_index(
        index,
        str(VECTOR_STORE_DIR / "documents.index")
    )

    with open(
        VECTOR_STORE_DIR / "metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            documents,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nINGESTION COMPLETE")
    print("Documents:", len(list(DOCUMENT_DIR.glob("*.txt"))))
    print("Total chunks:", len(documents))
    print("Embedding dimension:", dimension)
    print("Indexed vectors:", index.ntotal)


if __name__ == "__main__":
    ingest()

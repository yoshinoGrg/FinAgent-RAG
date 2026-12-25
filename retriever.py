import json
import sys

import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from config import (
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
    TOP_K
)


class RAGRetriever:

    def __init__(self):

        self.model = SentenceTransformer(
            EMBEDDING_MODEL,
            device="cpu"
        )

        self.index = faiss.read_index(
            str(VECTOR_STORE_DIR / "documents.index")
        )

        with open(
            VECTOR_STORE_DIR / "metadata.json",
            encoding="utf-8"
        ) as file:

            self.metadata = json.load(file)

        if self.index.ntotal != len(self.metadata):

            raise ValueError(
                "FAISS index and metadata mismatch"
            )

    def search(self, query, top_k=TOP_K):

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        )

        query_embedding = np.ascontiguousarray(
            query_embedding,
            dtype=np.float32
        )

        k = min(top_k, self.index.ntotal)

        if k <= 0:
            return []

        scores, indices = self.index.search(
            query_embedding, k
        )

        results = []

        for score, index in zip(
            scores[0], indices[0]
        ):

            if index < 0:
                continue

            document = self.metadata[int(index)]

            results.append({
                "chunk_id": document["chunk_id"],
                "source": document["source"],
                "text": document["text"],
                "similarity": round(float(score), 4)
            })

        return results


if __name__ == "__main__":

    retriever = RAGRetriever()

    query = " ".join(sys.argv[1:])

    if not query:
        query = "How long does a payment hold last?"

    results = retriever.search(query, top_k=3)

    print("\nQUERY:", query)

    print(json.dumps(
        results,
        indent=2,
        ensure_ascii=False
    ))

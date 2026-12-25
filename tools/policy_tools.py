from retriever import RAGRetriever

_retriever = None


def search_policy(query):

    global _retriever

    if not isinstance(query, str):
        raise ValueError("Query must be a string")

    query = query.strip()

    if not query or len(query) > 1000:
        raise ValueError("Invalid query length")

    if _retriever is None:

        _retriever = RAGRetriever()

    return _retriever.search(
        query,
        top_k=3
    )


POLICY_TOOL = {
    "type": "function",
    "function": {
        "name": "search_policy",
        "description": (
            "Search fictional financial policies "
            "for refunds, payment holds, disputes, "
            "fraud detection and verification."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": (
                        "Natural-language search query"
                    )
                }
            },
            "required": ["query"]
        }
    }
}


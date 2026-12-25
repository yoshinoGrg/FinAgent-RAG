from tools.safety_guard_v3 import check_safety
from tools.policy_grounding import grounded_policy_answer
from tools.record_formatter import format_record
import re
import json

from typing import TypedDict
from langgraph.graph import StateGraph, START, END

from agent import call_llm
from answer_generator import generate_answer

from tools.policy_tools import search_policy
from tools.transaction_tools import get_transaction

class AgentState(TypedDict, total=False):

    question: str
    transaction_ids: list[str]
    policy_required: bool
    policy_query: str
    sources: list[dict]
    tools_used: list[str]
    answer: str
    blocked: bool
# SAFETY
def safety_node(state):

    refusal = check_safety(state["question"])

    if refusal is not None:

        print("[SAFETY] Request blocked")

        return {
            "blocked": True,
            "answer": refusal,
            "sources": [],
            "tools_used": []
        }

    print("[SAFETY] Request allowed")

    return {
        "blocked": False,
        "sources": [],
        "tools_used": []
    }


def safety_router(state):

    if state["blocked"]:
        return "blocked"

    return "allowed"

# NODE 1: AI planning
def planner_node(state):

    question = state["question"]

    response = call_llm([
        {
            "role": "system",
            "content": (
                "Select the required information tools. "
                "Use get_transaction for transaction IDs. "
                "Use search_policy for policy questions. "
                "Select both when transaction handling "
                "and payment policies are requested."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ])

    transaction_ids = list(dict.fromkeys(
        re.findall(
            r"\bTX\d{3,8}\b",
            question.upper()
        )
    ))

    policy_required = False
    policy_query = question

    # Read the LLM's planned tool selections
    for call in response.get("tool_calls", []):

        function = call["function"]

        if function["name"] == "search_policy":

            policy_required = True

            arguments = function["arguments"]

            if isinstance(arguments, str):
                arguments = json.loads(arguments)

            query = arguments.get("query")

            if isinstance(query, str) and query.strip():
                policy_query = query

    # Deterministic fallback for mixed questions
    if transaction_ids and re.search(
        r"\b(how|when|why|handled|policy|release|eligible)\b",
        question,
        re.IGNORECASE
    ):
        policy_required = True

    # Fallback for policy questions without an ID
    if not transaction_ids and re.search(
        r"\b(refund|hold|fraud|dispute|verification|policy|risk)\b",
        question,
        re.IGNORECASE
    ):
        policy_required = True

    print("[PLANNER]")
    print("Transaction IDs:", transaction_ids)
    print("Policy required:", policy_required)

    return {
        "transaction_ids": transaction_ids,
        "policy_required": policy_required,
        "policy_query": policy_query,
        "sources": [],
        "tools_used": []
    }


# NODE 2: Structured SQL retrieval
def sql_node(state):

    sources = list(state["sources"])
    tools_used = list(state["tools_used"])

    for transaction_id in state["transaction_ids"]:

        result = get_transaction(transaction_id)

        sources.extend(result)

        tools_used.append("get_transaction")

        print("[SQL]", transaction_id)

    return {
        "sources": sources,
        "tools_used": tools_used
    }


# NODE 3: RAG document retrieval
def rag_node(state):

    sources = list(state["sources"])
    tools_used = list(state["tools_used"])

    if not state["policy_required"]:

        return {
            "sources": sources,
            "tools_used": tools_used
        }

    query = state["policy_query"]

    # Add known transaction context to retrieval
    for source in sources:

        if source["chunk_id"].startswith("transaction_"):

            record = json.loads(source["text"])

            query += (
                f" {record['status']}"
                f" {record['reason']}"
                f" {record['risk_level']} risk"
            )

    query = query[:1000]

    documents = search_policy(query)

    sources.extend(documents)
    tools_used.append("search_policy")

    print("[RAG QUERY]", query)

    for document in documents:

        print("[SOURCE]", document["chunk_id"])

    return {
        "sources": sources,
        "tools_used": tools_used
    }


# NODE 4: Grounded response synthesis
def answer_node(state):

    sources = state["sources"]

    sql_sources = []
    policy_sources = []

    for source in sources:

        if source["chunk_id"].startswith(
            ("transaction_", "lookup_")
        ):
            sql_sources.append(source)

        else:
            policy_sources.append(source)

    sections = []

    # Exact database results
    for record in sql_sources:

        sections.append(format_record(record))

    # Policy answers
    if state["policy_required"]:

        policy_answer = grounded_policy_answer(
            state["question"],
            sql_sources,
            policy_sources
        )

        # LLM fallback for other policy questions
        if policy_answer is None:

            policy_answer = generate_answer(
                state["question"],
                policy_sources
            )

        sections.append(
            "Policy information:\n" + policy_answer
        )

    if not sections:
        return {"answer": "Insufficient evidence."}

    return {
        "answer": "\n\n".join(sections)
    }


# Build the LangGraph workflow
workflow = StateGraph(AgentState)

workflow.add_node("safety", safety_node)
workflow.add_node("planner", planner_node)
workflow.add_node("sql", sql_node)
workflow.add_node("rag", rag_node)
workflow.add_node("answer", answer_node)

workflow.add_edge(START, "safety")

workflow.add_conditional_edges(
    "safety",
    safety_router,
    {
        "blocked": END,
        "allowed": "planner"
    }
)

workflow.add_edge("planner", "sql")
workflow.add_edge("sql", "rag")
workflow.add_edge("rag", "answer")
workflow.add_edge("answer", END)

graph = workflow.compile()

graph = workflow.compile()


if __name__ == "__main__":

    print("=" * 60)
    print("FINAGENT RAG — LANGGRAPH EDITION")
    print("=" * 60)

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:
            break

        if not question:
            continue

        try:

            result = graph.invoke({
                "question": question
            })

            print("\nFinAgent:", result["answer"])

            print(
                "\nTools executed:",
                result["tools_used"]
            )

        except Exception as error:

            print("Agent error:", error)

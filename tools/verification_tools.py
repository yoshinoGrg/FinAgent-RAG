import re


def verify_refund_window(question, sources):

    question = question.lower()

    # Apply only to refund eligibility questions
    if "refund" not in question:
        return None

    if not re.search(
        r"\b(can|eligible|allowed|still|late|may)\b",
        question
    ):
        return None

    match = re.search(
        r"\b(?:after|at|within|on)\s+(\d+)\s+days?\b",
        question
    )

    if not match:
        return None

    days = int(match.group(1))

    # Extract the policy limit from retrieved evidence
    for source in sources:

        policy = re.search(
            r"eligible refunds within\s+(\d+)\s+days",
            source["text"],
            re.IGNORECASE
        )

        if not policy:
            continue

        limit = int(policy.group(1))

        return {
            "days_since_transaction": days,
            "policy_limit": limit,
            "within_time_window": days <= limit,
            "source": source["chunk_id"]
        }

    return None

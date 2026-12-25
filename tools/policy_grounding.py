import re
import json


def grounded_policy_answer(question, sql_sources, policy_sources):

    question = question.lower()

    records = [
        json.loads(source["text"])
        for source in sql_sources
        if source["chunk_id"].startswith("transaction_")
    ]

    # Apply these rules only to single-transaction questions
    if len(records) != 1:
        return None

    record = records[0]

    is_high_risk = record["risk_level"] == "HIGH"

    # High-risk transaction handling
    if is_high_risk and re.search(
        r"\b(risk|handled|handling|manual review)\b",
        question
    ):

        for source in policy_sources:

            match = re.search(
                r"High-risk transactions are flagged for manual review\.",
                source["text"],
                re.IGNORECASE
            )

            if match:

                return (
                    f"{match.group(0)} "
                    f"[{source['chunk_id']}]"
                )

    # Standard verification hold
    if (
        record["status"] == "ON_HOLD"
        and not is_high_risk
        and "verification" in record["reason"].lower()
        and re.search(
            r"\b(hold|release|released|verification)\b",
            question
        )
    ):

        for source in policy_sources:

            review = re.search(
                r"Standard verification holds are reviewed within \d+ business days\.",
                source["text"],
                re.IGNORECASE
            )

            release = re.search(
                r"No release date is guaranteed before approval\.",
                source["text"],
                re.IGNORECASE
            )

            if review and release:

                return (
                    f"{review.group(0)} "
                    f"{release.group(0)} "
                    f"[{source['chunk_id']}]"
                )

    return None

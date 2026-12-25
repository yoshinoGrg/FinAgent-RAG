import json


def format_record(source):

    source_id = source["chunk_id"]

    if source_id.startswith("lookup_"):

        return (
            f'{source["text"]} '
            f'[{source_id}]'
        )

    record = json.loads(source["text"])

    return (
        f"Transaction: {record['transaction_id']}\n"
        f"Amount: {record['amount']} {record['currency']}\n"
        f"Status: {record['status']}\n"
        f"Reason: {record['reason']}\n"
        f"Risk level: {record['risk_level']}\n"
        f"Date: {record['transaction_date']}\n"
        f"Source: [{source_id}]"
    )

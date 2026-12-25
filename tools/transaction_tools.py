
import json
import re
import sqlite3

from config import DATABASE_PATH


def get_transaction(transaction_id):

    if not isinstance(transaction_id, str):
        raise ValueError("Invalid transaction ID")

    transaction_id = transaction_id.upper().strip()

    if not re.fullmatch(r"TX\d{3,8}", transaction_id):
        raise ValueError("Invalid transaction ID format")

    # Open database in read-only mode
    uri = DATABASE_PATH.resolve().as_uri() + "?mode=ro"

    conn = sqlite3.connect(uri, uri=True)

    conn.row_factory = sqlite3.Row

    try:

        cursor = conn.execute("""
            SELECT *
            FROM transactions
            WHERE transaction_id = ?
        """, (transaction_id,))

        row = cursor.fetchone()

    finally:

        conn.close()

    if row is None:

        return [{
            "chunk_id": f"lookup_{transaction_id}",
            "source": "transactions.db",
            "text": f"No transaction record found for {transaction_id}."
        }]

    transaction = dict(row)

    return [{
        "chunk_id": f"transaction_{transaction_id}",
        "source": "transactions.db",
        "text": json.dumps(transaction)
    }]


TRANSACTION_TOOL = {
    "type": "function",
    "function": {
        "name": "get_transaction",
        "description": (
            "Retrieve the status, amount, date, "
            "reason and risk level of a transaction "
            "using its exact transaction ID."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "transaction_id": {
                    "type": "string",
                    "description": "Transaction ID, e.g. TX102"
                }
            },
            "required": ["transaction_id"]
        }
    }
}

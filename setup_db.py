import sqlite3
from config import DATABASE_PATH


DATABASE_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

conn = sqlite3.connect(DATABASE_PATH)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    amount INTEGER NOT NULL,
    currency TEXT NOT NULL,
    transaction_date TEXT NOT NULL,
    status TEXT NOT NULL,
    reason TEXT NOT NULL,
    risk_level TEXT NOT NULL
)
""")


# Fictional transaction data
transactions = [

    ("TX101", 1299, "INR", "2026-12-01",
     "COMPLETED", "Payment successful", "LOW"),

    ("TX102", 2499, "INR", "2026-12-20",
     "ON_HOLD", "Verification pending", "MEDIUM"),

    ("TX103", 15999, "INR", "2026-12-21",
     "UNDER_REVIEW", "Unusual spending pattern", "HIGH"),

    ("TX104", 799, "INR", "2026-12-10",
     "REFUNDED", "Refund approved", "LOW"),

    ("TX105", 4500, "INR", "2026-12-22",
     "FAILED", "Payment authorization failed", "LOW"),

    ("TX106", 8800, "INR", "2026-12-23",
     "DISPUTED", "Customer reported unauthorized payment", "HIGH"),

    ("TX107", 999, "INR", "2026-12-24",
     "COMPLETED", "Payment successful", "LOW"),

    ("TX108", 12000, "INR", "2026-12-24",
     "ON_HOLD", "Manual risk review pending", "HIGH")
]


cursor.executemany("""
INSERT OR IGNORE INTO transactions
VALUES (?, ?, ?, ?, ?, ?, ?)
""", transactions)

conn.commit()

cursor.execute("SELECT COUNT(*) FROM transactions")

print("Database created:", DATABASE_PATH)
print("Total transactions:", cursor.fetchone()[0])

conn.close()

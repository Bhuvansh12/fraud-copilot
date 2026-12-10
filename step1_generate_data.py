"""Step 1: Generate synthetic UPI transaction data.

Produces `transactions.csv` containing 200 normal UPI transfers plus 3
injected fraud rings:
  1. Circular Money Loop  (mule_a@ybl -> mule_b@paytm -> mule_c@ibl -> mule_a@ybl)
  2. Smurfing Ring        (10 accounts rapidly sending small amounts to kingpin@okaxis)
  3. Shared Hardware Ring  (5 accounts sharing device_imei "IMEI_998877" after a
     spam call from "+919999900000")
"""

from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

OUTPUT_PATH = Path(__file__).resolve().parent / "transactions.csv"

DOMAINS = ["ybl", "paytm", "gpay", "phonepe", "okaxis", "ibl", "upi"]
NORMAL_ACCOUNTS = [f"user_{i}@{DOMAINS[i % len(DOMAINS)]}" for i in range(1, 201)]

FRAUD_ACCOUNTS = [
    "mule_a@ybl",
    "mule_b@paytm",
    "mule_c@ibl",
    "kingpin@okaxis",
    *[f"suspect_{i}@ybl" for i in range(1, 11)],
    *[f"victim_{i}@paytm" for i in range(1, 6)],
]

SPAM_CALL_NUMBER = "+919999900000"
SHARED_IMEI = "IMEI_998877"


def _rand_timestamp(base: datetime, spread_minutes: int = 60) -> datetime:
    return base + timedelta(
        minutes=random.randint(0, spread_minutes),
        seconds=random.randint(0, 59),
    )


def _normal_transfers(base: datetime) -> list[dict]:
    rows: list[dict] = []
    for i in range(200):
        sender = random.choice(NORMAL_ACCOUNTS)
        receiver = random.choice(NORMAL_ACCOUNTS)
        while receiver == sender:
            receiver = random.choice(NORMAL_ACCOUNTS)
        rows.append(
            {
                "tx_id": f"TXN_NORM_{i:04d}",
                "sender_upi": sender,
                "receiver_upi": receiver,
                "amount": round(random.uniform(50, 5000), 2),
                "timestamp": _rand_timestamp(base, 120).isoformat(),
                "device_imei": f"IMEI_{random.randint(100000, 999999)}",
                "spam_caller": "",
            }
        )
    return rows


def _circular_money_loop(base: datetime) -> list[dict]:
    """mule_a@ybl -> mule_b@paytm -> mule_c@ibl -> mule_a@ybl"""
    chain = [
        ("mule_a@ybl", "mule_b@paytm"),
        ("mule_b@paytm", "mule_c@ibl"),
        ("mule_c@ibl", "mule_a@ybl"),
    ]
    rows: list[dict] = []
    t = base
    for idx, (sender, receiver) in enumerate(chain):
        t = t + timedelta(minutes=random.randint(1, 3))
        rows.append(
            {
                "tx_id": f"TXN_LOOP_{idx}",
                "sender_upi": sender,
                "receiver_upi": receiver,
                "amount": 9999.00,
                "timestamp": t.isoformat(),
                "device_imei": f"IMEI_{random.randint(100000, 999999)}",
                "spam_caller": "",
            }
        )
    return rows


def _smurfing_ring(base: datetime) -> list[dict]:
    """10 suspect accounts rapidly sending small amounts to kingpin@okaxis."""
    rows: list[dict] = []
    t = base
    for i in range(10):
        t = t + timedelta(seconds=random.randint(5, 30))
        rows.append(
            {
                "tx_id": f"TXN_SMURF_{i:02d}",
                "sender_upi": f"suspect_{i+1}@ybl",
                "receiver_upi": "kingpin@okaxis",
                "amount": round(random.uniform(100, 999), 2),
                "timestamp": t.isoformat(),
                "device_imei": f"IMEI_{random.randint(100000, 999999)}",
                "spam_caller": "",
            }
        )
    return rows


def _shared_hardware_ring(base: datetime) -> list[dict]:
    """5 victim accounts sharing device_imei IMEI_998877 right after a spam call."""
    rows: list[dict] = []
    t = base
    for i in range(5):
        t = t + timedelta(minutes=random.randint(1, 5))
        rows.append(
            {
                "tx_id": f"TXN_HW_{i:02d}",
                "sender_upi": f"victim_{i+1}@paytm",
                "receiver_upi": f"mule_a@ybl",
                "amount": round(random.uniform(2000, 8000), 2),
                "timestamp": t.isoformat(),
                "device_imei": SHARED_IMEI,
                "spam_caller": SPAM_CALL_NUMBER,
            }
        )
    return rows


def generate_data() -> pd.DataFrame:
    random.seed(42)
    base = datetime(2025, 11, 10, 9, 0, 0)

    rows: list[dict] = []
    rows.extend(_normal_transfers(base))
    rows.extend(_circular_money_loop(base + timedelta(hours=2)))
    rows.extend(_smurfing_ring(base + timedelta(hours=4)))
    rows.extend(_shared_hardware_ring(base + timedelta(hours=6)))

    df = pd.DataFrame(rows)
    df = df[["tx_id", "sender_upi", "receiver_upi", "amount", "timestamp", "device_imei", "spam_caller"]]
    df.to_csv(OUTPUT_PATH, index=False, quoting=csv.QUOTE_MINIMAL)
    print(f"[step1] Wrote {len(df)} transactions to {OUTPUT_PATH}")
    print(f"[step1] Normal transfers: 200 | Fraud-ring rows: {len(rows) - 200}")
    return df


if __name__ == "__main__":
    generate_data()
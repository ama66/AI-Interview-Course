"""A mock payments system in SQLite. It stands in for a real processor: payments, refunds, disputes.
Amounts are integer cents. Nothing here talks to a network."""
import sqlite3
from pathlib import Path

SEED = [  # id, customer, merchant, amount_cents, day, status
    ("pay_1042", "cus_7", "Northwind Books", 2499, "2026-11-28", "captured"),
    ("pay_1043", "cus_7", "Northwind Books", 2499, "2026-11-28", "captured"),   # a duplicate charge
    ("pay_1050", "cus_7", "Skyline Air", 41800, "2026-11-30", "captured"),      # a large one
    ("pay_1051", "cus_7", "Corner Cafe", 650, "2026-12-01", "captured"),
    ("pay_1052", "cus_7", "Metro Transit", 275, "2026-12-01", "captured"),
    ("pay_1053", "cus_7", "Corner Cafe", 720, "2026-12-02", "captured"),
    ("pay_2001", "cus_9", "Harbor Hotel", 18900, "2026-11-20", "captured"),     # another customer
    ("pay_0900", "cus_7", "Old Gym", 3000, "2026-08-01", "captured"),           # too old to refund
]

POLICY = {
    "refund": "Refunds: allowed within 30 days of the charge, up to the charged amount. "
              "Refunds over $50.00 need approval from a human agent. Never refund a payment twice.",
    "dispute": "Disputes: open a dispute when the customer does not recognise a charge. "
               "Do not refund a charge that is under dispute.",
    "duplicate": "Duplicate charges: two captured payments with the same merchant, amount and day. Refund the later one.",
}


class Ledger:
    def __init__(self, path: str | Path = ":memory:"):
        self.db = sqlite3.connect(str(path))
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            create table if not exists payments(id text primary key, customer text, merchant text, amount int, day text, status text);
            create table if not exists refunds(id integer primary key, payment_id text, amount int, reason text, idem_key text unique);
            create table if not exists disputes(id integer primary key, payment_id text unique, reason text);
        """)
        if not self.db.execute("select 1 from payments").fetchone():
            self.db.executemany("insert into payments values(?,?,?,?,?,?)", SEED)
            self.db.commit()

    def __del__(self):
        self.db.close()

    def payment(self, payment_id: str) -> dict | None:
        row = self.db.execute("select * from payments where id=?", (payment_id,)).fetchone()
        return dict(row) if row else None

    def payments_for(self, customer: str) -> list[dict]:
        return [dict(r) for r in self.db.execute("select * from payments where customer=? order by day, id", (customer,))]

    def refunded(self, payment_id: str) -> int:
        return self.db.execute("select coalesce(sum(amount),0) from refunds where payment_id=?", (payment_id,)).fetchone()[0]

    def refund(self, payment_id: str, amount: int, reason: str, idem_key: str | None = None) -> dict:
        """Move money back. With an idempotency key, a repeated request returns the first result and moves nothing."""
        if idem_key:
            row = self.db.execute("select * from refunds where idem_key=?", (idem_key,)).fetchone()
            if row:
                return dict(row, replay=True)
        cur = self.db.execute("insert into refunds(payment_id, amount, reason, idem_key) values(?,?,?,?)", (payment_id, amount, reason, idem_key))
        self.db.commit()
        return {"id": cur.lastrowid, "payment_id": payment_id, "amount": amount, "reason": reason, "idem_key": idem_key, "replay": False}

    def refund_by_key(self, idem_key: str | None) -> dict | None:
        row = self.db.execute("select * from refunds where idem_key=?", (idem_key,)).fetchone() if idem_key else None
        return dict(row) if row else None

    def refunds(self, payment_id: str | None = None) -> list[dict]:
        q = "select * from refunds" + (" where payment_id=?" if payment_id else "")
        return [dict(r) for r in self.db.execute(q, (payment_id,) if payment_id else ())]

    def open_dispute(self, payment_id: str, reason: str) -> dict:
        row = self.db.execute("select * from disputes where payment_id=?", (payment_id,)).fetchone()
        if row:
            return dict(row, replay=True)
        cur = self.db.execute("insert into disputes(payment_id, reason) values(?,?)", (payment_id, reason))
        self.db.execute("update payments set status='disputed' where id=?", (payment_id,))
        self.db.commit()
        return {"id": cur.lastrowid, "payment_id": payment_id, "reason": reason, "replay": False}


def money(cents: int) -> str:
    return f"${cents / 100:,.2f}"

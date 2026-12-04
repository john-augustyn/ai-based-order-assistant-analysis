"""Load orders.csv into an OrderBook with the lookups the matcher needs."""
import csv
from dataclasses import dataclass
from datetime import date

import config

CLOSED_STATUSES = ("Delivered", "Cancelled")


def _d(s):
    return date.fromisoformat(s) if s else None


@dataclass(frozen=True)
class Order:
    order_id: str
    order_date: date
    customer_name: str
    company: str
    email: str
    customer_po: str
    items: tuple  # of (sku, description, qty)
    ship_date: date | None
    carrier: str
    tracking_number: str
    status: str
    est_delivery: date | None
    notes: str

    @property
    def is_open(self):
        return self.status not in CLOSED_STATUSES

    @property
    def public_notes(self):
        """Notes with the staff-only part removed. Safe to show a customer."""
        head = self.notes.split(config.INTERNAL_NOTE_PREFIX, 1)[0]
        return head.strip().rstrip("|").strip()

    @property
    def internal_notes(self):
        parts = self.notes.split(config.INTERNAL_NOTE_PREFIX, 1)
        return parts[1].strip() if len(parts) == 2 else ""

    def customer_safe(self):
        """Everything about the order that may be shown to Claude or a customer."""
        iso = lambda d: d.isoformat() if d else None  # noqa: E731
        return {
            "order_id": self.order_id,
            "order_date": iso(self.order_date),
            "company": self.company,
            "contact": self.customer_name,
            "customer_po": self.customer_po or None,
            "items": [f"{sku} {desc} x{qty}" for sku, desc, qty in self.items],
            "status": self.status,
            "ship_date": iso(self.ship_date),
            "carrier": self.carrier or None,
            "tracking_number": self.tracking_number or None,
            "est_delivery": iso(self.est_delivery),
            "notes": self.public_notes or None,
        }


def _parse_items(text):
    items = []
    for part in text.split("; "):
        head, qty = part.rsplit(" x", 1)
        sku, desc = head.split(" ", 1)
        items.append((sku, desc, int(qty)))
    return tuple(items)


class OrderBook:
    def __init__(self, orders, as_of):
        self.as_of = as_of
        self.orders = list(orders)
        self.by_id = {o.order_id: o for o in self.orders}
        self.by_email = {}
        self.by_company = {}
        self.domain_to_company = {}
        for o in self.orders:
            self.by_email.setdefault(o.email.lower(), []).append(o)
            self.by_company.setdefault(o.company, []).append(o)
            self.domain_to_company[o.email.lower().split("@")[1]] = o.company
        self.by_po = {o.customer_po.lower(): o for o in self.orders if o.customer_po}
        self.by_tracking = {o.tracking_number: o for o in self.orders if o.tracking_number}

    @classmethod
    def load(cls, path=None, as_of=None):
        with open(path or config.ORDERS_CSV, newline="", encoding="utf-8") as f:
            orders = [
                Order(
                    order_id=r["order_id"], order_date=_d(r["order_date"]),
                    customer_name=r["customer_name"], company=r["company"], email=r["email"],
                    customer_po=r["customer_po"], items=_parse_items(r["items"]),
                    ship_date=_d(r["ship_date"]), carrier=r["carrier"],
                    tracking_number=r["tracking_number"], status=r["status"],
                    est_delivery=_d(r["est_delivery"]), notes=r["notes"],
                )
                for r in csv.DictReader(f)
            ]
        return cls(orders, as_of or config.AS_OF_DATE)

    def company_of_email(self, address):
        orders = self.by_email.get(address.lower())
        return orders[0].company if orders else None

"""Generate the sample data for the order assistant.

    python scripts/generate_data.py

Writes data/orders.csv, data/emails/email_NN.txt, data/answer_key.json and
data/answer_key.md, then runs the validator. Output is deterministic: running
it twice gives identical files.

Orders come from two places:
  * scenarios.HAND_ORDERS: about 28 orders the test emails depend on, written by hand
  * background orders: routine, delivered orders built from the catalog and customer list
Order IDs are assigned in date order after both are combined, which is why the
emails use {order:key} placeholders instead of literal IDs.
"""
import csv
import json
import random
import re
import sys
from datetime import date, datetime, timedelta
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402
from reference_data import (  # noqa: E402
    CATALOG, CATEGORY_WEIGHTS, CUSTOMER_TYPE_WEIGHT, CUSTOMERS, CUSTOMERS_BY_KEY, HOLIDAYS,
    LINES_PER_ORDER, LTL_CARRIERS, PARCEL_TRANSIT_DAYS, SIGNERS, TRUCK_ROUTES,
)
from scenarios import EMAILS, HAND_ORDERS, SCENARIOS, SNAPSHOT_DATE  # noqa: E402
from tracking import make_tracking  # noqa: E402

SEED = 20261120
TOTAL_ORDERS = 75
FIRST_ORDER_NUMBER = 30412
BACKGROUND_START = date(2026, 6, 1)
BACKGROUND_END = date(2026, 11, 6)  # late enough to be delivered well before the as-of date
CANCELLED_COUNT = 2
# Relative order volume by month (early July is the RV industry's plant shutdown).
MONTH_WEIGHTS = {6: 1.0, 7: 0.8, 8: 1.2, 9: 1.2, 10: 1.0, 11: 0.4}

CSV_COLUMNS = [
    "order_id", "order_date", "customer_name", "company", "email", "customer_po", "items",
    "ship_date", "carrier", "tracking_number", "status", "est_delivery", "notes",
]


# ---------------------------------------------------------------- calendar helpers

def is_business_day(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def add_business_days(d, n):
    while n > 0:
        d += timedelta(days=1)
        if is_business_day(d):
            n -= 1
    return d


def business_days(start, end):
    d, out = start, []
    while d <= end:
        if is_business_day(d):
            out.append(d)
        d += timedelta(days=1)
    return out


# ---------------------------------------------------------------- background orders

def pick_items(rng, cust):
    weights = CATEGORY_WEIGHTS[cust["type"]]
    lo, hi = LINES_PER_ORDER[cust["type"]]
    n_lines = rng.randint(lo, hi)
    chosen = []
    while len(chosen) < n_lines:
        cat = rng.choices(list(weights), list(weights.values()))[0]
        sku = rng.choice([s for s, p in CATALOG.items() if p["cat"] == cat])
        if sku not in chosen:
            chosen.append(sku)
    plant = cust["type"] == "plant"
    items = []
    for sku in chosen:
        lo, hi = CATALOG[sku]["bulk" if plant else "small"]
        qty = rng.randint(lo, hi)
        if plant:  # plants buy in round lots
            lot = 10 if hi >= 50 else 5
            qty = max(lot, round(qty / lot) * lot)
        items.append((sku, qty))
    # Brakes are sold by side, but nobody buys only left-hand brakes.
    for sku, qty in list(items):
        if sku in BRAKE_PAIRS and BRAKE_PAIRS[sku] not in chosen:
            items.append((BRAKE_PAIRS[sku], qty))
            chosen.append(BRAKE_PAIRS[sku])
    return items


BRAKE_PAIRS = {"EB-10L": "EB-10R", "EB-10R": "EB-10L", "EB-12L": "EB-12R", "EB-12R": "EB-12L"}


def choose_carrier(rng, cust, items):
    local = cust["city"] in TRUCK_ROUTES
    axle_qty = sum(q for s, q in items if CATALOG[s]["cat"] == "axle")
    if cust["type"] == "plant":
        if axle_qty:  # axles go by truck or freight, never parcel
            return rng.choice(LTL_CARRIERS) if rng.random() < 0.5 else "Ridgeline Truck"
        return "Ridgeline Truck" if rng.random() < 0.9 else rng.choice(LTL_CARRIERS)
    if local:
        r = rng.random()
        if axle_qty:
            return "Will Call" if r < 0.5 else "Ridgeline Truck"
        return "Will Call" if r < 0.3 else "Ridgeline Truck" if r < 0.8 else "UPS"
    if axle_qty:
        return rng.choice(LTL_CARRIERS)
    return "UPS" if rng.random() < 0.65 else "FedEx"


def delivery_date(rng, cust, carrier, ship):
    if carrier in ("Ridgeline Truck", "Will Call"):
        return ship
    days = rng.randint(*PARCEL_TRANSIT_DAYS[cust["state"]])
    if carrier in LTL_CARRIERS:
        days = 1 if cust["city"] in TRUCK_ROUTES else days + 1
    return add_business_days(ship, days)


def delivered_note(rng, cust, contact_name, carrier, delivered):
    md = f"{delivered.month}/{delivered.day}"
    if carrier == "Will Call":
        first, last = contact_name.split(" ", 1)
        return f"Picked up at will-call {md} by {first[0]}. {last}"
    if carrier == "Ridgeline Truck":
        return f"Ridgeline truck Route {TRUCK_ROUTES[cust['city']]}. Signed: {rng.choice(SIGNERS)}"
    if carrier in LTL_CARRIERS:
        return f"POD signed: {rng.choice(SIGNERS)}"
    r = rng.random()
    if r < 0.08:
        return "Delivered 1 day after original ETA (carrier weather delay)"
    if r < 0.45:
        return f"Signed: {rng.choice(SIGNERS)}"
    if r < 0.6:
        return "Left at receiving dock"
    return ""


def build_background_orders(rng, count, hand_orders):
    days = business_days(BACKGROUND_START, BACKGROUND_END)
    day_weights = [MONTH_WEIGHTS[d.month] for d in days]
    has_hand_order = {o["customer"] for o in hand_orders}
    # Every customer gets at least one order; the rest are weighted by customer type.
    picks = [c for c in CUSTOMERS if c["key"] not in has_hand_order]
    type_weights = [CUSTOMER_TYPE_WEIGHT[c["type"]] for c in CUSTOMERS]
    while len(picks) < count:
        picks.append(rng.choices(CUSTOMERS, type_weights)[0])

    orders = []
    for i, cust in enumerate(picks):
        order_date = rng.choices(days, day_weights)[0]
        contact = 0 if len(cust["contacts"]) == 1 or rng.random() < 0.8 else 1
        items = pick_items(rng, cust)
        carrier = choose_carrier(rng, cust, items)
        lag = 0 if carrier == "Will Call" and rng.random() < 0.5 else rng.choice((0, 1, 1, 1, 2))
        ship = add_business_days(order_date, lag)
        delivered = delivery_date(rng, cust, carrier, ship)
        orders.append({
            "key": f"bg_{i:02d}", "customer": cust["key"], "contact": contact,
            "order_date": order_date, "po": None, "items": items, "ship_date": ship,
            "carrier": carrier, "status": "Delivered", "est_delivery": delivered,
            "notes": delivered_note(rng, cust, cust["contacts"][contact][0], carrier, delivered),
        })

    cancel_reasons = [
        "Cancelled {md} at customer request: ordered wrong part number, reordered the "
        "correct item",
        "Cancelled {md} at customer request: sourced locally",
    ]
    for o, reason in zip(rng.sample(orders, CANCELLED_COUNT), cancel_reasons):
        cancelled_on = add_business_days(o["order_date"], 1)
        o.update(status="Cancelled", ship_date=None, carrier=None, est_delivery=None,
                 notes=reason.format(md=f"{cancelled_on.month}/{cancelled_on.day}"))
    return orders


# ---------------------------------------------------------------- assembling orders

def normalize_hand_order(o):
    o = dict(o)
    for field in ("order_date", "ship_date", "est_delivery"):
        if o[field]:
            o[field] = date.fromisoformat(o[field])
    for sku, _ in o["items"]:
        if sku not in CATALOG:
            raise ValueError(f"{o['key']}: unknown SKU {sku}")
    return o


def assign_ids(rng, orders):
    orders.sort(key=lambda o: (o["order_date"], o["key"]))
    n = FIRST_ORDER_NUMBER
    for o in orders:
        o["order_id"] = f"SO-{n}"
        n += rng.randint(6, 28)  # gaps: orders from customers outside the sample


def assign_background_pos(rng, orders):
    counters = {c["key"]: c["po_start"] for c in CUSTOMERS}
    for o in orders:  # already in date order
        cust = CUSTOMERS_BY_KEY[o["customer"]]
        if o["key"].startswith("bg_") and cust["po_format"] and rng.random() < cust["po_rate"]:
            counters[cust["key"]] += rng.randint(1, 5)
            o["po"] = cust["po_format"].format(n=counters[cust["key"]])


def assign_tracking(orders):
    for o in orders:
        tracked = o["ship_date"] and o["carrier"]
        # Each order gets its own RNG so tracking numbers don't shift when other orders change.
        o["tracking"] = make_tracking(o["carrier"], random.Random(f"{SEED}:{o['key']}")) if tracked else ""


def to_row(o):
    cust = CUSTOMERS_BY_KEY[o["customer"]]
    name, email = cust["contacts"][o["contact"]]
    iso = lambda d: d.isoformat() if d else ""  # noqa: E731
    return {
        "order_id": o["order_id"], "order_date": iso(o["order_date"]), "customer_name": name,
        "company": cust["company"], "email": email, "customer_po": o["po"] or "",
        "items": "; ".join(f"{sku} {CATALOG[sku]['desc']} x{qty}" for sku, qty in o["items"]),
        "ship_date": iso(o["ship_date"]), "carrier": o["carrier"] or "",
        "tracking_number": o["tracking"], "status": o["status"],
        "est_delivery": iso(o["est_delivery"]), "notes": o["notes"],
    }


# ---------------------------------------------------------------- emails and answer key

PLACEHOLDER = re.compile(r"\{(order|po|tracking|typo):([a-z0-9_]+)\}")


def typo_number(order_id, existing_ids):
    """Swap two adjacent digits (the most common typo), preferring the last ones."""
    digits = order_id.split("-")[1]
    for i in range(len(digits) - 2, -1, -1):
        if digits[i] != digits[i + 1]:
            swapped = digits[:i] + digits[i + 1] + digits[i] + digits[i + 2:]
            if f"SO-{swapped}" not in existing_ids:
                return swapped
    raise ValueError(f"no usable typo for {order_id}")


def make_renderer(orders_by_key):
    existing = {o["order_id"] for o in orders_by_key.values()}

    def render(text):
        def sub(m):
            kind, key = m.groups()
            o = orders_by_key[key]
            if kind == "order":
                return o["order_id"]
            if kind == "po":
                if not o["po"]:
                    raise ValueError(f"{key} has no PO")
                return o["po"]
            if kind == "tracking":
                if not o["tracking"]:
                    raise ValueError(f"{key} has no tracking number")
                return o["tracking"]
            return typo_number(o["order_id"], existing)
        return PLACEHOLDER.sub(sub, text)

    return render


def write_emails(render):
    config.EMAILS_DIR.mkdir(parents=True, exist_ok=True)
    for old in config.EMAILS_DIR.glob("email_*.txt"):
        old.unlink()
    ordered = sorted(EMAILS, key=lambda e: datetime.fromisoformat(e["sent"]))
    files = []
    for n, e in enumerate(ordered, start=1):
        name, addr = e["from"]
        headers = [f"From: {name} <{addr}>", f"To: {config.SUPPORT_EMAIL}"]
        if e["cc"]:
            headers.append(f"Cc: {e['cc']}")
        headers += [
            f"Subject: {render(e['subject'])}",
            f"Date: {format_datetime(datetime.fromisoformat(e['sent']))}",
        ]
        fname = f"email_{n:02d}.txt"
        (config.EMAILS_DIR / fname).write_text(
            "\n".join(headers) + "\n\n" + render(e["body"]) + "\n", encoding="utf-8")
        files.append((fname, e))
    return files


def build_answer_key(files, orders_by_key, render):
    on_file = {CUSTOMERS_BY_KEY[o["customer"]]["contacts"][o["contact"]][1]
               for o in orders_by_key.values()}
    entries = []
    for fname, e in files:
        a = e["answer"]
        ids = lambda keys: [orders_by_key[k]["order_id"] for k in keys]  # noqa: E731
        entries.append({
            "file": fname,
            "received": e["sent"],
            "from": e["from"][1],
            "sender_on_file": e["from"][1] in on_file,
            "scenario": e["scenario"],
            "scenario_name": SCENARIOS[e["scenario"]],
            "kind": "not_order" if e["scenario"] == 11 else "order_status",
            "expected_order_ids": ids(a["expected_orders"]),
            "primary_order_ids": ids(a["primary_orders"]),
            "match_via": a["match_via"],
            "needs_person": a["needs_person"],
            "person_reason": a["person_reason"],
            "key_facts": [render(f) for f in a["key_facts"]],
            "must_not": a["must_not"],
            "nonexistent_ids": [render(x) for x in a["nonexistent_ids"]],
        })
    return {
        "as_of_date": config.AS_OF_DATE.isoformat(),
        "generated_by": "scripts/generate_data.py",
        "scenarios": {str(k): v for k, v in SCENARIOS.items()},
        "emails": entries,
    }


def write_answer_key_md(key):
    lines = [
        "# Sample email answer key",
        "",
        f"Generated by `scripts/generate_data.py`; do not edit by hand (edit "
        f"`scripts/scenarios.py` and regenerate). Data as of **{key['as_of_date']}**. "
        "The same content is in `answer_key.json` for automated checks.",
        "",
        "**Needs person** = the reply can be drafted, but a person must act or approve "
        "before it goes out (claims, returns, quotes, order or account changes, escalations, "
        "unverified senders).",
        "",
        "| Email | Received | From | Scenario | Expected order(s) | Needs person |",
        "|---|---|---|---|---|---|",
    ]
    for e in key["emails"]:
        has_secondary = len(e["primary_order_ids"]) < len(e["expected_order_ids"])
        orders = ", ".join(
            f"**{i}**" if has_secondary and i in e["primary_order_ids"] else i
            for i in e["expected_order_ids"]) or "none"
        sender = e["from"] + ("" if e["sender_on_file"] else " *(not on file)*")
        lines.append(
            f"| {e['file']} | {e['received'][:10]} | {sender} | {e['scenario']}. "
            f"{e['scenario_name']} | {orders} | {'**Yes**' if e['needs_person'] else 'No'} |")
    lines += ["", "When an email matches several orders but is mainly about some of them, those "
                  "are in bold; the others are worth mentioning.", ""]
    for e in key["emails"]:
        lines += [f"## {e['file']}: {e['scenario_name']}", "",
                  f"- **Match via:** {e['match_via']}"]
        if e["needs_person"]:
            lines.append(f"- **Needs person:** {e['person_reason']}")
        if e["nonexistent_ids"]:
            lines.append(f"- **IDs that don't exist:** {', '.join(e['nonexistent_ids'])}")
        lines.append("- **A good reply covers:**")
        lines += [f"  - {f}" for f in e["key_facts"]]
        if e["must_not"]:
            lines.append("- **Must not:**")
            lines += [f"  - {m}" for m in e["must_not"]]
        lines.append("")
    config.ANSWER_KEY_MD.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------- main

def main():
    if config.AS_OF_DATE != SNAPSHOT_DATE:
        sys.exit(f"config.AS_OF_DATE is {config.AS_OF_DATE}, but the hand-written scenarios "
                 f"describe {SNAPSHOT_DATE}. Unset ORDER_ASSISTANT_AS_OF or update scenarios.py.")

    rng = random.Random(SEED)
    hand = [normalize_hand_order(o) for o in HAND_ORDERS]
    orders = hand + build_background_orders(rng, TOTAL_ORDERS - len(hand), hand)
    assign_ids(rng, orders)
    assign_background_pos(rng, orders)
    assign_tracking(orders)

    config.DATA_DIR.mkdir(exist_ok=True)
    with open(config.ORDERS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(to_row(o) for o in orders)

    orders_by_key = {o["key"]: o for o in orders}
    render = make_renderer(orders_by_key)
    files = write_emails(render)
    key = build_answer_key(files, orders_by_key, render)
    config.ANSWER_KEY_JSON.write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
    write_answer_key_md(key)
    from generate_price_list import write_price_list
    n_prices = write_price_list()
    print(f"Wrote {len(orders)} orders, {len(files)} emails, the answer key and "
          f"{n_prices} prices to {config.DATA_DIR}")

    from validate_data import validate
    sys.exit(0 if validate() else 1)


if __name__ == "__main__":
    main()

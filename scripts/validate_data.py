"""Check the generated sample data for internal consistency.

    python scripts/validate_data.py

Reads only the files on disk (orders.csv, emails, answer_key.json), so it also
catches hand edits that break the data. Exits non-zero if any check fails.
"""
import csv
import email
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config  # noqa: E402
from reference_data import ALL_CARRIERS, HOLIDAYS, OPEN_STATUSES, STATUSES, UNTRACKED_CARRIERS  # noqa: E402
import tracking  # noqa: E402

EXPECTED_COLUMNS = [
    "order_id", "order_date", "customer_name", "company", "email", "customer_po", "items",
    "ship_date", "carrier", "tracking_number", "status", "est_delivery", "notes",
]
DATA_START = date(2026, 6, 1)
EMAIL_START, EMAIL_END = date(2026, 11, 17), date(2026, 11, 20)
ORDER_ID = re.compile(r"^SO-\d{5}$")
ITEM = re.compile(r"^[A-Z0-9-]+ .+ x\d+$")


class Checker:
    def __init__(self):
        self.errors = []

    def check(self, ok, msg):
        if not ok:
            self.errors.append(msg)
        return ok


def _d(s):
    return date.fromisoformat(s) if s else None


def _business(d):
    return d.weekday() < 5 and d not in HOLIDAYS


def check_orders(c, rows, as_of):
    c.check(list(rows[0].keys()) == EXPECTED_COLUMNS, f"CSV columns are {list(rows[0].keys())}")
    c.check(70 <= len(rows) <= 80, f"expected about 75 orders, found {len(rows)}")

    ids = [r["order_id"] for r in rows]
    c.check(len(set(ids)) == len(ids), "duplicate order IDs")
    prev = None
    for r in rows:
        oid = r["order_id"]
        c.check(ORDER_ID.match(oid), f"{oid}: bad order ID format")
        od, sd, ed = _d(r["order_date"]), _d(r["ship_date"]), _d(r["est_delivery"])
        if prev:
            c.check(od >= prev, f"{oid}: order IDs are not in date order")
        prev = od
        c.check(DATA_START <= od <= as_of, f"{oid}: order date {od} outside {DATA_START}..{as_of}")
        for label, d in (("order", od), ("ship", sd), ("delivery", ed)):
            if d:
                c.check(_business(d), f"{oid}: {label} date {d} is a weekend or holiday")
        if sd:
            c.check(sd >= od, f"{oid}: ships before it was ordered")
            c.check(sd <= as_of, f"{oid}: ship date {sd} is after the as-of date")
        if sd and ed:
            c.check(ed >= sd, f"{oid}: delivery before ship date")
        qty_by_sku = {}
        for item in r["items"].split("; "):
            if c.check(ITEM.match(item), f"{oid}: item not in 'SKU description xQTY' form: {item!r}"):
                qty_by_sku[item.split(" ", 1)[0]] = int(item.rsplit(" x", 1)[1])
        for left in ("EB-10L", "EB-12L"):
            right = left[:-1] + "R"
            c.check(qty_by_sku.get(left) == qty_by_sku.get(right),
                    f"{oid}: {left}/{right} quantities don't pair up")
        if any(s.startswith("AX-") for s in qty_by_sku):
            c.check(r["carrier"] not in ("UPS", "FedEx"), f"{oid}: axles can't ship by parcel")

        # Status must agree with the dates as of the snapshot.
        st, carrier, trk, notes = r["status"], r["carrier"], r["tracking_number"], r["notes"]
        c.check(st in STATUSES, f"{oid}: unknown status {st!r}")
        if carrier:
            c.check(carrier in ALL_CARRIERS, f"{oid}: unknown carrier {carrier!r}")
        if st == "Delivered":
            c.check(sd and ed and ed <= as_of, f"{oid}: Delivered but dates don't show it")
        elif st == "In Transit":
            c.check(sd and ed and ed > as_of, f"{oid}: In Transit needs a ship date and a future ETA")
        elif st == "Out for Delivery":
            c.check(sd and ed == as_of, f"{oid}: Out for Delivery should be due on {as_of}")
        elif st == "Shipped":
            c.check(sd == as_of, f"{oid}: Shipped (label created) should have shipped {as_of}")
        elif st == "Delayed":
            c.check(sd and notes, f"{oid}: Delayed needs a ship date and a reason")
            c.check(not ed or ed > as_of, f"{oid}: Delayed with a past ETA")
        elif st == "Backordered":
            c.check(not sd and re.search(r"expected|ETA", notes),
                    f"{oid}: Backordered needs no ship date and an expected date in notes")
        elif st == "Partially Shipped":
            c.check(sd and "Backordered:" in notes,
                    f"{oid}: Partially Shipped needs a ship date and the backordered items in notes")
        elif st == "Processing":
            c.check(not sd, f"{oid}: Processing but has a ship date")
        elif st == "Cancelled":
            c.check(not sd and "Cancelled" in notes, f"{oid}: Cancelled needs no ship date and a note")
        if st in OPEN_STATUSES:
            c.check(od >= date(2026, 10, 1), f"{oid}: open order from before October looks stale")

        # Tracking numbers match their carrier.
        if sd and carrier and carrier not in UNTRACKED_CARRIERS:
            c.check(tracking.is_valid(carrier, trk), f"{oid}: bad {carrier} tracking {trk!r}")
        else:
            c.check(trk == "", f"{oid}: has tracking but no shipment from a tracked carrier")

    trks = [r["tracking_number"] for r in rows if r["tracking_number"]]
    c.check(len(set(trks)) == len(trks), "duplicate tracking numbers")

    # Customers: about 25 companies, each contact email belongs to one company,
    # PO numbers unique within a company.
    companies = {r["company"] for r in rows}
    c.check(23 <= len(companies) <= 27, f"expected about 25 customers, found {len(companies)}")
    email_company = defaultdict(set)
    pos = Counter()
    for r in rows:
        email_company[r["email"]].add(r["company"])
        if r["customer_po"]:
            pos[(r["company"], r["customer_po"])] += 1
    for addr, comps in email_company.items():
        c.check(len(comps) == 1, f"{addr} is listed under several companies: {comps}")
    for (comp, po), n in pos.items():
        c.check(n == 1, f"{comp} PO {po} used {n} times")

    statuses = Counter(r["status"] for r in rows)
    c.check(statuses["Delivered"] / len(rows) >= 0.6, "most orders should be Delivered")
    for st in ("In Transit", "Delayed", "Backordered", "Partially Shipped"):
        c.check(statuses[st] >= 2, f"want at least 2 {st} orders, found {statuses[st]}")
    internal = sum(config.INTERNAL_NOTE_PREFIX in r["notes"] for r in rows)
    c.check(internal >= 2, f"want at least 2 orders with internal-only notes, found {internal}")
    return statuses, companies


def load_emails(c):
    emails = {}
    for path in sorted(config.EMAILS_DIR.glob("email_*.txt")):
        msg = email.message_from_string(path.read_text(encoding="utf-8"))
        sent = parsedate_to_datetime(msg["Date"])
        c.check(msg["From"] and msg["Subject"] is not None, f"{path.name}: missing headers")
        c.check(EMAIL_START <= sent.date() <= EMAIL_END, f"{path.name}: dated {sent.date()}")
        c.check(sent.date() <= config.AS_OF_DATE, f"{path.name}: dated after the as-of date")
        addr = email.utils.parseaddr(msg["From"])[1].lower()
        emails[path.name] = {"from": addr, "text": msg["Subject"] + "\n" + msg.get_payload()}
    c.check(len(emails) == 22, f"expected 22 emails, found {len(emails)}")
    return emails


def check_answer_key(c, key, rows, emails, as_of):
    by_id = {r["order_id"]: r for r in rows}
    on_file = {r["email"].lower() for r in rows}
    open_by_email = Counter(r["email"].lower() for r in rows if r["status"] in OPEN_STATUSES)

    c.check(key["as_of_date"] == as_of.isoformat(), "answer key as-of date differs from config")
    entries = key["emails"]
    c.check(sorted(e["file"] for e in entries) == sorted(emails), "answer key and email files differ")
    per_scenario = Counter(e["scenario"] for e in entries)
    c.check(sorted(per_scenario) == list(range(1, 12)) and set(per_scenario.values()) == {2},
            f"want 2 emails for each of 11 scenarios, got {dict(per_scenario)}")

    for e in entries:
        f = e["file"]
        mail = emails.get(f)
        if not c.check(mail is not None, f"{f}: in answer key but not on disk"):
            continue
        c.check(mail["from"] == e["from"].lower(), f"{f}: sender differs from answer key")
        c.check(e["sender_on_file"] == (mail["from"] in on_file), f"{f}: sender_on_file is wrong")
        c.check(set(e["primary_order_ids"]) <= set(e["expected_order_ids"]),
                f"{f}: primary orders not among expected orders")
        c.check(not e["needs_person"] or e["person_reason"], f"{f}: needs_person without a reason")
        missing = [oid for oid in e["expected_order_ids"] if oid not in by_id]
        for oid in missing:
            c.check(False, f"{f}: expected order {oid} not in orders.csv")
        for oid in e["nonexistent_ids"]:
            c.check(oid not in by_id, f"{f}: {oid} is supposed to not exist, but it does")
        # Every order ID written in the email must exist, unless it's a deliberate dud.
        for oid in re.findall(r"SO-\d{5}", mail["text"]):
            c.check(oid in by_id or oid in e["nonexistent_ids"],
                    f"{f}: mentions {oid}, which is not in orders.csv")

        # Each scenario's premise must hold in the data.
        sender, s = mail["from"], e["scenario"]
        if s == 2:
            c.check(open_by_email[sender] == 1, f"{f}: scenario 2 needs exactly one open order "
                                                f"for the sender, found {open_by_email[sender]}")
        if s == 3:
            c.check(open_by_email[sender] >= 2, f"{f}: scenario 3 needs several open orders")
        if s in (2, 3):
            c.check(not re.search(r"SO-\d{5}", mail["text"]), f"{f}: should contain no order ID")
        if s == 6:
            c.check(not any(oid in mail["text"] for oid in e["expected_order_ids"]),
                    f"{f}: scenario 6 email shouldn't contain the correct order ID")
        if s == 7:
            c.check(not e["sender_on_file"], f"{f}: scenario 7 sender should not be on file")
        if s == 10:
            c.check(not e["expected_order_ids"] and not e["sender_on_file"],
                    f"{f}: scenario 10 should match nothing")
        if missing:
            continue  # the remaining checks need the orders to exist
        if s == 8:
            c.check(all(by_id[o]["status"] == "Delivered" for o in e["primary_order_ids"]),
                    f"{f}: scenario 8 order should show Delivered")
        if e["expected_order_ids"] and e["sender_on_file"]:
            companies = {by_id[o]["company"] for o in e["expected_order_ids"]}
            sender_companies = {r["company"] for r in rows if r["email"].lower() == sender}
            c.check(companies <= sender_companies, f"{f}: expected orders belong to another company")
    return Counter(e["needs_person"] for e in entries)


def check_price_list(c, as_of):
    """Every catalog SKU priced once; breaks go down as quantity goes up; list is current."""
    from reference_data import CATALOG
    if not c.check(config.PRICE_LIST_CSV.exists(), "price_list.csv is missing"):
        return 0
    with open(config.PRICE_LIST_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    skus = [r["sku"] for r in rows]
    c.check(sorted(skus) == sorted(CATALOG), "price list SKUs differ from the catalog")
    for r in rows:
        sku = r["sku"]
        prices = [r["list_price"], r["break1_price"], r["break2_price"]]
        c.check(all(re.fullmatch(r"\d+\.\d{2}", p) for p in prices), f"{sku}: price not in 0.00 form")
        p = [float(x) for x in prices]
        c.check(p[0] > p[1] > p[2] > 0, f"{sku}: break prices must go down")
        c.check(0 < int(r["break1_qty"]) < int(r["break2_qty"]), f"{sku}: break quantities must go up")
        c.check(r["description"] == CATALOG[sku]["desc"], f"{sku}: description differs from catalog")
        c.check(_d(r["effective"]) <= as_of <= _d(r["valid_through"]), f"{sku}: price not current")
    return len(rows)


def validate():
    c = Checker()
    as_of = config.AS_OF_DATE
    with open(config.ORDERS_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    statuses, companies = check_orders(c, rows, as_of)
    emails = load_emails(c)
    key = json.loads(config.ANSWER_KEY_JSON.read_text(encoding="utf-8"))
    needs = check_answer_key(c, key, rows, emails, as_of)
    n_prices = check_price_list(c, as_of)
    print(f"Price list: {n_prices} SKUs")

    print(f"As of {as_of}: {len(rows)} orders, {len(companies)} customers, {len(emails)} emails")
    print("Statuses: " + ", ".join(f"{s} {n}" for s, n in statuses.most_common()))
    print(f"Needs person: {needs[True]} of {needs[True] + needs[False]} emails")
    if c.errors:
        print(f"\n{len(c.errors)} problem(s):")
        for err in c.errors:
            print("  - " + err)
        return False
    print("All checks passed.")
    return True


if __name__ == "__main__":
    sys.exit(0 if validate() else 1)

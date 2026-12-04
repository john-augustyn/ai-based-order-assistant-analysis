"""Deterministic price lookup for pricing questions.

Finds the price-list rows an email is probably asking about and decides whether
the question can be answered automatically. Claude only ever quotes from the rows
found here, and guardrails.py blocks any other amount in the reply.

Still goes to a person (decisions of 2026-12-03): items not on the price list,
unverified senders and an expired price list. Accounts with contract pricing and very
large quantities are handed off to sales instead: the reply quotes nothing, says sales
will follow up, and needs no approval (decision 2026-12-04). Price negotiation is
caught by escalation.py and handed off the same way.
"""
import csv
import re
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation
from functools import lru_cache

import config

PRICING_RE = re.compile(
    r"\bprices?\b|\bpricing\b|how much|\bper (?:foot|ft|each|piece|box|case|roll)\b"
    r"|\bquote\b|\bcost(?:s|ing)? (?:me|us)\b|\$\s?\d", re.I)

# Words that say nothing about which product is meant.
_STOP = {"the", "and", "for", "with", "x", "in", "of", "to", "a", "an", "on", "box", "case",
         "pair", "roll", "ft", "lb", "led", "12v", "your", "you", "we", "i", "need", "price",
         "what", "s", "is", "it", "my", "our", "about", "how", "much", "per", "each", "if",
         "that", "this", "are", "do", "can", "any", "at", "or", "them", "those", "some"}

_QTY_RE = re.compile(
    r"(?:\b(?:take|order|need|buy|get|about|around|qty|quantity|of)\s+)?"
    r"\b(\d{1,5})(?:\s*(?:-|to)\s*(\d{1,5}))?\s*"
    r"(ft|feet|foot|pcs|pieces|each|ea|boxes|box|cases|rolls|pairs|kits|sets|units|of)\b", re.I)


@dataclass(frozen=True)
class PriceRow:
    sku: str
    description: str
    unit: str
    list_price: str
    breaks: tuple          # ((min_qty, price), (min_qty, price))
    valid_through: date

    def amounts(self):
        return {Decimal(self.list_price)} | {Decimal(p) for _, p in self.breaks}

    def to_dict(self):
        return {"sku": self.sku, "description": self.description, "unit": self.unit,
                "list_price": self.list_price,
                "quantity_breaks": [{"min_qty": q, "price": p} for q, p in self.breaks],
                "valid_through": self.valid_through.isoformat()}


@dataclass
class PricingInfo:
    is_pricing_question: bool = False
    rows: list = field(default_factory=list)      # PriceRows Claude may quote from
    quantity: int | None = None                   # largest quantity the email mentions
    person_reasons: list = field(default_factory=list)
    handoffs: list = field(default_factory=list)  # passed to sales; reply needs no approval

    @property
    def allowed_amounts(self):
        return set().union(*(r.amounts() for r in self.rows)) if self.rows else set()


@lru_cache(maxsize=None)
def load_price_list(path=None):
    with open(path or config.PRICE_LIST_CSV, newline="", encoding="utf-8") as f:
        return tuple(
            PriceRow(sku=r["sku"], description=r["description"], unit=r["unit"],
                     list_price=r["list_price"],
                     breaks=((int(r["break1_qty"]), r["break1_price"]),
                             (int(r["break2_qty"]), r["break2_price"])),
                     valid_through=date.fromisoformat(r["valid_through"]))
            for r in csv.DictReader(f))


def _tokens(text):
    """Product-describing tokens: '3/4"' and '3/4in' both become '3/4'; '-8' stays '-8'."""
    text = text.lower().replace('"', "in ").replace("”", "in ")
    out = set()
    for t in re.findall(r"-?[a-z0-9/#.]+(?:-[a-z0-9]+)*", text):
        t = t.strip(".")
        if re.fullmatch(r"-?\d+(?:/\d+)?in", t):
            t = t[:-2]
        if t.endswith("s") and len(t) > 3 and not t.endswith("ss"):
            t = t[:-1]
        if t and t not in _STOP:
            out.add(t)
    return out


def _quantity(text):
    qtys = []
    for m in _QTY_RE.finditer(text):
        low, high = int(m.group(1)), m.group(2)
        qtys.append(int(high) if high else low)
    return max(qtys) if qtys else None


def find_rows(text, prefer_skus=(), limit=6):
    """Rows the text most likely asks about: SKU codes first, then description overlap.

    Each sentence is matched on its own, so an email asking about two products finds
    both. Within a sentence, the best-scoring rows (2+ shared words) are kept; ties are
    kept too and Claude picks. Items the sender bought before only break ties.
    """
    price_list = load_price_list()
    upper = text.upper()
    by_code = [r for r in price_list if re.search(rf"(?<![\w-]){re.escape(r.sku)}(?![\w-])", upper)]
    if by_code:
        return by_code[:limit]
    found = []
    for sentence in re.split(r"[.?!\n]+", text):
        words = _tokens(sentence)
        scored = [(len(words & _tokens(r.description)), r.sku in prefer_skus, r) for r in price_list]
        scored = [s for s in scored if s[0] >= 2]
        if not scored:
            continue
        best = max(s[:2] for s in scored)
        found += [r for *score, r in scored if tuple(score) == best and r not in found]
    return found[:limit]


def lookup(email, match, book):
    text = email.text
    info = PricingInfo(is_pricing_question=bool(PRICING_RE.search(text)))
    if not info.is_pricing_question:
        return info
    info.quantity = _quantity(text)
    bought = {sku for o in book.by_company.get(match.company, []) for sku, _, _ in o.items}
    rows = find_rows(text, prefer_skus=bought)

    if not rows:
        info.person_reasons.append("Pricing question about an item not on the price list")
        return info
    if not match.verified:
        info.person_reasons.append("Pricing question from a sender who isn't verified")
        return info
    if match.company in config.CONTRACT_PRICING_ACCOUNTS:
        info.handoffs.append(f"{match.company} may have contract pricing: pass to sales")
        return info
    if any(book.as_of > r.valid_through for r in rows):
        info.person_reasons.append("The price list has expired; prices need confirming")
        return info
    if info.quantity and all(info.quantity > 2 * r.breaks[-1][0] for r in rows):
        info.handoffs.append(
            f"Large quantity ({info.quantity}) beyond the price list's breaks: pass to sales")
        return info
    info.rows = rows
    return info


def parse_amount(s):
    try:
        return Decimal(s.replace(",", ""))
    except InvalidOperation:
        return None

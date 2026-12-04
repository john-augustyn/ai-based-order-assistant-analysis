"""Deterministic first pass: who sent the email and which orders it could be about.

This never guesses between orders. It collects evidence (order IDs, PO numbers,
tracking numbers, sender, company name) and builds the candidate list that
Claude chooses from. Claude is never shown orders outside that list, and orders
belonging to a different customer than the sender are kept out of it.
"""
import re
from dataclasses import dataclass, field
from datetime import date, timedelta

import config

ORDER_ID_RE = re.compile(r"\bSO[\s-]?(\d{5})\b", re.I)
# A bare 5-digit number right after "order" / "order #" / "order no."
BARE_ORDER_RE = re.compile(r"\border\s*(?:#|no\.?|number)?\s*:?\s*#?\s*(\d{5})\b", re.I)

# How sure we are that the sender is who they say they are.
ON_FILE = "on_file"              # address appears on the customer's orders
SAME_DOMAIN = "same_domain"      # new person at a customer's email domain
NAMED_COMPANY = "named_company"  # unknown address that names a customer company
UNKNOWN = "unknown"


@dataclass
class MatchResult:
    sender_identity: str
    company: str | None
    explicit: dict = field(default_factory=dict)     # order_id -> how the email referenced it
    corrected: dict = field(default_factory=dict)    # number as written -> real order_id
    unknown_ids: list = field(default_factory=list)  # order numbers that don't exist
    foreign: list = field(default_factory=list)      # referenced orders of a different company
    candidates: list = field(default_factory=list)   # Orders Claude may choose from
    pricing: object = None                           # pricing.PricingInfo, set by the pipeline
    handoffs: list = field(default_factory=list)     # requests passed to sales (pipeline)
    call_request: bool = False                       # customer asked for a call (pipeline)
    lookback_from: date | None = None                # older orders included back to this date

    @property
    def verified(self):
        """True if order details may go in the reply to this sender."""
        return self.sender_identity in (ON_FILE, SAME_DOMAIN)

    @property
    def candidate_ids(self):
        return [o.order_id for o in self.candidates]

    def evidence_for(self, order_id):
        if order_id in self.explicit:
            return self.explicit[order_id]
        for written, real in self.corrected.items():
            if real == order_id:
                return f"probable typo: email says {written}"
        return "order on the sender's account (not mentioned explicitly)"


def _norm(text):
    return re.sub(r"[^a-z0-9 ]+", " ", text.lower())


def _company_named_in(text, companies):
    """Return the company whose name appears in the text, if exactly one does."""
    t = f" {' '.join(_norm(text).split())} "
    hits = set()
    for company in companies:
        words = [w for w in _norm(company).split() if w not in ("co", "inc", "llc", "the")]
        for n in (len(words), 2):
            if n >= 2 and f" {' '.join(words[:n])} " in t:
                hits.add(company)
    return hits.pop() if len(hits) == 1 else None


def _near_miss(written, order_id):
    """True if `written` is order_id's number with one wrong or two swapped adjacent digits."""
    real = order_id.split("-")[1]
    if len(written) != len(real) or written == real:
        return False
    diffs = [i for i, (a, b) in enumerate(zip(written, real)) if a != b]
    if len(diffs) == 1:
        return True
    i, j = diffs if len(diffs) == 2 else (0, 0)
    return j == i + 1 and written[i] == real[j] and written[j] == real[i]


_MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
           "september", "october", "november", "december"]
_MONTH_RE = re.compile(r"\b(?:back in|in|from|since|during|our|the|last|early|late|mid-?)\s+("
                       + "|".join(m[:3] + rf"(?:{m[3:]})?" for m in _MONTHS) + r")\b", re.I)


def lookback_start(text, as_of):
    """The first day of the earliest month the email refers to ("our August order",
    "back in July"), if that is before the usual window; else None. At most a year back."""
    starts = []
    for m in _MONTH_RE.finditer(text):
        month = next(i for i, name in enumerate(_MONTHS, 1) if name.startswith(m.group(1).lower()[:3]))
        year = as_of.year if month <= as_of.month else as_of.year - 1
        starts.append(date(year, month, 1))
    cutoff = as_of - timedelta(days=config.RECENT_ORDER_DAYS)
    earliest = min(starts, default=None)
    return earliest if earliest and earliest < cutoff else None


def match(email, book):
    text = email.text
    result = MatchResult(sender_identity=UNKNOWN, company=None)

    # 1. Who is this?
    company = book.company_of_email(email.sender)
    if company:
        result.sender_identity, result.company = ON_FILE, company
    elif "@" in email.sender and email.sender.split("@")[1] in book.domain_to_company:
        result.sender_identity = SAME_DOMAIN
        result.company = book.domain_to_company[email.sender.split("@")[1]]
    else:
        named = _company_named_in(text, book.by_company)
        if named:
            result.sender_identity, result.company = NAMED_COMPANY, named

    # 2. What does the email reference?
    referenced = {}  # order_id -> evidence
    numbers = {m for m in ORDER_ID_RE.findall(text)} | {m for m in BARE_ORDER_RE.findall(text)}
    for num in sorted(numbers):
        oid = f"SO-{num}"
        if oid in book.by_id:
            referenced[oid] = "order ID in email"
        else:
            result.unknown_ids.append(oid)
    lowered = text.lower()
    for po, order in book.by_po.items():
        if re.search(rf"(?<![\w-]){re.escape(po)}(?![\w-])", lowered):
            referenced.setdefault(order.order_id, f"customer PO {order.customer_po} in email")
    for trk, order in book.by_tracking.items():
        if trk in text:
            referenced.setdefault(order.order_id, "tracking number in email")

    # An unknown sender who quotes an order still tells us the company, but stays unverified.
    # If the quoted orders belong to more than one company, no company is identified and
    # none of them is shown to Claude.
    if result.company is None and referenced:
        companies = {book.by_id[o].company for o in referenced}
        if len(companies) == 1:
            result.company = companies.pop()
        else:
            result.foreign.extend(referenced)
            referenced = {}

    for oid, evidence in referenced.items():
        if result.company and book.by_id[oid].company != result.company:
            result.foreign.append(oid)  # never show another customer's order
        else:
            result.explicit[oid] = evidence

    # 3. Typos: an order number that doesn't exist but is one slip away from one of
    #    the sender's own orders. Only within the sender's company, never across customers.
    if result.company:
        own = [o.order_id for o in book.by_company[result.company]]
        for oid in result.unknown_ids:
            near = [real for real in own if _near_miss(oid.split("-")[1], real)]
            if len(near) == 1:
                result.corrected[oid.split("-")[1]] = near[0]

    # 4. Candidates: what was referenced, plus the company's open and recent orders.
    #    "Recent" reaches back further when the email names an older month.
    chosen = list(result.explicit) + list(result.corrected.values())
    if result.company:
        cutoff = book.as_of - timedelta(days=config.RECENT_ORDER_DAYS)
        result.lookback_from = lookback_start(text, book.as_of)
        cutoff = min(cutoff, result.lookback_from or cutoff)
        for o in sorted(book.by_company[result.company], key=lambda o: o.order_date, reverse=True):
            if (o.is_open or o.order_date >= cutoff) and o.order_id not in chosen:
                chosen.append(o.order_id)
    result.candidates = [book.by_id[oid] for oid in dict.fromkeys(chosen)]
    return result

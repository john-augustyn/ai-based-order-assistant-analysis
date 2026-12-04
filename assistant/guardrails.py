"""Checks applied to every draft after it is written, whoever wrote it.

A draft is "blocked" when it must not go out even after a quick review:
it mentions another customer's order or repeats staff-only notes.
"""
import re

from .pricing import parse_amount

# A dollar amount: "$5.40", "$ 1,849.00", "$20". Also "5.40/ft" or "5.40 per foot".
_AMOUNT_RE = re.compile(
    r"\$\s?(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)"
    r"|\b(?<!\$)(\d+\.\d{2})(?=\s*(?:/|per\s)\s*(?:ft|foot|each|ea|box|case|roll|pair|kit|set)\b)",
    re.I)


def _amounts(text):
    return [m.group(1) or m.group(2) for m in _AMOUNT_RE.finditer(text)]


# Phrases that only ever come from staff-only notes.
SENSITIVE_PHRASES = ("past due", "credit hold", "credit limit", "over limit", "do not mention")


def _shingles(text, n=4):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def check(draft, email, match, book):
    """Return (draft, issues, blocked). The draft is corrected where that is safe."""
    issues, blocked = [], False
    allowed = set(match.candidate_ids)

    # Every order the assistant may use must belong to the sender's company, at all times
    # (business rule 2026-12-04). The matcher already ensures this; this is the backstop.
    for o in match.candidates:
        if o.company != match.company:
            issues.append(f"{o.order_id} belongs to {o.company}, not the sender's company")
            blocked = True

    # Claude may only pick orders it was shown.
    for field in ("matched_order_ids", "primary_order_ids"):
        bad = [oid for oid in draft[field] if oid not in allowed]
        if bad:
            issues.append(f"Dropped {field} not among the candidates: {', '.join(bad)}")
            draft[field] = [oid for oid in draft[field] if oid in allowed]
    draft["matched_order_ids"] = list(dict.fromkeys(
        draft["matched_order_ids"] + draft["primary_order_ids"]))

    reply = f"{draft['reply_subject']}\n{draft['reply_body']}"

    # The reply may mention only the chosen orders and numbers the customer wrote. Repeating
    # a number the customer wrote is allowed even if it is another company's order
    # (match.foreign): Claude is never shown those orders, so it can't give their details.
    # A mention of one of the sender's own candidate orders is added to the matched orders
    # (the rep sees it) instead of blocking the draft. Anything else blocks it.
    written_by_customer = (set(match.unknown_ids) | {f"SO-{n}" for n in match.corrected}
                           | set(match.explicit) | set(match.foreign))
    for oid in sorted(set(re.findall(r"\bSO-\d{5}\b", reply))):
        if oid in draft["matched_order_ids"] or oid in written_by_customer:
            continue
        if oid in allowed:
            draft["matched_order_ids"].append(oid)
            issues.append(f"Reply also mentions the customer's order {oid}; added to the matched orders")
        else:
            issues.append(f"Reply mentions {oid}, which is not one of the matched orders")
            blocked = True

    # Staff-only notes must never reach the customer.
    reply_shingles = _shingles(reply)
    for o in match.candidates:
        if o.internal_notes and _shingles(o.internal_notes) & reply_shingles:
            issues.append(f"Reply repeats the internal note on {o.order_id}")
            blocked = True
    for phrase in SENSITIVE_PHRASES:
        if phrase in reply.lower():
            issues.append(f"Reply contains sensitive phrase {phrase!r}")
            blocked = True

    # Unverified senders get no order details: no tracking numbers, no order IDs
    # beyond ones they wrote themselves.
    if not match.verified:
        for o in match.candidates:
            if o.tracking_number and o.tracking_number in reply:
                issues.append(f"Reply to an unverified sender includes tracking for {o.order_id}")
                blocked = True
            if o.order_id in reply and o.order_id not in match.explicit:
                issues.append(f"Reply to an unverified sender names {o.order_id}")
                blocked = True

    # Prices: every amount in the reply must come from the price-list rows provided for
    # this email, or be an amount the customer wrote. Without rows, no amounts at all.
    # When a pricing request is handed off to sales, the reply goes out without approval,
    # so it may not repeat a price the customer proposed either.
    allowed = set(match.pricing.allowed_amounts) if match.pricing else set()
    if not match.handoffs:
        allowed |= {a for a in map(parse_amount, _amounts(email.text)) if a is not None}
    for raw in set(_amounts(reply)):
        amount = parse_amount(raw)
        if amount is not None and amount not in allowed:
            issues.append(f"Reply states ${raw}, which is not on the price list provided")
            blocked = True

    if re.search(r"\[[A-Z][A-Za-z ]+\]", reply):
        issues.append("Reply contains a [placeholder]")
        blocked = True
    return draft, issues, blocked


# ---------------------------------------------------------------- call acknowledgments

CALL_ACK_MAX_WORDS = 100
_DATE_RE = re.compile(
    r"\b\d{1,2}/\d{1,2}\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{1,2}\b"
    r"|\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b", re.I)


def call_ack_problems(draft, match):
    """Why a call acknowledgment can't go out automatically ([] = it can).

    Decision 2026-12-04: when a customer asks for a call, the reply is a short note that a
    call is coming, with no order details; if no one approves it within one business hour,
    it may be sent. Only a draft that passes these checks is marked for that.
    """
    body = draft["reply_body"]
    problems = []
    if not match.verified:
        problems.append("sender isn't verified")
    if len(body.split()) > CALL_ACK_MAX_WORDS:
        problems.append(f"longer than {CALL_ACK_MAX_WORDS} words")
    opening = " ".join(body.split("\n\n")[:2]).lower()  # greeting + first paragraph
    if "call" not in opening:
        problems.append("doesn't say up front that a call is coming")
    if re.search(r"\bSO-?\d{5}\b", body, re.I):
        problems.append("names an order number")
    if any(o.tracking_number and o.tracking_number in body for o in match.candidates):
        problems.append("includes a tracking number")
    if _amounts(body):
        problems.append("states a price")
    if _DATE_RE.search(body):
        problems.append("states a date or day")
    return problems

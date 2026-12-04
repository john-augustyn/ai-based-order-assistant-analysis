"""Deterministic reasons an email needs a person, whatever Claude decides.

These are requests an order-status assistant must not grant on its own.
Claude can add reasons (an angry tone, an order change it understood);
these rules make sure the obvious ones are never missed.

Two kinds of result:
  rule_reasons     the draft goes to a person for approval
  handoff_reasons  the draft can go out on the rep's normal review, and the request is
                   passed to another team (sales) to act on (decision 2026-12-04)
"""
import re

from . import matcher

# Price negotiation and custom quotes: handed off to sales; the reply itself needs no
# approval (decision 2026-12-04, from the blind review). See handoff_reasons.
NEGOTIATION_RE = re.compile(
    r"\block in\b|\bcontract pric|\bbids?\b|\bdiscount|\bbetter (?:price|deal)|\bbeat\b"
    r"|\bmatch (?:their|that|the|a|this) price|\bcan you do \$|another supplier|\bcompetitor",
    re.I)

# A request to talk to someone. The reply is then a short call acknowledgment
# (decision 2026-12-04). Negations ("no need to call") are excluded in wants_call().
CALL_RE = re.compile(
    r"\bcall me\b|\bcall (?:us )?back\b|\bcall-?backs?\b|\bpromised (?:me |us )?a call"
    r"|\bphone call\b|\bgive (?:me|us) a (?:call|ring)\b"
    r"|\b(?:need|want|expect|get|request|like|have) a (?:phone )?call\b|\ba call from\b"
    r"|\b(?:someone|somebody|a manager|a person|a human|your manager|a rep) (?:to |should |needs to |)call\b"
    r"|\bpick up the phone\b|\bcall (?:my|our) (?:cell|office|shop)\b"
    r"|\b(?:talk|speak) (?:to|with) (?:a person|someone|somebody|a manager|a human|a real person|your manager)\b",
    re.I)
_NEGATION_RE = re.compile(r"(?:don'?t|do not|no need to|not|never|without a)\s+(?:\w+\s+){0,2}$", re.I)

# Product words that follow "replacement" when it names a part, not a request.
_PART_WORDS = (r"hydraulic|leveling|jack|legs?|parts?|kits?|bulbs?|lens(?:es)?|filters?|"
               r"cartridges?|motors?|switch(?:es)?|cylinders?")

RULES = [
    (r"\bRMA\b|\breturn (it|them|those|this)\b|send (it|them|those|this) back",
     "Return / RMA request"),
    # "warranty claim" is usually filed with the manufacturer; a claim against us still
    # mentions damage, credit or a replacement, which the other rules catch.
    (r"(?<!warranty )\bclaims?\b|\brefund\b|\bcredit for\b"
     r"|\breplacements?\b(?=\s*(?:[.?!,;\n]|for\b|sent\b|shipped\b|asap\b|right away\b|today\b|at no\b))"
     rf"|\b(?:send|ship|need|want|get)\b(?: \w+){{0,3}} (?:a |new |free )?replacements?\b(?! (?:{_PART_WORDS})\b)",
     "Claim, replacement or refund request"),
    (r"add me as a contact|update (our|my|the) (billing |shipping )?address|"
     r"new (billing|shipping) address|moved our (billing|shipping)",
     "Account change request"),
    # A request to cancel, not a mention of an order that was cancelled.
    (r"\bcancel\b|\bcancellation\b|\b(?:want|need|like|please|go ahead and)\b[^.?!\n]{0,25}\bcancell?ed\b",
     "Cancellation request"),
    (r"air ?freight|\bovernight\b|\bexpedite|another branch", "Expedite request"),
    (r"chargeback|passing that cost|at your cost|back[- ]?charge", "Cost or chargeback demand"),
    (r"ship (the|what)\b[^.?!\n]{0,40}\bnow\b|partial shipment|ship (it|them) separately",
     "Order change: partial shipment requested"),
    # Business decision 2026-12-04: a written confirmation that an order is complete, or an
    # acknowledgment of a PO, is a commitment; a person approves the draft before it goes out.
    (r"\backnowledg|confirm (?:receipt|you (?:got|received|have))|(?:the |this )?whole order"
     r"|(?:delivered|shipped|was) complete\b|everything (?:on|in) (?:the|our|my) order",
     "Asks us to confirm an order is complete or acknowledge a PO (a person approves the reply)"),
    # Business decision 2026-12-04 (blind review): when the customer is planning production
    # around our answer, a person confirms the details before the reply goes out.
    (r"\bproduction (?:schedule|plan|planning|run|meeting|build)s?\b|\bbuild schedule"
     r"|\bschedul\w* (?:our|the) (?:line|build|production)|\bplan(?:ning)? (?:our|the) (?:line|build|production)"
     r"|\bline schedule|\bproduction for next week",
     "Customer is planning production around this answer (a person confirms the details)"),
]
_COMPILED = [(re.compile(p, re.I), reason) for p, reason in RULES]

CALL_REASON = "Customer wants a phone call (short acknowledgment; a person makes the call)"


def wants_call(email):
    """True if the email asks for a phone call or to talk to someone."""
    text = email.text
    for m in CALL_RE.finditer(text):
        if not _NEGATION_RE.search(text[max(0, m.start() - 30):m.start()]):
            return True
    return False


def rule_reasons(email, match):
    reasons = [reason for pattern, reason in _COMPILED if pattern.search(email.text)]
    if wants_call(email):
        reasons.append(CALL_REASON)
    if match.foreign:
        reasons.append("Email references another customer's order: "
                       + ", ".join(match.foreign) + " (not shared)")
    if match.sender_identity in (matcher.NAMED_COMPANY, matcher.UNKNOWN) and match.candidates:
        reasons.append("Sender's address is not on the account; verify identity before "
                       "sharing order or billing details")
    # Business decision 2026-12-04: a new person at the customer's company (often referred
    # by a known contact) gets personal attention: a person sees the draft before it goes out.
    if match.sender_identity == matcher.SAME_DOMAIN:
        reasons.append("New contact at the customer's company (not yet on file): "
                       "personal attention, a person reviews the reply")
    return list(dict.fromkeys(reasons))


def handoff_reasons(email, match):
    """Requests passed to sales. They don't hold the reply back on their own."""
    if NEGOTIATION_RE.search(email.text):
        return ["Price negotiation or custom quote: pass to sales"]
    return []

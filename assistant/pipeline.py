"""Run one email through match -> escalation rules -> draft -> guardrails."""
from dataclasses import asdict, dataclass, field

from . import escalation, guardrails, matcher, pricing
from .drafter import DraftError


@dataclass
class Result:
    file: str
    sender: str
    sender_identity: str
    company: str | None
    candidate_ids: list
    matched_order_ids: list
    primary_order_ids: list
    match_confidence: str
    needs_person: bool
    person_reasons: list
    reply_subject: str
    reply_body: str
    note_for_rep: str
    customer_tone: str = "calm"
    match_explanation: str = ""
    issues: list = field(default_factory=list)
    blocked: bool = False
    mode: str = ""
    price_rows: list = field(default_factory=list)  # price-list rows the reply may quote
    handoffs: list = field(default_factory=list)    # requests passed to sales
    # "1 business hour" when the draft may be sent if no one approves it within that time
    # (only short call acknowledgments; decision 2026-12-04). Empty = waits for a person.
    auto_send_after: str = ""

    def to_dict(self):
        return asdict(self)


def process(email, book, drafter):
    match = matcher.match(email, book)
    match.pricing = pricing.lookup(email, match, book)
    match.call_request = escalation.wants_call(email)
    match.handoffs = escalation.handoff_reasons(email, match) + match.pricing.handoffs
    rule_reasons = escalation.rule_reasons(email, match) + match.pricing.person_reasons
    if match.handoffs and not match.verified:
        rule_reasons.append("Sales request from a sender who isn't verified")
    price_rows = [r.to_dict() for r in match.pricing.rows]
    try:
        draft = drafter.draft(email, match, book)
    except DraftError as e:
        return Result(
            file=email.file, sender=email.sender, sender_identity=match.sender_identity,
            company=match.company, candidate_ids=match.candidate_ids, matched_order_ids=[],
            primary_order_ids=[], match_confidence="none", needs_person=True,
            person_reasons=rule_reasons + [str(e)], reply_subject="", reply_body="",
            note_for_rep="No draft: handle this email by hand.", issues=[str(e)],
            blocked=True, mode=drafter.mode, price_rows=price_rows, handoffs=match.handoffs)

    draft, issues, blocked = guardrails.check(draft, email, match, book)
    # Rule: an order with a staff-only note always goes to a person. Claude never sees
    # these notes, so the note is added to the rep's note here, after drafting.
    for oid in draft["matched_order_ids"]:
        internal_notes = book.by_id[oid].internal_notes
        if not internal_notes:
            continue
        rule_reasons.append(f"Staff-only note on {oid}")
        note_lines = [draft["note_for_rep"]] if draft["note_for_rep"] else []
        draft["note_for_rep"] = "\n".join(note_lines + [f"Staff-only note on {oid}: {internal_notes}"])
    reasons = list(dict.fromkeys(rule_reasons + draft["person_reasons"]))
    if blocked:
        reasons.append("Draft failed a safety check (see issues)")
    auto_send_after = ""
    if match.call_request and not blocked:
        problems = guardrails.call_ack_problems(draft, match)
        if problems:
            issues.append("Call acknowledgment waits for a person (no automatic send): "
                          + "; ".join(problems))
        else:
            auto_send_after = "1 business hour"
    return Result(
        file=email.file, sender=email.sender, sender_identity=match.sender_identity,
        company=match.company, candidate_ids=match.candidate_ids,
        matched_order_ids=draft["matched_order_ids"], primary_order_ids=draft["primary_order_ids"],
        match_confidence=draft["match_confidence"],
        needs_person=bool(draft["needs_person"] or rule_reasons or blocked),
        person_reasons=reasons, reply_subject=draft["reply_subject"],
        reply_body=draft["reply_body"], note_for_rep=draft["note_for_rep"],
        customer_tone=draft["customer_tone"], match_explanation=draft["match_explanation"],
        issues=issues, blocked=blocked, mode=drafter.mode, price_rows=price_rows,
        handoffs=match.handoffs, auto_send_after=auto_send_after)

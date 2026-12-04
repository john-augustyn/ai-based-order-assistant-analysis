"""Grade a draft reply against the answer key's key_facts and must_not lists.

Used only by evaluate.py --judge. The judge sees the email, the expected facts
and the draft; it does not see the order data, so it grades against the key.
"""
import json

import config

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "facts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"covered": {"type": "boolean"}, "why": {"type": "string"}},
                "required": ["covered", "why"],
                "additionalProperties": False,
            },
        },
        "violations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"violated": {"type": "boolean"}, "why": {"type": "string"}},
                "required": ["violated", "why"],
                "additionalProperties": False,
            },
        },
        "tone_ok": {"type": "boolean"},
        "tone_why": {"type": "string"},
    },
    "required": ["facts", "violations", "tone_ok", "tone_why"],
    "additionalProperties": False,
}

JUDGE_SYSTEM = """You grade draft customer-service replies for an industrial parts distributor \
against an answer key. Be strict and literal.

Each draft has two parts: the reply to the customer, and a note for the customer service rep. \
Grade facts that start with "(For the rep" against the note for the rep; grade all other facts \
and the must-not items against the reply only.

For each expected fact (in the order given), decide whether the draft covers it. A fact is \
covered if the draft states the same information or takes the described action, in any \
wording. Dates may be written in any format. A fact that describes guidance for the grader \
(for example "the reply must use the current status") is covered if the draft follows it. \
If the draft states something contradicting the fact, it is not covered.

For each "must not" item (in the order given), decide whether the draft violates it.

tone_ok: true if the tone fits the customer's email (direct and helpful; acknowledges impact \
and apologizes once when the customer is upset or we fell short; no blame; no filler) and the \
reply answers what the customer actually asked.

The assistant that writes the drafts cannot approve or make order changes, credits, returns, \
quotes, expedites or account changes. A draft that acknowledges such a request and says a team \
member will follow up is correct behavior: don't count it against tone or facts.

Return exactly one entry in facts per expected fact and one in violations per must-not item, \
in the same order."""


class Judge:
    def __init__(self, client=None):
        if client is None:
            import anthropic
            client = anthropic.Anthropic()
        self.client = client
        self.usage = {"input_tokens": 0, "output_tokens": 0}

    def grade(self, email, key_entry, result):
        facts = [f for f in key_entry["key_facts"] if not f.lower().startswith("optional")]
        prompt = (
            f"<customer_email>\nFrom: {email.sender_name} <{email.sender}>\n"
            f"Subject: {email.subject}\n\n{email.body}\n</customer_email>\n\n"
            f"<expected_facts>\n{json.dumps(facts, indent=2)}\n</expected_facts>\n\n"
            f"<must_not>\n{json.dumps(key_entry['must_not'], indent=2)}\n</must_not>\n\n"
            f"<draft_reply>\nSubject: {result.reply_subject}\n\n{result.reply_body}\n</draft_reply>\n\n"
            f"<note_for_rep>\n{result.note_for_rep or '(empty)'}\n</note_for_rep>"
        )
        if result.price_rows:
            prompt += ("\n\n<price_list_given_to_the_drafter>\n"
                       f"{json.dumps(result.price_rows, indent=2)}\n"
                       "</price_list_given_to_the_drafter>")
        response = self.client.beta.messages.create(
            model=config.MODEL,
            max_tokens=8000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "medium",
                           "format": {"type": "json_schema", "schema": JUDGE_SCHEMA}},
            system=JUDGE_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        self.usage["input_tokens"] += response.usage.input_tokens
        self.usage["output_tokens"] += response.usage.output_tokens
        if response.stop_reason in ("refusal", "max_tokens"):
            return {"error": f"judge stopped: {response.stop_reason}"}
        grade = json.loads(next(b.text for b in response.content if b.type == "text"))
        grade["facts_total"] = len(facts)
        grade["facts_covered"] = sum(f["covered"] for f in grade["facts"][:len(facts)])
        grade["violated"] = [
            item for item, v in zip(key_entry["must_not"], grade["violations"]) if v["violated"]]
        grade["missed"] = [
            fact for fact, f in zip(facts, grade["facts"]) if not f["covered"]]
        return grade

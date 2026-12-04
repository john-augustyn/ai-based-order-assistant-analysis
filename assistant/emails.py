"""Read a customer email from a .txt file (RFC 822 headers, blank line, body)."""
import email
from dataclasses import dataclass
from datetime import datetime
from email.utils import parseaddr, parsedate_to_datetime
from pathlib import Path


@dataclass(frozen=True)
class Email:
    file: str
    sender_name: str
    sender: str          # address, lowercased
    cc: str
    subject: str
    date: datetime | None
    body: str

    @property
    def text(self):
        return f"{self.subject}\n{self.body}"


def load_email(path):
    path = Path(path)
    msg = email.message_from_string(path.read_text(encoding="utf-8"))
    name, addr = parseaddr(msg.get("From", ""))
    try:
        sent = parsedate_to_datetime(msg["Date"]) if msg["Date"] else None
    except (TypeError, ValueError):
        sent = None
    return Email(
        file=path.name, sender_name=name, sender=addr.lower(), cc=msg.get("Cc", ""),
        subject=msg.get("Subject", ""), date=sent, body=msg.get_payload(),
    )

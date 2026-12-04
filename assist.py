"""Draft replies to "where's my order?" emails.

    python assist.py data/emails/email_05.txt     one email, printed to the screen
    python assist.py --all                        every email in data/emails, saved to drafts/
    python assist.py --all --offline              same, with templates instead of Claude (free)

Nothing is ever sent. Each draft says whether a person needs to handle it and why.
"""
import argparse
import sys

import config
from assistant.drafter import ClaudeDrafter, OfflineDrafter, api_problem
from assistant.emails import load_email
from assistant.orders import OrderBook
from assistant.pipeline import process


def render(result, email):
    flag = "YES" if result.needs_person else "no"
    lines = [
        f"# Draft reply: {result.file}",
        "",
        f"- **From:** {email.sender_name} <{email.sender}> ({result.sender_identity.replace('_', ' ')})",
        f"- **Customer:** {result.company or 'not identified'}",
        f"- **Orders:** {', '.join(result.matched_order_ids) or 'none matched'}"
        + (f" (main: {', '.join(result.primary_order_ids)})"
           if result.primary_order_ids and result.primary_order_ids != result.matched_order_ids else "")
        + f" | confidence: {result.match_confidence}",
        f"- **Needs a person:** {flag}",
    ]
    lines += [f"  - {r}" for r in result.person_reasons]
    if result.auto_send_after:
        lines.append(f"- **Sends automatically** if no one approves it within {result.auto_send_after} "
                     "(call acknowledgment only; the call itself still needs a person)")
    lines += [f"- **Handoff to sales:** {h}" for h in result.handoffs]
    if result.blocked:
        lines.append("- **BLOCKED: do not send this draft as written.**")
    lines += [f"- **Issue:** {i}" for i in result.issues]
    if result.note_for_rep:
        lines.append(f"- **Note for rep:** {result.note_for_rep}")
    lines += ["", "---", "", f"**Subject:** {result.reply_subject}", "", result.reply_body, ""]
    return "\n".join(lines)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("emails", nargs="*", help="email .txt files")
    p.add_argument("--all", action="store_true", help=f"process every email in {config.EMAILS_DIR}")
    p.add_argument("--offline", action="store_true", help="use templates instead of Claude")
    args = p.parse_args(argv)

    paths = sorted(config.EMAILS_DIR.glob("*.txt")) if args.all else args.emails
    if not paths:
        p.error("give one or more email files, or --all")
    book = OrderBook.load()
    drafter = OfflineDrafter() if args.offline else ClaudeDrafter()

    if args.all:
        config.DRAFTS_DIR.mkdir(exist_ok=True)
    for path in paths:
        email = load_email(path)
        try:
            result = process(email, book, drafter)
        except Exception as e:
            problem = None if args.offline else api_problem(e)
            if problem is None:
                raise
            sys.exit(problem)
        text = render(result, email)
        if args.all:
            out = config.DRAFTS_DIR / f"{path.stem}.draft.md"
            out.write_text(text, encoding="utf-8")
            print(f"{result.file}: {', '.join(result.matched_order_ids) or 'no match':30} "
                  f"needs person: {'YES' if result.needs_person else 'no '}"
                  f"{'  BLOCKED' if result.blocked else ''}")
        else:
            print(text)
    if args.all:
        print(f"\nDrafts saved to {config.DRAFTS_DIR}")


if __name__ == "__main__":
    main()

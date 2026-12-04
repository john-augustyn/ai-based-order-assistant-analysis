"""Ridgeline Supply "where's my order?" assistant.

Pipeline for one email:
  1. matcher      - deterministic: who sent it, which orders it could be about
  2. escalation   - deterministic: requests a person must handle (quotes, returns, ...)
  3. drafter      - Claude (or an offline template) picks the orders and drafts a reply
  4. guardrails   - deterministic: drop orders Claude wasn't shown, block leaks of
                    internal notes or other customers' orders
Every draft is for a person to review; nothing is sent automatically.
"""

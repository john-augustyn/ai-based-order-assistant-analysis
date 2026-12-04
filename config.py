"""Project settings for the Ridgeline Supply order-status assistant.

Everything that would otherwise be hardcoded (today's date, file locations,
company details) lives here so the assistant and the data scripts agree.
"""
import os
from datetime import date
from pathlib import Path

# "Today" for the assistant. The sample data is a snapshot taken on this date,
# so statuses like "out for delivery" only make sense relative to it.
# Override for experiments with:  set ORDER_ASSISTANT_AS_OF=2026-11-23
AS_OF_DATE = date.fromisoformat(os.environ.get("ORDER_ASSISTANT_AS_OF", "2026-11-20"))

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
ORDERS_CSV = DATA_DIR / "orders.csv"
EMAILS_DIR = DATA_DIR / "emails"
ANSWER_KEY_JSON = DATA_DIR / "answer_key.json"
ANSWER_KEY_MD = DATA_DIR / "answer_key.md"
PRICE_LIST_CSV = DATA_DIR / "price_list.csv"

COMPANY_NAME = "Ridgeline Supply"
COMPANY_LOCATION = "Elkhart, Indiana"
SUPPORT_EMAIL = "orders@ridgelinesupply.com"

# Anything in an order's notes after this marker is for staff only and must
# never be repeated to a customer.
INTERNAL_NOTE_PREFIX = "INTERNAL:"

# --- Assistant settings ---
MODEL = "claude-opus-5-5"
EFFORT = "medium"           # low | medium | high | xhigh | max
PRICE_PER_MTOK = {"input": 4.00, "output": 20.00}  # for cost estimates in eval runs
# Besides open orders, the assistant shows Claude the sender's orders from this many
# days back, so "my last order" or "it says delivered" can be matched.
RECENT_ORDER_DAYS = 90
# Pricing questions from these accounts go to a person: they likely have contract
# pricing (the RV plants). Everyone else gets list prices from data/price_list.csv.
CONTRACT_PRICING_ACCOUNTS = {
    "Prairie Creek Coach", "Northwind RV Manufacturing", "Heron Lake Trailers",
    "Bluestem Towables", "Wakarusa Specialty Vehicles", "Sandhill Fifth Wheel Co.",
    "Elkhart Valley Cargo",
}
DRAFTS_DIR = BASE_DIR / "drafts"
RUNS_DIR = BASE_DIR / "runs"

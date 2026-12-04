"""Carrier-style tracking numbers: generation and format checks.

UPS and FedEx numbers carry a check digit computed the way those carriers'
public formats do, so a validator in the assistant can reject mistyped numbers.
LTL "PRO" numbers are plain digit strings of the length each carrier uses.
"""
import re

UPS_SHIPPER = "R4W917"  # Ridgeline's (fictional) UPS shipper number


def _ups_check_digit(body):
    total = 0
    for i, ch in enumerate(body):
        n = int(ch) if ch.isdigit() else (ord(ch) - 63) % 10
        if i % 2 == 1:
            n *= 2
        total += n
    return (10 - total % 10) % 10


def _fedex_check_digit(first11):
    weights = (1, 3, 7)
    total = sum(int(d) * weights[i % 3] for i, d in enumerate(reversed(first11)))
    return total % 11 % 10


def make_tracking(carrier, rng):
    if carrier == "UPS":
        body = UPS_SHIPPER + "03" + f"{rng.randrange(10**7):07d}"
        return "1Z" + body + str(_ups_check_digit(body))
    if carrier == "FedEx":
        first11 = str(rng.choice((7, 7, 7, 5))) + f"{rng.randrange(10**10):010d}"
        return first11 + str(_fedex_check_digit(first11))
    if carrier == "Estes Express":
        return "04" + f"{rng.randrange(10**8):08d}"
    if carrier == "R+L Carriers":
        return str(rng.randrange(10**8, 10**9))
    if carrier == "Old Dominion":
        return "07" + f"{rng.randrange(10**9):09d}"
    return ""


FORMATS = {
    "UPS": re.compile(r"^1Z[0-9A-Z]{16}$"),
    "FedEx": re.compile(r"^\d{12}$"),
    "Estes Express": re.compile(r"^\d{10}$"),
    "R+L Carriers": re.compile(r"^\d{9}$"),
    "Old Dominion": re.compile(r"^\d{11}$"),
}


def is_valid(carrier, number):
    """True if number matches the carrier's format (and check digit, where there is one)."""
    pattern = FORMATS.get(carrier)
    if pattern is None:
        return number == ""
    if not pattern.match(number) or not number[-1].isdigit():
        return False
    if carrier == "UPS":
        return int(number[-1]) == _ups_check_digit(number[2:-1])
    if carrier == "FedEx":
        return int(number[-1]) == _fedex_check_digit(number[:-1])
    return True

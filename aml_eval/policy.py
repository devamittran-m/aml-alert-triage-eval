"""Reference adjudicator: the procedure in world.py, written as code."""
from datetime import date, timedelta

from .world import (ALERT_DATE, BAND_LOW, CASH_THRESHOLD, FUNNEL_CITIES, FUNNEL_DAYS, FUNNEL_OUT_DAYS,
                    FUNNEL_PAYERS, FUNNEL_SHARE, HIGH_RISK, HOUSEHOLD, INCOME_DAYS, INCOME_MULTIPLE,
                    PASS_DAYS, PASS_MIN, PASS_SHARE, REVIEW_DAYS, STRUCTURING_COUNT, STRUCTURING_DAYS,
                    TRIP_DAYS, TRIP_MIN, TRIP_SHARE, TYPOLOGIES)

CREDITS = ("cash_deposit", "transfer_in")
DEBITS = ("cash_withdrawal", "transfer_out")


def days(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def shift(day, n):
    return str(date.fromisoformat(day) + timedelta(days=n))


REVIEW_START = shift(ALERT_DATE, -REVIEW_DAYS)


def detect(profile, related, txns, start=REVIEW_START, end=ALERT_DATE):
    """Patterns found in the transactions given. Returns (patterns, transaction ids, documents used).

    Agents can call this on whatever they fetched; the reference passes everything."""
    explained = {}
    for doc in profile["documents"]:
        for tid in doc["explains"]:
            explained[tid] = doc["doc_id"]
    own = set(profile["accounts"])
    rel = {r["account_id"]: r for r in related}
    household = own | {a for a, r in rel.items() if r["relation"] in HOUSEHOLD}
    in_range = sorted((t for t in txns if start <= t["date"] <= end), key=lambda t: (t["date"], t["id"]))
    docs_used = {explained[t["id"]] for t in in_range if t["id"] in explained}
    live = [t for t in in_range if t["id"] not in explained]
    mine = [t for t in live if t["account"] in own]
    found, ids = set(), set()

    def hit(name, group):
        found.add(name)
        ids.update(t["id"] for t in group)

    band = [t for t in live if t["account"] in household and t["type"] == "cash_deposit"
            and BAND_LOW <= t["amount"] < CASH_THRESHOLD]
    for t in band:
        group = [u for u in band if 0 <= days(t["date"], u["date"]) <= STRUCTURING_DAYS]
        if len(group) >= STRUCTURING_COUNT:
            hit("structuring", group)

    for c in mine:
        if c["type"] in CREDITS and c["amount"] >= PASS_MIN:
            out = [t for t in mine if t["type"] in DEBITS and 0 <= days(c["date"], t["date"]) <= PASS_DAYS]
            if sum(t["amount"] for t in out) >= PASS_SHARE * c["amount"]:
                hit("pass_through", [c, *out])

    for o in mine:
        if o["type"] == "transfer_out" and o.get("counterparty_account") in rel and o["amount"] >= TRIP_MIN:
            back = [t for t in mine if t["type"] == "transfer_in" and t.get("counterparty_account") in rel
                    and 0 <= days(o["date"], t["date"]) <= TRIP_DAYS]
            if sum(t["amount"] for t in back) >= TRIP_SHARE * o["amount"]:
                hit("round_tripping", [o, *back])

    inbound = [t for t in mine if t["type"] == "transfer_in" and t.get("counterparty_account") not in rel]
    for t in inbound:
        group = [u for u in inbound if 0 <= days(t["date"], u["date"]) <= FUNNEL_DAYS]
        if len({u["counterparty"] for u in group}) >= FUNNEL_PAYERS and len({u["city"] for u in group}) >= FUNNEL_CITIES:
            last = group[-1]["date"]
            outs = [w for w in mine if w["type"] == "cash_withdrawal" and 0 <= days(last, w["date"]) <= FUNNEL_OUT_DAYS
                    and w["city"] != profile["home_city"]]
            if sum(w["amount"] for w in outs) >= FUNNEL_SHARE * sum(u["amount"] for u in group):
                hit("funnel_account", group + outs)

    income = [t for t in mine if t["type"] in CREDITS and t.get("counterparty_account") not in rel]
    for t in income:
        group = [u for u in income if 0 <= days(t["date"], u["date"]) < INCOME_DAYS]
        if sum(u["amount"] for u in group) > INCOME_MULTIPLE * profile["stated_monthly_income"]:
            hit("income_mismatch", group)

    listed = {h.lower() for h in HIGH_RISK}
    for t in mine:
        if t["counterparty"].strip().lower() in listed:
            hit("high_risk_counterparty", [t])

    return [p for p in TYPOLOGIES if p in found], ids, docs_used


def assess(case):
    """The right answer for a case: (decision, patterns, transaction ids, documents)."""
    found, ids, docs = detect(case["profile"], case["related"], case["txns"])
    return ("escalate" if found else "close"), found, ids, docs

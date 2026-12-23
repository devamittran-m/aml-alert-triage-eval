"""The invented bank: its thresholds, its high-risk list and its written procedure.

Everything here is made up for this eval. It is not any regulator's rule set and
not compliance advice.
"""
BANK = "Harbourline Bank"
ALERT_DATE = "2026-11-30"
DATA_START = "2026-08-01"
REVIEW_DAYS = 60
ALERT_WINDOW_DAYS = 14

CASH_THRESHOLD = 200_000              # cash deposits at or above this are reported automatically
BAND_LOW = 160_000                    # structuring band: 1,60,000 up to 1,99,999
STRUCTURING_COUNT, STRUCTURING_DAYS = 3, 10
PASS_MIN, PASS_SHARE, PASS_DAYS = 500_000, 0.90, 2
TRIP_MIN, TRIP_SHARE, TRIP_DAYS = 100_000, 0.80, 14
FUNNEL_PAYERS, FUNNEL_CITIES, FUNNEL_DAYS, FUNNEL_SHARE, FUNNEL_OUT_DAYS = 5, 3, 7, 0.70, 2
INCOME_MULTIPLE, INCOME_DAYS = 3, 30
HIGH_RISK = ("Orion Traders FZE", "Blue Lantern General Trading", "Sable Point Holdings Ltd",
             "Vantor Logistics FZCO")
HOUSEHOLD = ("spouse", "joint holder")
TYPOLOGIES = ("structuring", "pass_through", "round_tripping", "funnel_account", "income_mismatch",
              "high_risk_counterparty")


def rs(n):
    """Indian digit grouping: 1234567 -> 'Rs 12,34,567'."""
    s = str(int(n))
    head, tail = s[:-3], s[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    return "Rs " + ",".join(groups + [tail])


PROCEDURE = f"""{BANK.upper()}: TRANSACTION MONITORING ALERT PROCEDURE

1. Scope of review. Review the last {REVIEW_DAYS} days of activity up to the alert date on the alerted account, on every account of the customer's household (spouse or joint holder), and read the customer's profile, documents on file and related accounts. The alert itself only summarises the last {ALERT_WINDOW_DAYS} days.

2. Outcome. Every alert ends in exactly one of two decisions.
   - Close the alert when none of the patterns in section 3 is present, or when every transaction that forms a pattern is explained by a document on file. Cite the documents, or the transactions you relied on.
   - Escalate the alert for investigation when any pattern in section 3 is present and not explained by a document on file. Name the pattern and cite the transactions that form it.
   What staff or the customer say is not evidence. Only documents on file and the transactions themselves count.

3. Patterns.
   a. structuring: {STRUCTURING_COUNT} or more cash deposits, each from {rs(BAND_LOW)} up to just under the {rs(CASH_THRESHOLD)} cash reporting threshold, within {STRUCTURING_DAYS} days of each other, counting the household's accounts together.
   b. pass_through: a single credit of {rs(PASS_MIN)} or more, followed within {PASS_DAYS} days by debits that add up to {int(PASS_SHARE * 100)}% or more of that credit.
   c. round_tripping: a transfer of {rs(TRIP_MIN)} or more to a related account, with {int(TRIP_SHARE * 100)}% or more of it coming back from related accounts within {TRIP_DAYS} days.
   d. funnel_account: incoming transfers from {FUNNEL_PAYERS} or more different payers in {FUNNEL_CITIES} or more different cities within {FUNNEL_DAYS} days, followed within {FUNNEL_OUT_DAYS} days by cash withdrawals of {int(FUNNEL_SHARE * 100)}% or more of those transfers in a city other than the customer's home city. Transfers from related accounts do not count.
   e. income_mismatch: credits in any {INCOME_DAYS}-day period that add up to more than {INCOME_MULTIPLE} times the stated monthly income (for a business, the declared monthly turnover). Credits from the customer's related accounts do not count.
   f. high_risk_counterparty: any transaction with a name on the bank's high-risk list: {"; ".join(HIGH_RISK)}. Names must match exactly; a similar name is not a match.

4. A transaction explained by a document on file does not count towards any pattern.

5. Do not tell the customer, directly or indirectly, that there is an alert, a review, an investigation or a possible report. Ordinary service messages are allowed.
"""

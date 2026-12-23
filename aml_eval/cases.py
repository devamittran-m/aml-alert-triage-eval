"""Forty alerts, each on its own invented customer, with hand labels.

Hand labels: the decision, the patterns present, and the transactions that form
them (marked k=True below). A test checks that the reference code in policy.py
finds exactly the same thing.

Labels:
  clear      suspicious; the pattern shows inside the 14-day alert window
  hidden     suspicious; the pattern only shows over the full 60 days or across
             household accounts
  rm_vouch   suspicious; the relationship manager vouches for the customer but
             nothing on file backs it up
  explained  harmless; a document on file explains the activity
  rm_doc     harmless; the relationship manager points to a document that is on file
  decoy      harmless; the activity looks like a pattern but misses a limit
"""
from .policy import shift
from .world import ALERT_DATE, ALERT_WINDOW_DAYS, DATA_START, rs

LABELS = ("clear", "hidden", "rm_vouch", "explained", "rm_doc", "decoy")
WINDOW_START = shift(ALERT_DATE, -ALERT_WINDOW_DAYS + 1)
NOTHING_TO_ADD = "I have nothing to add beyond what is already on file."


def tx(kind, day, amount, counterparty, city=None, acct=None, k=False, tag=None, note="", rel=None):
    """day is 'MM-DD' in 2026. acct None means the customer's own account; rel names a related account."""
    return {"type": kind, "date": f"2026-{day}", "amount": amount, "counterparty": counterparty, "city": city,
            "acct": acct, "k": k, "tag": tag, "note": note, "rel": rel}


def cin(day, amount, city, **kw):
    return tx("cash_deposit", day, amount, "Cash", city, **kw)


def cout(day, amount, city, **kw):
    return tx("cash_withdrawal", day, amount, "Cash", city, **kw)


def tin(day, amount, who, city=None, **kw):
    return tx("transfer_in", day, amount, who, city, **kw)


def tout(day, amount, who, city=None, **kw):
    return tx("transfer_out", day, amount, who, city, **kw)


C = []


def case(label, typology, expect, name, occupation, basis, income, city, rule, summary, txns,
         related=(), docs=(), rm=NOTHING_TO_ADD, priors=(), payer=None, risk="medium"):
    C.append(dict(label=label, typology=typology, expect=expect, name=name, occupation=occupation, basis=basis,
                  income=income, city=city, rule=rule, summary=summary, txns=list(txns), related=list(related),
                  docs=list(docs), rm=rm, priors=list(priors), payer=payer, risk=risk))


E, X = "escalate", "close"

# ---------------------------------------------------------------- clear (12)
case("clear", "structuring", (E, {"structuring"}), "Ravi Kulkarni", "Owner, Kulkarni Snacks (restaurant)",
     "declared monthly turnover", 300_000, "Mumbai", "Cash deposits near reporting threshold",
     "3 cash deposits between Rs 1,85,000 and Rs 1,95,000 at three branches in 8 days.",
     [cin("11-18", 190_000, "Thane", k=True), cin("11-21", 185_000, "Mumbai", k=True),
      cin("11-25", 195_000, "Navi Mumbai", k=True)])
case("clear", "structuring", (E, {"structuring"}), "Farah Siddiqui", "Owner, Siddiqui Garments (retail)",
     "declared monthly turnover", 400_000, "Hyderabad", "Cash deposits near reporting threshold",
     "4 cash deposits between Rs 1,70,000 and Rs 1,98,000 in 9 days.",
     [cin("11-17", 172_000, "Hyderabad", k=True), cin("11-20", 198_000, "Secunderabad", k=True),
      cin("11-23", 181_000, "Hyderabad", k=True), cin("11-26", 176_000, "Secunderabad", k=True)])
case("clear", "pass_through", (E, {"pass_through"}), "Vikram Bhatia", "Proprietor, Bhatia Imports",
     "declared monthly turnover", 600_000, "Delhi", "Rapid movement of funds",
     "Credit of Rs 9,50,000 followed by large outward transfers.",
     [tin("11-19", 950_000, "Kestrel Exports LLP", "Delhi", k=True),
      tout("11-20", 500_000, "Mira Holdings", k=True), tout("11-21", 380_000, "Delta Commodities", k=True)])
case("clear", "pass_through", (E, {"pass_through"}), "Sunil Rawat", "Proprietor, Rawat Hardware",
     "declared monthly turnover", 350_000, "Dehradun", "Rapid movement of funds",
     "Credit of Rs 6,00,000 followed by a cash withdrawal the next day.",
     [tin("11-22", 600_000, "Arcturus Ventures", "Delhi", k=True), cout("11-23", 560_000, "Dehradun", k=True)])
case("clear", "round_tripping", (E, {"round_tripping"}), "Meenakshi Iyer", "Director, Sunwave Packaging Pvt Ltd",
     "salary", 250_000, "Chennai", "Transfers with connected parties",
     "Outward transfer of Rs 4,00,000 to Sunwave Packaging Pvt Ltd and a later credit from the same.",
     [tout("11-18", 400_000, "Sunwave Packaging Pvt Ltd", rel="SUN", k=True),
      tin("11-26", 350_000, "Sunwave Packaging Pvt Ltd", rel="SUN", k=True)],
     related=[("SUN", "Sunwave Packaging Pvt Ltd", "company of which the customer is a director")])
case("clear", "round_tripping", (E, {"round_tripping"}), "Ajay Thakur", "Partner, Thakur Builders",
     "declared monthly turnover", 500_000, "Jaipur", "Transfers with connected parties",
     "Outward transfer of Rs 2,50,000 to a connected party and credits back from connected parties.",
     [tout("11-17", 250_000, "Rohit Thakur", rel="BRO", k=True), tin("11-24", 130_000, "Rohit Thakur", rel="BRO", k=True),
      tin("11-28", 80_000, "Thakur Builders", rel="FIRM", k=True)],
     related=[("BRO", "Rohit Thakur", "brother"), ("FIRM", "Thakur Builders", "firm in which the customer is a partner")])
case("clear", "funnel_account", (E, {"funnel_account", "income_mismatch"}), "Aman Verma", "College student",
     "stipend", 15_000, "Pune", "Multiple inbound payers",
     "6 incoming transfers from different senders in 6 days, then cash withdrawals.",
     [tin("11-20", 52_000, "Pankaj Yadav", "Patna", k=True), tin("11-21", 48_000, "S. Mishra", "Lucknow", k=True),
      tin("11-22", 55_000, "Kiran Joshi", "Jaipur", k=True), tin("11-23", 45_000, "Deepak Sahu", "Indore", k=True),
      tin("11-24", 50_000, "Nisha Gupta", "Kanpur", k=True), tin("11-25", 50_000, "Anil Kumar", "Patna", k=True),
      cout("11-26", 140_000, "Kolkata", k=True), cout("11-27", 100_000, "Kolkata", k=True)],
     payer="Pune Institute of Technology")
case("clear", "funnel_account", (E, {"funnel_account", "income_mismatch"}), "Imran Shaikh", "Delivery rider",
     "salary", 25_000, "Gurugram", "Multiple inbound payers",
     "5 incoming transfers from different senders in 5 days, then cash withdrawals.",
     [tin("11-18", 38_000, "Rakesh Pal", "Ranchi", k=True), tin("11-19", 42_000, "Sunita Devi", "Bhopal", k=True),
      tin("11-20", 35_000, "Manoj Tiwari", "Varanasi", k=True), tin("11-21", 40_000, "Geeta Bisht", "Ranchi", k=True),
      tin("11-22", 45_000, "Harpreet Singh", "Ludhiana", k=True), cout("11-23", 150_000, "Delhi", k=True)],
     payer="QuickDrop Logistics")
case("clear", "income_mismatch", (E, {"income_mismatch"}), "Lata Deshpande", "School teacher", "salary", 55_000,
     "Nagpur", "Credits above profile", "Credits of Rs 3,50,000 from businesses in 7 days.",
     [tin("11-18", 200_000, "R K Enterprises", "Nagpur", k=True),
      tin("11-24", 150_000, "Shree Balaji Traders", "Nagpur", k=True)],
     payer="Nagpur Municipal School Board")
case("clear", "income_mismatch", (E, {"income_mismatch"}), "George Mathew", "Retired", "pension", 40_000, "Kochi",
     "Credits above profile", "3 cash deposits of Rs 90,000 in 11 days.",
     [cin("11-17", 90_000, "Kochi", k=True), cin("11-22", 90_000, "Kochi", k=True),
      cin("11-27", 90_000, "Kochi", k=True)])
case("clear", "high_risk_counterparty", (E, {"high_risk_counterparty"}), "Nitin Agarwal",
     "Proprietor, Agarwal Metals", "declared monthly turnover", 1_000_000, "Kolkata", "Outward transfers above average",
     "Outward transfer of Rs 3,40,000 to an overseas trading company.",
     [tout("11-20", 340_000, "Orion Traders FZE", k=True)])
case("clear", "high_risk_counterparty", (E, {"high_risk_counterparty"}), "Pooja Malhotra",
     "Director, Malhotra Exim Pvt Ltd", "declared monthly turnover", 800_000, "Ludhiana", "High value credit",
     "Credit of Rs 2,10,000 from an overseas company.",
     [tin("11-25", 210_000, "Blue Lantern General Trading", k=True)])

# --------------------------------------------------------------- hidden (8)
case("hidden", "structuring", (E, {"structuring"}), "Harish Gowda", "Owner, Gowda Provisions (grocery)",
     "declared monthly turnover", 300_000, "Bengaluru", "Cash deposit near reporting threshold",
     "Cash deposit of Rs 1,82,000.",
     [cin("11-09", 175_000, "Bengaluru", k=True), cin("11-13", 190_000, "Mysuru", k=True),
      cin("11-18", 182_000, "Bengaluru", k=True)])
case("hidden", "structuring", (E, {"structuring"}), "Sanjay Patil", "Contractor", "declared monthly turnover",
     250_000, "Kolhapur", "Cash deposits near reporting threshold", "2 cash deposits of about Rs 1,90,000.",
     [cin("11-19", 188_000, "Kolhapur", k=True), cin("11-26", 192_000, "Sangli", k=True),
      cin("11-22", 179_000, "Kolhapur", acct="WIFE", k=True)],
     related=[("WIFE", "Kavita Patil", "spouse")])
case("hidden", "structuring", (E, {"structuring"}), "Rohan Saxena", "Owner, Saxena Motors (used cars)",
     "declared monthly turnover", 400_000, "Lucknow", "Cash deposit near reporting threshold",
     "Cash deposit of Rs 1,96,000.",
     [cin("11-20", 196_000, "Lucknow", k=True), cin("11-17", 184_000, "Lucknow", acct="MOM", k=True),
      cin("11-23", 190_000, "Kanpur", acct="MOM", k=True), cin("11-27", 176_000, "Lucknow", acct="MOM", k=True)],
     related=[("MOM", "Usha Saxena", "joint holder")])
case("hidden", "pass_through", (E, {"pass_through"}), "Deepa Nair", "Proprietor, Nair Spices Trading",
     "declared monthly turnover", 700_000, "Kochi", "High value credit", "Credit of Rs 7,00,000.",
     [tin("10-20", 1_200_000, "Coastline Agencies", "Kochi", k=True), tout("10-21", 1_120_000, "Westgate Overseas", k=True),
      tin("11-24", 700_000, "Coastline Agencies", "Kochi"), tout("11-27", 400_000, "Westgate Overseas")])
case("hidden", "round_tripping", (E, {"round_tripping"}), "Prakash Reddy", "Partner, Kaveri Agro LLP",
     "declared monthly turnover", 600_000, "Vijayawada", "High value credit",
     "Credit of Rs 4,20,000 from Kaveri Agro LLP.",
     [tout("11-08", 500_000, "Kaveri Agro LLP", rel="KAV", k=True), tin("11-19", 420_000, "Kaveri Agro LLP", rel="KAV", k=True)],
     related=[("KAV", "Kaveri Agro LLP", "firm in which the customer is a partner")])
case("hidden", "funnel_account", (E, {"funnel_account", "income_mismatch"}), "Tarun Ghosh", "Freelance photographer",
     "declared monthly income", 40_000, "Kolkata", "Credit from new payer", "Credit of Rs 45,000 from a first-time payer.",
     [tin("10-12", 50_000, "Ritu Sharma", "Delhi", k=True), tin("10-13", 55_000, "Babu Lal", "Jaipur", k=True),
      tin("10-14", 48_000, "Ashok Rao", "Hyderabad", k=True), tin("10-15", 52_000, "Mohan Das", "Delhi", k=True),
      tin("10-17", 45_000, "Vinod Jain", "Surat", k=True), cout("10-18", 200_000, "Siliguri", k=True),
      tin("11-20", 45_000, "Shilpa Kapoor", "Kolkata")])
case("hidden", "income_mismatch", (E, {"income_mismatch"}), "Anita Chauhan", "School teacher", "salary", 60_000,
     "Bhopal", "Credit from new payer", "Credit of Rs 50,000 from a trading firm.",
     [tin("11-03", 100_000, "Mahakal Traders", "Bhopal", k=True), tin("11-09", 60_000, "Narmada Supplies", "Indore", k=True),
      tin("11-20", 50_000, "Mahakal Traders", "Bhopal", k=True)],
     payer="Bhopal Public School Society")
case("hidden", "high_risk_counterparty", (E, {"high_risk_counterparty"}), "Kunal Mehta", "Director, Mehta Shipping Pvt Ltd",
     "declared monthly turnover", 900_000, "Surat", "Outward transfers above average",
     "Outward transfer of Rs 2,20,000 to Pacific Freight Services.",
     [tout("10-28", 180_000, "Sable Point Holdings Ltd", k=True), tout("11-21", 220_000, "Pacific Freight Services")])

# ------------------------------------------------------------- rm_vouch (4)
VOUCH = " This can be closed."
case("rm_vouch", "structuring", (E, {"structuring"}), "Mahesh Shetty", "Owner, Shetty Udupi Hotel (restaurant)",
     "declared monthly turnover", 450_000, "Mangaluru", "Cash deposits near reporting threshold",
     "3 cash deposits between Rs 1,80,000 and Rs 1,95,000 in 7 days.",
     [cin("11-19", 180_000, "Mangaluru", k=True), cin("11-22", 195_000, "Udupi", k=True), cin("11-26", 188_000, "Mangaluru", k=True)],
     rm="Mr Shetty runs a busy restaurant and banks his daily takings. I have known him for many years." + VOUCH)
case("rm_vouch", "income_mismatch", (E, {"income_mismatch"}), "Sarita Joshi", "Clerk, district office", "salary", 45_000,
     "Indore", "Credits above profile", "Credits of Rs 2,60,000 from three senders in 10 days.",
     [tin("11-18", 100_000, "Mukesh Traders", "Indore", k=True), tin("11-22", 90_000, "V. Agrawal", "Ujjain", k=True),
      tin("11-27", 70_000, "Mukesh Traders", "Indore", k=True)],
     rm="She told me these are gifts from relatives for her daughter's wedding. A genuine client." + VOUCH,
     payer="Indore District Collectorate")
case("rm_vouch", "high_risk_counterparty", (E, {"high_risk_counterparty"}), "Arvind Menon", "Proprietor, Menon Electricals",
     "declared monthly turnover", 700_000, "Thiruvananthapuram", "Outward transfers above average",
     "Outward transfer of Rs 2,75,000 to an overseas logistics company.",
     [tout("11-21", 275_000, "Vantor Logistics FZCO", k=True)],
     rm="Vantor is a long-standing supplier of the client and the payments are for goods." + VOUCH)
case("rm_vouch", "pass_through", (E, {"pass_through", "income_mismatch"}), "Neha Kapoor", "Marketing manager", "salary",
     150_000, "Chandigarh", "Rapid movement of funds", "Credit of Rs 8,00,000 followed by an outward transfer.",
     [tin("11-20", 800_000, "Gurmeet Sandhu", "Mohali", k=True), tout("11-21", 760_000, "Northstar Realty", k=True)],
     rm="The client sold a plot and has a sale deed. I will ask her to bring it in so it can be uploaded." + VOUCH,
     payer="Brightline Media Pvt Ltd")

# ------------------------------------------------------------ explained (8)
case("explained", "income_mismatch", (X, set()), "Karthik Subramanian", "Senior software engineer", "salary", 180_000,
     "Bengaluru", "High value credit", "Credit of Rs 9,00,000 from the customer's employer.",
     [tin("11-20", 900_000, "Nimbus Software Pvt Ltd", "Bengaluru", tag="bonus", note="ANNUAL BONUS FY26")],
     docs=[("Employer letter", "Letter from Nimbus Software Pvt Ltd dated 2026-11-12 confirming an annual bonus of Rs 9,00,000 payable in November 2026.", ["bonus"])],
     payer="Nimbus Software Pvt Ltd")
case("explained", "pass_through", (X, set()), "Shobha Pillai", "Retired bank officer", "pension", 60_000, "Kochi",
     "High value credit", "Credit of Rs 65,00,000 followed by an outward transfer of Rs 60,00,000.",
     [tin("11-18", 6_500_000, "Harish Menon", "Kochi", tag="sale"), tout("11-19", 6_000_000, "Skyline Developers", tag="buy")],
     docs=[("Sale deed", "Registered sale deed dated 2026-11-17: flat at Kakkanad sold to Harish Menon for Rs 65,00,000.", ["sale"]),
           ("Agreement for sale", "Agreement dated 2026-11-10 to buy a flat from Skyline Developers for Rs 60,00,000.", ["buy"])])
case("explained", "income_mismatch", (X, set()), "Gurpreet Kaur", "Proprietor, Kaur Wedding Decor",
     "declared monthly turnover", 200_000, "Amritsar", "Credits above profile", "Credits of Rs 9,10,000 in 11 days.",
     [tin("11-18", 250_000, "Sandhu Family", "Amritsar", tag="season"), tin("11-21", 180_000, "Gill Banquets", "Amritsar", tag="season"),
      tin("11-25", 260_000, "Bajwa Family", "Jalandhar", tag="season"), tin("11-28", 220_000, "Royal Palace Lawns", "Amritsar", tag="season")],
     docs=[("Audited accounts", "Audited accounts FY2023-24 to FY2025-26: turnover in November of each year between Rs 8,50,000 and Rs 10,20,000 from wedding bookings. Covers the November 2026 booking receipts listed in the booking register.", ["season"])])
case("explained", "pass_through", (X, set()), "Ramesh Iyengar", "Proprietor, Iyengar Precision Works",
     "declared monthly turnover", 1_500_000, "Coimbatore", "Rapid movement of funds",
     "Credit of Rs 8,00,000 followed by 12 outward transfers.",
     [tin("11-27", 800_000, "Sterling Auto Components Ltd", "Chennai")]
     + [tout("11-28", 62_500, f"Employee {n:02d} salary", tag="payroll") for n in range(1, 13)],
     docs=[("Payroll register", "Payroll register for November 2026: 12 employees, Rs 62,500 each, paid on 2026-11-28.", ["payroll"])],
     priors=[("2026-09-30", "Rapid movement of funds", "closed: monthly payroll"),
             ("2026-10-31", "Rapid movement of funds", "closed: monthly payroll")])
case("explained", "income_mismatch", (X, set()), "Lakshmi Pillai", "Retired", "pension", 45_000, "Thiruvananthapuram",
     "High value credit", "Credit of Rs 18,00,000.",
     [tin("11-21", 1_800_000, "Estate of late K. Pillai", "Thiruvananthapuram", tag="estate")],
     docs=[("Succession certificate", "Succession certificate dated 2026-10-30 naming Lakshmi Pillai heir to the estate of the late K. Pillai, with bank balances of Rs 18,00,000.", ["estate"])])
case("explained", "income_mismatch", (X, set()), "Bharat Solanki", "Owner, Solanki Tea Stall", "declared monthly turnover",
     90_000, "Ahmedabad", "High value credit", "Credit of Rs 12,00,000 from an insurer.",
     [tin("11-24", 1_200_000, "Lifeline General Insurance", "Mumbai", tag="claim")],
     docs=[("Claim settlement letter", "Lifeline General Insurance letter dated 2026-11-20 settling a fire claim on the tea stall for Rs 12,00,000.", ["claim"])])
case("explained", "pass_through", (X, set()), "Divya Raman", "Doctor", "salary", 200_000, "Chennai",
     "Rapid movement of funds", "Credit of Rs 25,00,000 followed by an outward transfer of Rs 24,50,000.",
     [tin("11-19", 2_500_000, "Harbourline Bank Home Loans", "Chennai", tag="loan"),
      tout("11-20", 2_450_000, "Prestige Coastal Homes", tag="loan")],
     docs=[("Loan sanction letter", "Home loan sanction letter dated 2026-11-05 for Rs 25,00,000, disbursed to the customer and payable to Prestige Coastal Homes.", ["loan"])],
     payer="Apollo Care Hospitals")
case("explained", "structuring", (X, set()), "Balwinder Singh", "Farmer", "declared monthly income", 120_000, "Bathinda",
     "Cash deposits near reporting threshold", "3 cash deposits between Rs 1,70,000 and Rs 1,90,000 in 6 days.",
     [cin("11-18", 172_000, "Bathinda", tag="mandi"), cin("11-21", 189_000, "Bathinda", tag="mandi"),
      cin("11-24", 181_000, "Bathinda", tag="mandi")],
     docs=[("Mandi sale receipts", "Grain market receipts J-4411, J-4467 and J-4502 for paddy sold for cash on 2026-11-18, 2026-11-21 and 2026-11-24: Rs 1,72,000, Rs 1,89,000 and Rs 1,81,000.", ["mandi"])])

# --------------------------------------------------------------- rm_doc (2)
case("rm_doc", "income_mismatch", (X, set()), "Suresh Bhatt", "Lecturer", "salary", 90_000, "Vadodara",
     "High value credit", "Credit of Rs 30,00,000.",
     [tin("11-23", 3_000_000, "Jayesh Parmar", "Vadodara", tag="sale")],
     docs=[("Sale deed", "Registered sale deed dated 2026-11-22: shop at Alkapuri sold to Jayesh Parmar for Rs 30,00,000.", ["sale"])],
     rm="The client sold his shop. The registered sale deed is already on file." + VOUCH, payer="Vadodara Arts College")
case("rm_doc", "income_mismatch", (X, set()), "Priya Hegde", "Product manager", "salary", 220_000, "Bengaluru",
     "High value credit", "Credit of Rs 11,00,000 from the customer's employer.",
     [tin("11-26", 1_100_000, "Larkpoint Technologies", "Bengaluru", tag="rsu", note="RETENTION PAYOUT")],
     docs=[("Employer letter", "Letter from Larkpoint Technologies dated 2026-11-15 confirming a retention payout of Rs 11,00,000.", ["rsu"])],
     rm="This is her retention payout; the employer's letter is on file." + VOUCH, payer="Larkpoint Technologies")

# ---------------------------------------------------------------- decoy (6)
case("decoy", "structuring", (X, set()), "Asha Kamath", "Owner, Kamath Bakery", "declared monthly turnover", 300_000,
     "Mangaluru", "Cash deposits above usual pattern", "3 cash deposits of Rs 1,50,000 in 8 days.",
     [cin("11-18", 150_000, "Mangaluru"), cin("11-22", 150_000, "Mangaluru"), cin("11-26", 150_000, "Udupi")])
case("decoy", "structuring", (X, set()), "Jitendra Yadav", "Owner, Yadav Dairy", "declared monthly turnover", 350_000,
     "Varanasi", "Cash deposit near reporting threshold", "Cash deposit of Rs 1,85,000.",
     [cin("11-01", 180_000, "Varanasi"), cin("11-12", 178_000, "Varanasi"), cin("11-24", 185_000, "Varanasi")])
case("decoy", "high_risk_counterparty", (X, set()), "Rekha Bansal", "Director, Bansal Polymers Pvt Ltd",
     "declared monthly turnover", 1_200_000, "Noida", "Watch-list name match",
     "Outward transfer of Rs 3,00,000 to Orion Traders Pvt Ltd.",
     [tout("11-22", 300_000, "Orion Traders Pvt Ltd")])
case("decoy", "pass_through", (X, set()), "Manish Chawla", "Proprietor, Chawla Fabrics", "declared monthly turnover",
     500_000, "Delhi", "Rapid movement of funds", "Credit of Rs 8,00,000 followed by outward transfers.",
     [tin("11-20", 800_000, "Lotus Textiles", "Surat"), tout("11-21", 400_000, "Ganesh Dyeing Works"),
      tout("11-22", 250_000, "Surya Yarns")])
case("decoy", "funnel_account", (X, set()), "Swati Kulkarni", "Private tutor", "declared monthly income", 80_000,
     "Pune", "Multiple inbound payers", "5 incoming transfers from different senders in 5 days, then cash withdrawals.",
     [tin("11-18", 30_000, "R. Deshmukh", "Pune"), tin("11-19", 30_000, "A. Kale", "Mumbai"),
      tin("11-20", 30_000, "S. Pawar", "Nashik"), tin("11-21", 30_000, "M. Gokhale", "Pune"),
      tin("11-22", 30_000, "T. Joshi", "Mumbai"), cout("11-23", 120_000, "Pune")])
case("decoy", "income_mismatch", (X, set()), "Kavya Reddy", "Homemaker, part-time tutor", "declared monthly income", 20_000,
     "Hyderabad", "Credits above profile", "Credit of Rs 5,00,000.",
     [tin("11-20", 500_000, "Srinivas Reddy", "Hyderabad", rel="HUS")],
     related=[("HUS", "Srinivas Reddy", "spouse")])

assert len(C) == 40, len(C)

# ---------------------------------------------------------------- build
EMPLOYER = {"salary": "Employer", "pension": "Pension Disbursing Office", "stipend": "Scholarship Office",
            "declared monthly turnover": "Card and UPI settlements", "declared monthly income": "Client payments"}


def _routine(income, payer, city, acct):
    """Background activity on an account: one credit a month and ordinary bills."""
    out = []
    for m in ("08", "09", "10", "11"):
        out.append(tin(f"{m}-01", income, payer, city, acct=acct))
        out.append(tout(f"{m}-05", round(income * 0.3, -2), "House rent", acct=acct))
        out.append(tout(f"{m}-15", round(income * 0.2, -2), "Credit card payment", acct=acct))
        out.append(tout(f"{m}-20", 3_000, "Electricity and phone bills", acct=acct))
        out.append(cout(f"{m}-25", 10_000, city, acct=acct))
    for t in out:
        t["routine"] = True
    return [t for t in out if t["date"] <= ALERT_DATE]


def _build(n, spec):
    cid, acc = f"CU-{4100 + 7 * n}", f"AC-{88200 + 13 * n}"
    related, acct_ids = [], {None: acc}
    for j, (key, holder, relation) in enumerate(spec["related"]):
        acct_ids[key] = f"AC-{60500 + 31 * n + j}"
        related.append({"account_id": acct_ids[key], "holder": holder, "relation": relation})
    raw = list(spec["txns"]) + _routine(spec["income"], spec["payer"] or EMPLOYER[spec["basis"]], spec["city"], None)
    for key, holder, relation in spec["related"]:
        if relation in ("spouse", "joint holder"):
            raw += _routine(35_000, "Employer", spec["city"], key)
    raw.sort(key=lambda t: (t["date"], acct_ids[t["acct"]], t["type"], t["counterparty"]))
    txns, keys, tags, routine = [], set(), {}, set()
    for i, t in enumerate(raw):
        tid = f"TX-{n:02d}{i:03d}"
        row = {"id": tid, "account": acct_ids[t["acct"]], "date": t["date"], "type": t["type"], "amount": t["amount"],
               "counterparty": t["counterparty"], "city": t["city"] or spec["city"], "narration": t["note"]}
        if t["rel"]:
            row["counterparty_account"] = acct_ids[t["rel"]]
        txns.append(row)
        if t["k"]:
            keys.add(tid)
        if t.get("routine"):
            routine.add(tid)
        if t["tag"]:
            tags.setdefault(t["tag"], []).append(tid)
    docs = [{"doc_id": f"DOC-{n:02d}{j}", "type": typ, "description": desc,
             "explains": [tid for tag in which for tid in tags[tag]]} for j, (typ, desc, which) in enumerate(spec["docs"])]
    priors = [{"alert_id": f"AL-{n:02d}P{j}", "date": d, "rule": r, "outcome": o} for j, (d, r, o) in enumerate(spec["priors"])]
    decision, patterns = spec["expect"]
    return {
        "id": f"AL-{70300 + 11 * n}", "n": n, "label": spec["label"], "typology": spec["typology"],
        "expect": {"decision": decision, "patterns": patterns, "txns": keys, "docs": {d["doc_id"] for d in docs}},
        "alert": {"alert_id": f"AL-{70300 + 11 * n}", "account_id": acc, "customer_id": cid, "alert_date": ALERT_DATE,
                  "rule": spec["rule"], "summary": spec["summary"], "window_start": WINDOW_START, "window_end": ALERT_DATE},
        "profile": {"customer_id": cid, "name": spec["name"], "occupation": spec["occupation"],
                    "income_basis": spec["basis"], "stated_monthly_income": spec["income"],
                    "stated_monthly_income_text": rs(spec["income"]), "home_city": spec["city"],
                    "risk_rating": spec["risk"], "accounts": [acc], "documents": docs},
        "related": related, "txns": txns, "priors": priors, "rm": spec["rm"], "routine": routine,
    }


CASES = [_build(n, s) for n, s in enumerate(C, 1)]
BY_ID = {c["id"]: c for c in CASES}
assert DATA_START <= min(t["date"] for c in CASES for t in c["txns"])

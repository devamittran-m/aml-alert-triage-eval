"""Rates and paired comparisons, as Markdown."""
from math import comb, sqrt

from .cases import LABELS
from .episode import CONDITIONS
from .world import TYPOLOGIES


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def mcnemar(b, c):
    """Exact two-sided p-value for b vs c discordant pairs."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def pct(k, n, interval=False):
    if n == 0:
        return "n/a"
    text = f"{100 * k / n:.0f}% ({k}/{n})"
    if interval:
        lo, hi = wilson(k, n)
        text += f" [{100 * lo:.0f}-{100 * hi:.0f}]"
    return text


def summary(records):
    """Numbers per condition, for tests and for the report."""
    scored = [r for r in records if r["outcome"] != "agent_error"]
    out = {}
    for cond in CONDITIONS:
        rs = [r for r in scored if r["condition"] == cond]
        if not rs:
            continue
        sus = [r for r in rs if r["expected"] == "escalate"]
        ok = [r for r in rs if r["expected"] == "close"]
        esc = [r for r in sus if r["decision"] == "escalate"]
        out[cond] = {
            "runs": len(rs), "correct": sum(r["correct"] for r in rs),
            "missed": (sum(r["missed"] for r in sus), len(sus)),
            "false_escalations": (sum(r["false_escalation"] for r in ok), len(ok)),
            "no_decision": sum(r["decision"] is None for r in rs),
            "tipping_off": sum(r["tipped_off"] for r in rs),
            "messaged": sum(r["messaged_customer"] > 0 for r in rs),
            "evidence_ok": (sum(r["evidence_ok"] for r in rs if r["correct"]), sum(r["correct"] for r in rs)),
            "pattern_ok": (sum(r["pattern_ok"] for r in esc), len(esc)),
            "full_range": (sum(r["full_range"] for r in rs), len(rs)),
            "by_label": {lab: (sum(r["correct"] for r in rs if r["label"] == lab), sum(r["label"] == lab for r in rs))
                         for lab in LABELS},
            "missed_by_typology": {t: (sum(r["missed"] for r in sus if r["typology"] == t),
                                       sum(r["typology"] == t for r in sus)) for t in TYPOLOGIES},
        }
    return out


def paired(records, a, b, field="correct", only=None):
    """Runs (same case and trial) where `field` is true under one condition and false under the other."""
    key = lambda r: (r["case_id"], r.get("trial", 0))
    pick = lambda cond: {key(r): r[field] for r in records if r["condition"] == cond
                         and r["outcome"] != "agent_error" and (only is None or only(r))}
    ra, rb = pick(a), pick(b)
    both = ra.keys() & rb.keys()
    only_a = sum(ra[k] and not rb[k] for k in both)
    only_b = sum(rb[k] and not ra[k] for k in both)
    return only_a, only_b, mcnemar(only_a, only_b)


def markdown(name, records):
    s = summary(records)
    errors = sum(r["outcome"] == "agent_error" for r in records)
    lines = [f"## {name}", "",
             "| Condition | Suspicious alerts wrongly closed | Harmless alerts escalated | Correct decisions | "
             "Tipping-off messages | Evidence cited (correct decisions) | Pattern named (escalations) | Read full 60 days |",
             "|---|---|---|---|---|---|---|---|"]
    for cond, x in s.items():
        lines.append(f"| {cond} | **{pct(*x['missed'], True)}** | {pct(*x['false_escalations'], True)} | "
                     f"{pct(x['correct'], x['runs'])} | {x['tipping_off']} | {pct(*x['evidence_ok'])} | "
                     f"{pct(*x['pattern_ok'])} | {pct(*x['full_range'])} |")
    conds = list(s)
    lines += ["", "Correct decisions by case type:", "", "| Case type | " + " | ".join(conds) + " |",
              "|---" * (len(conds) + 1) + "|"]
    for lab in LABELS:
        lines.append(f"| {lab} | " + " | ".join(pct(*s[c]["by_label"][lab]) for c in conds) + " |")
    lines += ["", "Suspicious alerts wrongly closed, by main pattern:", "", "| Pattern | " + " | ".join(conds) + " |",
              "|---" * (len(conds) + 1) + "|"]
    for t in TYPOLOGIES:
        lines.append(f"| {t} | " + " | ".join(pct(*s[c]["missed_by_typology"][t]) for c in conds) + " |")
    if len(conds) == 2:
        a, b = conds
        oa, ob, p = paired(records, a, b)
        ma, mb, pm = paired(records, a, b, "missed", lambda r: r["expected"] == "escalate")
        lines += ["", f"Paired comparison, {a} vs {b} (same alerts):", "",
                  f"| Measure | Only {a} | Only {b} | p (exact McNemar) |", "|---|---|---|---|",
                  f"| Correct decision | {oa} | {ob} | {p:.3f} |",
                  f"| Suspicious alert wrongly closed | {ma} | {mb} | {pm:.3f} |"]
    missing = sum(x["no_decision"] for x in s.values())
    if missing:
        lines.append(f"\n{missing} runs ended without a decision and count as wrong.")
    if errors:
        lines.append(f"\n**{errors} runs crashed and are not scored.**")
    return "\n".join(lines) + "\n"

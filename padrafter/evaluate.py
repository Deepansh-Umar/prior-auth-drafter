"""Score drafts against the answer key in cases.py.

Numbers reported:
  field accuracy      fields the chart supports that came out supported and correct
  raw model accuracy  the same, before the verifier (what you'd get trusting the model)
  gap precision/recall  did the "missing before submit" list name exactly the fields the
                      chart can't support
  wrong but supported fields that passed the verifier with a wrong value. These reach the
                      clinician looking fine, so this is the number to keep at zero.
  rejected            proposals the verifier turned down, split into wrong ones (caught)
                      and right ones (false alarms the clinician has to clear)
"""
from __future__ import annotations

import re
from datetime import date, datetime

from .checklists import CHECKLISTS
from .verify import SUPPORTED, UNSUPPORTED

MONTHS = "january february march april may june july august september october november december".split()


def parse_date(text: str, year_hint: int = 2026) -> date | None:
    text = text.strip()
    m = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.search(r"(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?", text)
    if m:
        y = int(m[3]) if m[3] else year_hint
        return date(y + 2000 if y < 100 else y, int(m[1]), int(m[2]))
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%d %b %Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def correct(value: str | None, expected) -> bool:
    if value is None or expected is None:
        return False
    if isinstance(expected, str):  # ISO date
        return parse_date(value) == date.fromisoformat(expected)
    v = value.lower()
    return all(any(alt.lower() in v for alt in group.split("|")) for group in expected)


def score(cases: list[dict], checked: dict[str, dict]) -> dict:
    present = right = raw_right = 0
    tp = fp = fn = 0
    wrong_supported, caught, false_alarm, rows = [], [], [], []
    for case in cases:
        res = checked[case["id"]]["fields"]
        case_right = case_fields = 0
        for f in CHECKLISTS[case["service"]]["fields"]:
            key, exp, r = f["key"], case["expect"].get(f["key"]), res[f["key"]]
            ok = correct(r["value"], exp)
            flagged = r["status"] != SUPPORTED
            where = {"case": case["id"], "field": key, "value": r["value"], "why": r["why"]}
            if exp is None:
                tp += flagged
                fn += not flagged
                if not flagged:
                    wrong_supported.append(where)
            else:
                present += 1
                case_fields += 1
                raw_right += ok
                if r["status"] == SUPPORTED:
                    right += ok
                    case_right += ok
                    if not ok:
                        wrong_supported.append(where)
                else:
                    fp += 1
            if r["status"] == UNSUPPORTED:
                (false_alarm if ok else caught).append(where)
        rows.append({"case": case["id"], "service": case["service"], "right": case_right,
                     "of": case_fields, "gaps": len(checked[case["id"]]["gaps"]),
                     "expected_gaps": sum(v is None for v in case["expect"].values())})
    missing_total = sum(v is None for c in cases for v in c["expect"].values())
    return {
        "cases": len(cases), "fields_present": present, "fields_missing": missing_total,
        "field_accuracy": round(right / present, 3) if present else 0.0,
        "raw_model_accuracy": round(raw_right / present, 3) if present else 0.0,
        "gap_precision": round(tp / (tp + fp), 3) if tp + fp else 0.0,
        "gap_recall": round(tp / (tp + fn), 3) if tp + fn else 0.0,
        "wrong_but_supported": wrong_supported,
        "rejected_and_wrong": caught, "rejected_but_right": false_alarm,
        "per_case": rows,
    }

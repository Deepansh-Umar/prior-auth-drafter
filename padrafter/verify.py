"""Check each proposed field against the chart.

A field counts as supported only if
  1. it has a quote,
  2. the quote appears in the chart word for word (case, spacing and quote marks aside;
     a quote made of several sentences, or pieces joined by "...", passes when each
     sentence or piece appears), and
  3. every number in the value appears in the quote.

This catches made-up quotes and numbers that drifted. It does not catch a real quote that
was read the wrong way, which is why a clinician still approves every field.
docs/verify.js is the same logic for the browser; tests/test_verify.py keeps them in step.
"""
from __future__ import annotations

import re

from .checklists import CHECKLISTS

SUPPORTED, UNSUPPORTED, MISSING = "supported", "unsupported", "missing"


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[\u2018\u2019\u201c\u201d\"'`]", "", text)
    text = re.sub(r"[\u2010-\u2015]", "-", text)
    return re.sub(r"\s+", " ", text).strip()


def numbers(text: str) -> set[str]:
    """Numbers as written, with leading zeros dropped, so 12/02/2026 gives {12, 2, 2026}."""
    out = set()
    for n in re.findall(r"\d+(?:\.\d+)?", text):
        whole, _, frac = n.partition(".")
        out.add((whole.lstrip("0") or "0") + ("." + frac if frac else ""))
    return out


def quote_in_chart(quote: str, chart: str) -> bool:
    hay = normalize(chart)
    parts = [normalize(p).strip(" .,;:") for p in re.split(r"\.\.\.|\u2026|(?<=[.;])\s+(?=[A-Z])", quote)]
    parts = [p for p in parts if p]
    return bool(parts) and all(p in hay for p in parts)


def check_field(proposal: dict | None, chart: str) -> dict:
    proposal = proposal or {}
    value = proposal.get("value")
    value = "" if value is None else str(value).strip()
    quote = (proposal.get("quote") or "").strip()
    out = {"value": value or None, "quote": quote or None,
           "source": proposal.get("source"), "llm_reason": proposal.get("reason")}
    if not value or value.lower() in {"null", "none", "n/a", "not documented", "unknown"}:
        return {**out, "value": None, "status": MISSING,
                "why": proposal.get("reason") or "Not found in the chart."}
    if not quote:
        return {**out, "status": UNSUPPORTED, "why": "The draft gave no quote for this value."}
    if not quote_in_chart(quote, chart):
        return {**out, "status": UNSUPPORTED, "why": "The quoted text is not in the chart."}
    stray = sorted(numbers(value) - numbers(quote), key=lambda n: float(n))
    if stray:
        return {**out, "status": UNSUPPORTED,
                "why": f"{', '.join(stray)} in the value does not appear in the quote."}
    return {**out, "status": SUPPORTED, "why": ""}


def check_case(case: dict, proposals: dict) -> dict:
    from .draft import chart_text
    chart = chart_text(case)
    spec = CHECKLISTS[case["service"]]
    fields = {f["key"]: check_field(proposals.get(f["key"]), chart) for f in spec["fields"]}
    gaps = [{"key": f["key"], "label": f["label"], "ask": f["ask"], "why": fields[f["key"]]["why"]}
            for f in spec["fields"] if fields[f["key"]]["status"] != SUPPORTED]
    return {"fields": fields, "gaps": gaps}

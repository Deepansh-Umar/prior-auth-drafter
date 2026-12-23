"""Ask an LLM to fill a request's fields from the chart, one quote per field.

The model only proposes. Nothing it returns is shown as filled until verify.py has found
its quote in the chart.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

from .checklists import CHECKLISTS

PROMPT = """You are filling in a prior-authorization request from a home-visit chart. Use only the chart below.

Request: {service_name} ({code})

Fields:
{fields}

Rules:
- For every field return "value", "quote", "source" and "reason".
- "quote" is copied word for word from the chart: a short phrase (under 25 words) from the visit note, or one record line. It must contain the fact the value rests on, including every number in the value.
- "source" is "note" or "record".
- Write numbers and dates the way the chart writes them. For number fields give only the number.
- If the chart does not state the fact, or says the requirement was not met (a treatment never tried, a visit done by phone, a patient who drives himself to the shops), set "value" and "quote" to null and say why in "reason".
- If the chart has several candidates, use the most recent one, and only one measured under the right conditions (for oxygen: on room air, not on supplemental oxygen).
- Do not work anything out that the chart does not say.

Reply with JSON only, shaped like {{"fields": {{"<field key>": {{"value": ..., "quote": ..., "source": ..., "reason": ...}}}}}}

VISIT NOTE
{note}

RECORD
{record}
"""


def chart_text(case: dict) -> str:
    return case["note"] + "\n\n" + "\n".join(case["record"])


def build_prompt(case: dict) -> str:
    spec = CHECKLISTS[case["service"]]
    fields = "\n".join(f"- {f['key']} ({f['kind']}): {f['label']}" for f in spec["fields"])
    return PROMPT.format(service_name=spec["name"], code=spec["code"], fields=fields,
                         note=case["note"], record="\n".join(case["record"]))


def load_env(path: Path) -> None:
    """KEY=value lines into os.environ. Values are never printed."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and key and not key.startswith("#") and key.strip() not in os.environ:
            os.environ[key.strip()] = value.strip().strip('"').strip("'")


class Gemini:
    def __init__(self, model: str | None = None, min_interval: float = 6.0):
        self.key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not self.key:
            raise SystemExit("Set GEMINI_API_KEY (in the environment or a .env file).")
        self.model = model or os.getenv("GEMINI_MODEL") or "gemini-flash-lite-latest"
        self.min_interval = min_interval
        self._last = 0.0

    def fields(self, prompt: str, retries: int = 4) -> dict:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0, "responseMimeType": "application/json"}}
        for attempt in range(retries + 1):
            wait = self.min_interval - (time.time() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.time()
            req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json",
                                                  "x-goog-api-key": self.key})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.loads(r.read())
                text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"])
                return parse_fields(text)
            except urllib.error.HTTPError as e:
                if e.code not in (429, 500, 503) or attempt == retries:
                    raise SystemExit(f"Gemini returned HTTP {e.code}: {e.read()[:300]!r}")
                time.sleep(10 * 2 ** attempt)
            except (TimeoutError, urllib.error.URLError) as e:
                if attempt == retries:
                    raise SystemExit(f"Gemini did not answer: {e}")
                print(f"    no answer ({e}), retrying", flush=True)
        raise RuntimeError("unreachable")


def parse_fields(text: str) -> dict:
    text = text.strip()
    if not text.startswith("{"):
        m = re.search(r"\{.*\}", text, re.S)
        text = m.group(0) if m else "{}"
    data = json.loads(text)
    fields = data.get("fields", data)
    return {k: v for k, v in fields.items() if isinstance(v, dict)}

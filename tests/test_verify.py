import json
import shutil
import subprocess
from pathlib import Path

import pytest

from padrafter.cases import CASES
from padrafter.checklists import CHECKLISTS
from padrafter.draft import build_prompt, chart_text, parse_fields
from padrafter.evaluate import correct, parse_date
from padrafter.verify import check_case, check_field, numbers, quote_in_chart

ROOT = Path(__file__).resolve().parent.parent
CHART = "SpO2 86% on room air at rest, sitting. Rose to 93% on 2 L/min.\nEncounter 2026-12-02: home visit"


def test_supported_needs_a_real_quote_and_its_numbers():
    ok = check_field({"value": "86", "quote": "SpO2 86% on room air at rest"}, CHART)
    assert ok["status"] == "supported"
    made_up = check_field({"value": "86", "quote": "SpO2 86% at rest on room air"}, CHART)
    assert made_up["status"] == "unsupported" and "not in the chart" in made_up["why"]
    drifted = check_field({"value": "88", "quote": "SpO2 86% on room air at rest"}, CHART)
    assert drifted["status"] == "unsupported" and "88" in drifted["why"]
    assert check_field({"value": "86"}, CHART)["status"] == "unsupported"


def test_empty_values_are_missing_with_the_models_reason():
    r = check_field({"value": None, "quote": None, "reason": "Visit was by phone."}, CHART)
    assert r["status"] == "missing" and r["why"] == "Visit was by phone."
    assert check_field({"value": "not documented"}, CHART)["status"] == "missing"
    assert check_field(None, CHART)["status"] == "missing"


def test_quote_matching_ignores_case_spacing_and_joins():
    assert quote_in_chart("spo2  86%   ON room air", CHART)
    assert quote_in_chart("SpO2 86% on room air ... Rose to 93%", CHART)
    assert quote_in_chart("at rest, sitting. Rose to 93% on 2 L/min.", CHART)
    assert not quote_in_chart("SpO2 86% on 2 L/min", CHART)
    assert not quote_in_chart("", CHART)


def test_dates_in_another_format_still_match_their_numbers():
    assert numbers("12/02/2026") == numbers("2026-12-02") == {"12", "2", "2026"}
    assert check_field({"value": "2026-12-02", "quote": "Encounter 2026-12-02: home visit"}, CHART)["status"] == "supported"


def test_answer_key_matching():
    assert correct("Chronic obstructive pulmonary disease", ["COPD|chronic obstructive"])
    assert correct("exertion and at night", ["exert|walk", "night|sleep"])
    assert not correct("at night", ["exert|walk", "night|sleep"])
    assert correct("12/02/2026", "2026-12-02") and correct("2026-12-02", "2026-12-02")
    assert not correct(None, ["x"]) and not correct("anything", None)
    assert parse_date("Nov 17, 2026").isoformat() == "2026-11-17"


def test_every_case_is_well_formed():
    assert len(CASES) == 20 and len({c["id"] for c in CASES}) == 20
    for c in CASES:
        keys = [f["key"] for f in CHECKLISTS[c["service"]]["fields"]]
        assert set(c["expect"]) == set(keys), c["id"]
        prompt = build_prompt(c)
        assert c["note"] in prompt and all(k in prompt for k in keys)
        for k, exp in c["expect"].items():  # the answer key points at text that is really there
            if isinstance(exp, list):
                text = chart_text(c).lower()
                assert all(any(a.lower() in text for a in g.split("|")) for g in exp), (c["id"], k)


def test_parse_fields_accepts_wrapped_or_bare_json():
    assert parse_fields('{"fields": {"a": {"value": 1}}}') == {"a": {"value": 1}}
    assert parse_fields('Here: {"a": {"value": 1}, "b": 2}') == {"a": {"value": 1}}


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_browser_verifier_agrees_with_python():
    drafts = {}
    for name in ("drafts.json", "drafts-run1.json"):
        p = ROOT / "results" / name
        if p.exists():
            for cid, d in json.loads(p.read_text(encoding="utf-8"))["drafts"].items():
                drafts[f"{name}:{cid}"] = (cid, d)
    if not drafts:
        pytest.skip("no saved drafts")
    by_id = {c["id"]: c for c in CASES}
    jobs = [{"tag": tag, "fields": CHECKLISTS[by_id[cid]["service"]]["fields"], "proposals": d,
             "chart": chart_text(by_id[cid])} for tag, (cid, d) in drafts.items()]
    script = ("const V=require(process.argv[1]);let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{"
              "const out={};for(const j of JSON.parse(s))out[j.tag]=V.checkCase(j.fields,j.proposals,j.chart);"
              "process.stdout.write(JSON.stringify(out));});")
    res = subprocess.run(["node", "-e", script, str(ROOT / "docs" / "verify.js")],
                         input=json.dumps(jobs), capture_output=True, text=True, encoding="utf-8", check=True)
    js = json.loads(res.stdout)
    for tag, (cid, d) in drafts.items():
        py = check_case(by_id[cid], d)
        for key, r in py["fields"].items():
            assert js[tag]["fields"][key]["status"] == r["status"], (tag, key)
            assert js[tag]["fields"][key]["why"] == r["why"], (tag, key)

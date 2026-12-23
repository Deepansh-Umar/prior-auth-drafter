"""Draft every case, verify, score, and write the data the web page reads.

    python -m padrafter.run                  # drafts with Gemini, reusing saved drafts
    python -m padrafter.run --fresh          # ask the model again for every case
    python -m padrafter.run --offline        # only re-verify and re-score saved drafts

Writes results/drafts.json (raw model output), results/eval.json and docs/data/demo.json.
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

from .cases import CASES
from .checklists import CHECKLISTS
from .draft import PROMPT, Gemini, build_prompt, load_env
from .evaluate import score
from .verify import check_case

ROOT = Path(__file__).resolve().parent.parent


def summary(r: dict) -> dict:
    return {"field_accuracy": r["field_accuracy"], "raw_model_accuracy": r["raw_model_accuracy"],
            "gap_recall": r["gap_recall"], "gap_precision": r["gap_precision"],
            "wrong_but_supported": len(r["wrong_but_supported"]),
            "rejected_but_right": len(r["rejected_but_right"])}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--env", type=Path, default=ROOT / ".env")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--offline", action="store_true")
    args = ap.parse_args()

    saved_path = ROOT / "results" / "drafts.json"
    saved = json.loads(saved_path.read_text(encoding="utf-8")) if saved_path.exists() else {}
    drafts, meta = saved.get("drafts", {}), saved.get("meta", {})
    if not args.offline:
        load_env(args.env)
        llm = Gemini(args.model)
        if args.fresh or meta.get("model") != llm.model:
            drafts = {}
        for case in CASES:
            if case["id"] in drafts:
                continue
            print(f"  drafting {case['id']} ({case['service']})", flush=True)
            drafts[case["id"]] = llm.fields(build_prompt(case))
            meta = {"model": llm.model, "date": date.today().isoformat()}
            saved_path.parent.mkdir(exist_ok=True)
            saved_path.write_text(json.dumps({"meta": meta, "drafts": drafts}, indent=1), encoding="utf-8")

    checked = {c["id"]: check_case(c, drafts.get(c["id"], {})) for c in CASES}
    result = score(CASES, checked)
    result["model"], result["date"] = meta.get("model"), meta.get("date")
    (ROOT / "results" / "eval.json").write_text(json.dumps(result, indent=1), encoding="utf-8")

    history = []
    first = ROOT / "results" / "eval-run1.json"
    if first.exists():
        r1 = json.loads(first.read_text(encoding="utf-8"))
        history.append({"label": "First run, original field labels", **summary(r1)})
    history.append({"label": "After clarifying two field labels", **summary(result)})
    demo = {"model": meta.get("model"), "date": meta.get("date"), "prompt": PROMPT, "history": history,
            "checklists": CHECKLISTS, "cases": CASES, "checked": checked, "eval": result}
    out = ROOT / "docs" / "data" / "demo.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(demo, indent=1), encoding="utf-8")

    print(f"\nmodel {result['model']}  cases {result['cases']}")
    print(f"field accuracy      {result['field_accuracy']:.1%} of {result['fields_present']} fields")
    print(f"raw model accuracy  {result['raw_model_accuracy']:.1%}")
    print(f"gap precision       {result['gap_precision']:.1%}   recall {result['gap_recall']:.1%}"
          f"   ({result['fields_missing']} planted gaps)")
    print(f"wrong but supported {len(result['wrong_but_supported'])}")
    print(f"rejected and wrong  {len(result['rejected_and_wrong'])}   rejected but right "
          f"{len(result['rejected_but_right'])}")
    for w in result["wrong_but_supported"]:
        print("   wrong+supported:", w)
    for w in result["rejected_but_right"]:
        print("   false alarm:", w)


if __name__ == "__main__":
    main()

# Prior-auth drafter

Live demo: https://deepansh-umar.github.io/prior-auth-drafter/

House-call clinicians write good visit notes, then someone re-types half of them into
prior-authorization forms, and the request often goes out missing the one thing the payer
asks for. This project drafts the request from the note, shows where every value came from,
lists what is missing before anything is sent, and leaves every decision to the clinician.

All patients, clinicians and IDs here are made up. The 20 cases were written by hand.

## What it does

1. **Drafts.** The visit note, the record lines (problem list, labs, prior studies) and the
   checklist for the requested service go to an LLM (Gemini Flash-Lite). For every field it
   returns a value *and the words in the chart it took the value from*. If the chart doesn't
   say it, or says the requirement wasn't met, it leaves the field empty and says why.
2. **Checks.** Code, not the model, confirms that each quote appears in the chart and that
   every number in the value appears in the quote. A field that fails is marked "check
   this" and is never shown as filled.
3. **Lists the gaps.** Empty and failed fields turn into questions for the clinician
   ("What was the date of the face-to-face visit?"), so the gap is caught before
   submission instead of after a denial.
4. **Leaves the decision to the clinician.** Each field is approved, edited or rejected. Every action goes
   into an audit log with the time and the before and after values. Signing downloads the
   packet with its log.

Eight services are covered: home oxygen, hospital bed, power wheelchair, CPAP, home health
PT, lumbar MRI, a brand GLP-1, and foam wound dressings. The checklists are simplified
versions I wrote for this demo. They are not any payer's actual policy.

## Results

20 cases, 115 fields. 8 of those fields were left out of the charts on purpose. Some cases
also have traps: a saturation measured on oxygen next to the room-air value, an older HbA1c
next to the latest one, a phone call where a face-to-face visit is needed, a patient who
drives himself to the shops (so is not homebound), and a drug request with no metformin trial.

| | |
|---|---|
| Fields filled correctly and passed the quote check | **104 of 107 (97.2%)** |
| Planted gaps that ended up on the missing list | **8 of 8** |
| Wrong or incomplete values that passed the check | 1 |
| Right values flagged anyway (safe side, costs a click) | 2 |
| Model alone, before any check | 98.1% |

The one that got through: for PA-1003 the quote says "on room air at rest" but the value
kept only "at rest". Nothing in it is made up, so the quote check passes. This is the kind
of mistake the check can't see, and it is why a person approves every field.

The two false flags: a normal neuro exam that the model read as "not documented", and a
quote that covered only the first sentence of the findings, so the numbers in the value
weren't in it.

The first run scored 95.3% with 3 wrong values passing. Two field labels were ambiguous
(oxygen test conditions, and the medical reason for a hospital bed), so I reworded them and
ran again. The prompt and the cases didn't change. With 20 cases there is no held-out set,
so treat this as a smoke test, not a benchmark. The full numbers per case are on the
Results page of the demo and in `results/eval.json`.

## Run it

Python 3.10+, standard library only.

```
python -m padrafter.run --offline      # re-check and re-score the saved drafts
python -m padrafter.run                # draft again (needs GEMINI_API_KEY in .env)
python -m pytest                       # includes a check that the browser verifier agrees with Python
cd docs && python -m http.server       # open http://localhost:8000
```

The page is static. It reads `docs/data/demo.json`, which `run.py` writes. "Try a note"
sends your note with the same prompt straight from the browser to Gemini, using a key you
paste in. The key is held only for that request.

## Layout

```
padrafter/checklists.py   what each service needs, and the question to ask when it's missing
padrafter/cases.py        the 20 synthetic cases and their answer key
padrafter/draft.py        prompt and Gemini call
padrafter/verify.py       quote and number checks (docs/verify.js is the same for the browser)
padrafter/evaluate.py     scoring
docs/                     the review page (plain HTML, CSS and JS)
```

## What I'd do next

- More cases, written by someone who has done prior auths, with a held-out half.
- Check that a quote supports the value it was used for, not just that it exists. That
  check would have caught PA-1003.
- Read FHIR resources directly instead of record lines as text.
- Track the payer's reason for each denial and feed it back into the checklists.

## License

MIT

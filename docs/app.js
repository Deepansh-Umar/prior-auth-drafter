// Review screen for drafted prior-auth requests. Plain JS, no build step.
"use strict";

const $ = (sel, el = document) => el.querySelector(sel);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const pct = x => (x * 100).toFixed(1).replace(/\.0$/, "") + "%";
const fmtDate = iso => { if (!iso) return ""; const [y, m, d] = iso.split("-"); return `${m}/${d}/${y}`; };
const now = () => new Date().toISOString();

let DATA = null;
let current = null;
const live = { case: null, checked: null, review: null };

// ---------- review state (kept in this browser only) ----------
const storeKey = id => `pad:v1:${id}`;
function loadReview(id) {
  if (id === "YOUR-NOTE") return live.review || (live.review = { fields: {}, log: [], signed: null });
  try { return JSON.parse(localStorage.getItem(storeKey(id))) || { fields: {}, log: [], signed: null }; }
  catch { return { fields: {}, log: [], signed: null }; }
}
function saveReview(id, r) {
  if (id === "YOUR-NOTE") { live.review = r; return; }
  try { localStorage.setItem(storeKey(id), JSON.stringify(r)); } catch { /* private mode: keep in memory */ }
}

function fieldState(checked, review, key) {
  const c = checked.fields[key], d = review.fields[key];
  if (d) return { ...d, base: c };
  return { state: "open", value: c.value, base: c };
}
function openItems(spec, checked, review) {
  let check = 0, missing = 0, undecided = 0;
  for (const f of spec.fields) {
    const s = fieldState(checked, review, f.key);
    if (s.state === "open") {
      undecided++;
      if (s.base.status === "unsupported") check++;
      if (s.base.status === "missing") missing++;
    } else if (s.state === "rejected") { undecided++; missing++; }
  }
  return { check, missing, undecided };
}

// ---------- quote highlighting ----------
function quoteRegex(part) {
  const words = part.trim().replace(/^[ .,;:"'\u201c\u201d]+|[ .,;:"'\u201c\u201d]+$/g, "")
    .split(/\s+/).filter(Boolean).map(w => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/["'\u2018\u2019\u201c\u201d]/g, "[\"'\u2018\u2019\u201c\u201d]?"));
  return words.length ? new RegExp(words.join("\\s+"), "i") : null;
}
function findRanges(text, checked) {
  const ranges = [];
  for (const [key, r] of Object.entries(checked.fields)) {
    if (!r.quote) continue;
    for (const part of r.quote.split(/\.\.\.|\u2026|(?<=[.;])\s+(?=[A-Z])/)) {
      const rx = quoteRegex(part);
      const m = rx && rx.exec(text);
      if (m) ranges.push([m.index, m.index + m[0].length, key]);
    }
  }
  return ranges;
}
function highlight(text, checked) {
  const ranges = findRanges(text, checked);
  if (!ranges.length) return esc(text);
  const cuts = new Set([0, text.length]);
  ranges.forEach(([a, b]) => { cuts.add(a); cuts.add(b); });
  const pts = [...cuts].sort((a, b) => a - b);
  let html = "";
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const keys = ranges.filter(([s, e]) => s <= a && e >= b).map(r => r[2]);
    const seg = esc(text.slice(a, b));
    html += keys.length ? `<mark class="q" data-keys="${[...new Set(keys)].join(" ")}" title="Quoted for: ${esc(keys.join(", "))}">${seg}</mark>` : seg;
  }
  return html;
}

// ---------- rendering one request ----------
function renderRequest(container, kase, checked, opts = {}) {
  const spec = DATA.checklists[kase.service];
  const review = loadReview(kase.id);
  const p = kase.patient || {};
  container.innerHTML = `
    <article class="sheet note-sheet">
      <p class="kicker">Visit note</p>
      <h2>${esc(p.name || "Your note")}</h2>
      <div class="note-meta">
        ${kase.visit_date ? `<span>Visit <b>${fmtDate(kase.visit_date)}</b></span>` : ""}
        ${kase.clinician ? `<span>Clinician <b>${esc(kase.clinician)}</b></span>` : ""}
        ${p.dob ? `<span>DOB <b>${fmtDate(p.dob)}</b></span>` : ""}
      </div>
      <div class="note-body">${highlight(kase.note, checked)}</div>
      ${kase.record && kase.record.length ? `<div class="record"><h3>Record</h3><ul>${kase.record.map(l => `<li>${highlight(l, checked)}</li>`).join("")}</ul></div>` : ""}
    </article>
    <article class="sheet packet">
      <p class="kicker">Prior-authorization request</p>
      <h2>${esc(spec.name)}</h2>
      <dl class="packet-head">
        <div><dt>Request</dt><dd class="code">${esc(kase.id)}</dd></div>
        <div><dt>Code</dt><dd class="code">${esc(spec.code)}</dd></div>
        ${p.member_id ? `<div><dt>Member ID</dt><dd class="code">${esc(p.member_id)}</dd></div>` : ""}
        ${p.dob ? `<div><dt>Date of birth</dt><dd>${fmtDate(p.dob)}</dd></div>` : ""}
        ${kase.clinician ? `<div><dt>Ordering clinician</dt><dd>${esc(kase.clinician)}</dd></div>` : ""}
      </dl>
      <p class="from-record">${p.member_id ? "Patient and plan details are copied from the record as they are. Fields below are drafted from the note and need your decision." : "Fields below are drafted from your note and need your decision."}</p>
      <ol class="fields"></ol>
      <div class="gaps"></div>
      <div class="sign"></div>
      <details class="log"><summary>Audit log</summary><ol></ol></details>
    </article>`;

  const list = $(".fields", container);
  const tpl = $("#tpl-field");
  for (const f of spec.fields) {
    const li = tpl.content.firstElementChild.cloneNode(true);
    li.dataset.key = f.key;
    list.appendChild(li);
  }

  const update = () => {
    for (const f of spec.fields) paintField($(`.field[data-key="${f.key}"]`, list), f, checked, review);
    paintGaps($(".gaps", container), spec, checked, review);
    paintSign($(".sign", container), spec, checked, review, kase);
    paintLog($(".log ol", container), review);
    $(".log summary", container).textContent = `Audit log (${review.log.length})`;
    if (opts.onChange) opts.onChange();
  };

  const record = (key, action, before, after) => {
    review.log.push({ at: now(), field: key, action, before: before ?? null, after: after ?? null });
  };

  list.addEventListener("click", e => {
    const btn = e.target.closest("button");
    if (!btn) return;
    const li = btn.closest(".field"), key = li.dataset.key;
    const s = fieldState(checked, review, key), drafted = checked.fields[key].value;
    if (btn.classList.contains("field-quote")) return focusQuote(container, key);
    if (review.signed) return;
    if (btn.classList.contains("act-approve")) {
      review.fields[key] = { state: "approved", value: drafted };
      record(key, "approved", drafted, drafted);
    } else if (btn.classList.contains("act-reject")) {
      review.fields[key] = { state: "rejected", value: null };
      record(key, "rejected", s.value, null);
    } else if (btn.classList.contains("act-undo")) {
      record(key, `undo ${s.state}`, s.value, drafted);
      delete review.fields[key];
    } else if (btn.classList.contains("act-edit")) {
      $(".field-edit", li).hidden = false;
      $(".field-actions", li).hidden = true;
      const inp = $(".edit-input", li);
      inp.value = s.value || "";
      inp.focus();
      return;
    } else if (btn.classList.contains("act-cancel")) {
      $(".field-edit", li).hidden = true;
      $(".field-actions", li).hidden = false;
      return;
    } else if (btn.classList.contains("act-save")) {
      const v = $(".edit-input", li).value.trim();
      if (!v) { $(".edit-input", li).focus(); return; }
      const state = drafted ? "edited" : "entered";
      review.fields[key] = { state, value: v };
      record(key, state, s.value, v);
      $(".field-edit", li).hidden = true;
    } else return;
    saveReview(kase.id, review);
    update();
  });
  list.addEventListener("keydown", e => {
    if (e.target.classList.contains("edit-input")) {
      if (e.key === "Enter") $(".act-save", e.target.closest(".field")).click();
      if (e.key === "Escape") $(".act-cancel", e.target.closest(".field")).click();
    }
  });
  $(".note-sheet", container).addEventListener("click", e => {
    const m = e.target.closest("mark.q");
    if (!m) return;
    const key = m.dataset.keys.split(" ")[0];
    focusQuote(container, key, false);
    const li = $(`.field[data-key="${key}"]`, container);
    li.scrollIntoView({ behavior: "smooth", block: "center" });
  });
  container.onclick = e => {  // assigned, not added: re-rendering must not stack handlers
    if (e.target.matches(".act-sign")) {
      review.signed = now();
      record("*", "signed", null, null);
      saveReview(kase.id, review);
      download(kase, spec, checked, review);
      update();
    } else if (e.target.matches(".act-download")) {
      download(kase, spec, checked, review);
    } else if (e.target.matches(".reset")) {
      if (kase.id === "YOUR-NOTE") live.review = null; else localStorage.removeItem(storeKey(kase.id));
      renderRequest(container, kase, checked, opts);
      if (opts.onChange) opts.onChange();
    }
  };
  update();
}

const MARK = {
  supported: "Quote found in chart", unsupported: "Check this", missing: "Missing",
  approved: "Approved", edited: "Edited by clinician", entered: "Entered by clinician", rejected: "Rejected",
};

function paintField(li, f, checked, review) {
  const s = fieldState(checked, review, f.key), c = s.base;
  const signed = !!review.signed;
  li.className = "field" + (s.state === "open" ? "" : ` decided ${s.state === "rejected" ? "rejected" : "approved"}`);
  $(".field-label", li).textContent = f.label;
  const mark = $(".mark", li);
  const key = s.state === "open" ? c.status : s.state;
  mark.className = "mark " + key;
  mark.textContent = MARK[key];
  const val = $(".field-value", li);
  val.classList.toggle("empty", !s.value);
  if ((s.state === "edited" || s.state === "rejected") && c.value) {
    val.innerHTML = `<s>${esc(c.value)}</s>${s.value ? esc(s.value) : ""}`;
  } else {
    val.textContent = s.value || "Not in the chart";
  }
  const q = $(".field-quote", li);
  q.hidden = !c.quote;
  if (c.quote) q.innerHTML = `\u201c${esc(c.quote)}\u201d<span class="src">${esc(c.source || "")}</span>`;
  const why = s.state === "open" ? (c.status === "missing" ? `Ask: ${f.ask}` : c.why) : "";
  $(".field-why", li).textContent = why;
  const open = s.state === "open";
  $(".act-approve", li).hidden = signed || !open || !c.value;
  $(".act-edit", li).hidden = signed || !(open || s.state === "rejected");
  $(".act-edit", li).textContent = c.value || s.state === "rejected" ? "Edit" : "Add value";
  $(".act-reject", li).hidden = signed || !open || !c.value;
  $(".act-undo", li).hidden = signed || open;
  $(".field-actions", li).hidden = signed || !$(".field-edit", li).hidden;
}

function paintGaps(box, spec, checked, review) {
  const items = spec.fields.filter(f => {
    const s = fieldState(checked, review, f.key);
    return s.state === "rejected" || (s.state === "open" && s.base.status !== "supported");
  });
  box.classList.toggle("clear", !items.length);
  box.innerHTML = items.length
    ? `<h3>Missing before submit (${items.length})</h3><ol>${items.map(f => {
        const c = checked.fields[f.key];
        const note = c.status === "unsupported" ? `Draft says \u201c${esc(c.value)}\u201d, but ${esc(c.why.charAt(0).toLowerCase() + c.why.slice(1))}` : "";
        return `<li>${esc(f.ask)}${note ? `<small>${note}</small>` : ""}</li>`;
      }).join("")}</ol>`
    : `<h3>Nothing missing</h3><p style="margin:0">Every field has a value the chart supports, or one you entered.</p>`;
}

function paintSign(box, spec, checked, review, kase) {
  const { undecided } = openItems(spec, checked, review);
  if (review.signed) {
    box.innerHTML = `<span class="signed-stamp">Signed ${new Date(review.signed).toLocaleString()}</span>
      <span><button type="button" class="btn btn-ghost btn-sm act-download">Download packet</button>
      <button type="button" class="reset">Start this one over</button></span>`;
    return;
  }
  box.innerHTML = `<span class="sign-note">${undecided ? `${undecided} field${undecided > 1 ? "s" : ""} still need${undecided > 1 ? "" : "s"} a decision.` : "Ready to sign."}
      ${review.log.length ? ` <button type="button" class="reset">Start over</button>` : ""}</span>
    <button type="button" class="btn btn-primary act-sign" ${undecided ? "disabled" : ""}>Sign and download</button>`;
}

function paintLog(ol, review) {
  ol.innerHTML = review.log.length ? review.log.slice().reverse().map(e =>
    `<li><time>${new Date(e.at).toLocaleTimeString()}</time>${esc(e.action)}${e.field !== "*" ? ` ${esc(e.field)}` : ""}${
      e.before !== e.after && (e.before || e.after) ? `: ${esc(e.before ?? "(empty)")} \u2192 ${esc(e.after ?? "(empty)")}` : ""}</li>`).join("")
    : "<li>No actions yet.</li>";
}

function focusQuote(container, key, scroll = true) {
  container.querySelectorAll("mark.q.active").forEach(m => m.classList.remove("active"));
  const marks = [...container.querySelectorAll("mark.q")].filter(m => m.dataset.keys.split(" ").includes(key));
  marks.forEach(m => m.classList.add("active"));
  if (scroll && marks[0]) marks[0].scrollIntoView({ behavior: "smooth", block: "center" });
}

function download(kase, spec, checked, review) {
  const packet = {
    request: kase.id, service: spec.name, code: spec.code, patient: kase.patient || null,
    clinician: kase.clinician || null, signed_at: review.signed,
    fields: Object.fromEntries(spec.fields.map(f => {
      const s = fieldState(checked, review, f.key);
      return [f.key, { label: f.label, value: s.value, decision: s.state, drafted_value: checked.fields[f.key].value,
                       quote: checked.fields[f.key].quote, check: checked.fields[f.key].status }];
    })),
    audit_log: review.log,
    note: "Synthetic demo data.",
  };
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(packet, null, 2)], { type: "application/json" }));
  a.download = `${kase.id}-packet.json`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

// ---------- queue ----------
function renderQueue() {
  const ol = $("#queue"), sel = $("#queue-select");
  let waiting = 0;
  ol.innerHTML = ""; sel.innerHTML = "";
  for (const c of DATA.cases) {
    const spec = DATA.checklists[c.service], review = loadReview(c.id), checked = DATA.checked[c.id];
    const n = openItems(spec, checked, review);
    if (!review.signed) waiting++;
    const state = review.signed ? `<span class="n-done">Signed</span>`
      : [n.check ? `<span class="n-check">${n.check} to check</span>` : "",
         n.missing ? `<span class="n-miss">${n.missing} missing</span>` : "",
         !n.check && !n.missing ? `<span>${n.undecided ? `${n.undecided} to approve` : "Ready to sign"}</span>` : ""].join("");
    const li = document.createElement("li");
    li.innerHTML = `<button type="button" class="queue-item" data-id="${c.id}" ${c.id === current ? 'aria-current="true"' : ""}>
      <span class="qi-top">${esc(c.patient.name)}<span class="qi-id">${c.id}</span></span>
      <span class="qi-svc">${esc(spec.name)}</span>
      <span class="qi-state">${state}</span></button>`;
    ol.appendChild(li);
    const o = new Option(`${c.id} \u00b7 ${c.patient.name} \u00b7 ${spec.name}${review.signed ? " (signed)" : ""}`, c.id);
    o.selected = c.id === current;
    sel.appendChild(o);
  }
  $("#queue-count").textContent = `\u00b7 ${waiting}`;
}

function openCase(id, push = true) {
  current = id;
  const kase = DATA.cases.find(c => c.id === id);
  renderRequest($("#workspace"), kase, DATA.checked[id], { onChange: renderQueue });
  renderQueue();
  if (push) history.replaceState(null, "", `#${id}`);
}

// ---------- results ----------
function renderResults() {
  const e = DATA.eval;
  const flaggedPresent = [];
  for (const c of DATA.cases) for (const [k, r] of Object.entries(DATA.checked[c.id].fields))
    if (r.status !== "supported" && c.expect[k] != null) flaggedPresent.push({ case: c.id, field: k, r });
  const label = (id, key) => DATA.checklists[DATA.cases.find(c => c.id === id).service].fields.find(f => f.key === key).label;
  const link = id => `<a href="#${id}" data-open="${id}">${id}</a>`;

  $("#view-results").innerHTML = `
    <div class="results-grid">
      <article class="sheet">
        <p class="kicker">Evaluation</p>
        <h2>${e.cases} synthetic cases, ${e.fields_present + e.fields_missing} fields</h2>
        <p class="lede">Drafted by <code>${esc(DATA.model)}</code> on ${esc(DATA.date)}, then checked by code against an answer key written with the cases. ${e.fields_missing} fields were left out of the charts on purpose.</p>
        <table class="tally"><tbody>
          <tr><td><span class="what">Fields filled correctly and passed the quote check</span><span class="how">of the ${e.fields_present} fields the chart supports</span></td><td class="num">${pct(e.field_accuracy)}</td></tr>
          <tr><td><span class="what">Planted gaps that landed on the missing list</span><span class="how">nothing the chart lacks was shown as filled</span></td><td class="num good">${Math.round(e.gap_recall * e.fields_missing)} of ${e.fields_missing}</td></tr>
          <tr><td><span class="what">Wrong or incomplete values that passed the check</span><span class="how">these look fine to a reviewer, so this is the number to drive to zero</span></td><td class="num">${e.wrong_but_supported.length}</td></tr>
          <tr><td><span class="what">Right values flagged anyway</span><span class="how">safe direction: costs the clinician a click</span></td><td class="num">${flaggedPresent.length}</td></tr>
          <tr><td><span class="what">Model alone, before any check</span><span class="how">same fields, trusting every value</span></td><td class="num">${pct(e.raw_model_accuracy)}</td></tr>
        </tbody></table>

        <h3 style="margin-top:26px">Where it went wrong</h3>
        <ul class="misses">
          ${e.wrong_but_supported.map(w => `<li>${link(w.case)} ${esc(label(w.case, w.field))}: drafted <code>${esc(w.value ?? "empty")}</code>. ${esc(NOTES[`${w.case}:${w.field}`] || "Passed the quote check but does not match the answer key.")}</li>`).join("")}
          ${flaggedPresent.map(w => `<li>${link(w.case)} ${esc(label(w.case, w.field))}: flagged ${w.r.status === "missing" ? "as missing" : "for checking"} although the chart has it. ${esc(NOTES[`${w.case}:${w.field}`] || w.r.why)}</li>`).join("")}
        </ul>
      </article>
      <aside class="sheet">
        <p class="kicker">Runs</p>
        <div class="table-wrap"><table class="cases history"><thead><tr><th>Run</th><th class="n">Correct</th><th class="n">Wrong, passed</th></tr></thead><tbody>
          ${(DATA.history || []).map(h => `<tr><td style="white-space:normal">${esc(h.label)}</td><td class="n">${pct(h.field_accuracy)}</td><td class="n">${h.wrong_but_supported}</td></tr>`).join("")}
        </tbody></table></div>
        <p class="lede" style="margin-top:10px">Between runs I reworded two field labels that were ambiguous (oxygen test conditions, the medical reason for a hospital bed). The prompt and cases did not change. With 20 cases there is no held-out set, so read these as a smoke test, not a benchmark.</p>
        <p class="kicker" style="margin-top:18px">Per case</p>
        <div class="table-wrap"><table class="cases"><thead><tr><th>Case</th><th>Service</th><th class="n">Correct</th><th class="n">Flagged</th></tr></thead><tbody>
          ${e.per_case.map(r => `<tr><td class="id">${link(r.case)}</td><td>${esc(DATA.checklists[r.service].name)}</td><td class="n">${r.right}/${r.of}</td><td class="n">${r.gaps}${r.expected_gaps ? ` <span style="color:var(--dim)">(${r.expected_gaps} planted)</span>` : ""}</td></tr>`).join("")}
        </tbody></table></div>
      </aside>
    </div>`;
}

const NOTES = {
  "PA-1003:test_condition": "The quote says \u201con room air at rest\u201d; the value kept only \u201cat rest\u201d. The quote check passes because nothing in it is made up, so the reviewer has to catch the omission.",
  "PA-1001:test_condition": "Left out \u201croom air\u201d, which the quote contains.",
  "PA-1005:positioning_need": "Gave the caregiver problem instead of the medical reason (aspiration risk).",
  "PA-1012:neuro_findings": "The value is right, but its quote covers only the first sentence, so 3/5 and 40 are not in it. The check flags it and the reviewer clears it.",
  "PA-1020:neuro_findings": "The model read a normal neuro exam as \u201cnot documented\u201d. It lands on the missing list, which is the safe side; the reviewer enters the normal findings.",
  "PA-1006:lower_devices": "The quote stitched two sentences that aren't next to each other in the note.",
};

// ---------- try your own note ----------
const EXAMPLE = {
  service: "oxygen",
  note: `Home visit 12/21/2026. 74-year-old woman with COPD and obesity, more breathless over the last month; now stops twice walking to the mailbox.

SpO2 90% on room air at rest. Walked the hallway for 3 minutes: SpO2 dropped to 86% on room air, back to 91% on 2 L/min.

Plan: oxygen 2 L/min by nasal cannula with exertion. Recheck in 6 weeks.`,
  record: "Problem list: J44.9 Chronic obstructive pulmonary disease, unspecified\nEncounter 2026-12-21: home visit (face-to-face)",
};

function buildPrompt(service, note, record) {
  const spec = DATA.checklists[service];
  const vals = {
    service_name: spec.name, code: spec.code, note, record,
    fields: spec.fields.map(f => `- ${f.key} (${f.kind}): ${f.label}`).join("\n"),
  };
  return DATA.prompt.replace(/\{(\w+)\}|\{\{|\}\}/g, (m, name) => name ? vals[name] : m[0]);
}

async function draftLive(ev) {
  ev.preventDefault();
  const service = $("#try-service").value, note = $("#try-note").value.trim();
  const record = $("#try-record").value.split("\n").map(s => s.trim()).filter(Boolean);
  const key = $("#try-key").value.trim();
  const status = $("#try-status"), out = $("#try-out"), go = $("#try-go");
  if (!note || !key) return;
  go.disabled = true;
  status.className = "try-status"; status.textContent = "Drafting\u2026";
  out.innerHTML = `<article class="sheet"><div class="skeleton" style="width:40%"></div><div class="skeleton"></div><div class="skeleton" style="width:85%"></div></article>
                   <article class="sheet"><div class="skeleton" style="width:55%"></div><div class="skeleton"></div><div class="skeleton"></div><div class="skeleton" style="width:70%"></div></article>`;
  try {
    const model = DATA.model || "gemini-flash-lite-latest";
    const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-goog-api-key": key },
      body: JSON.stringify({ contents: [{ role: "user", parts: [{ text: buildPrompt(service, note, record.join("\n")) }] }],
                             generationConfig: { temperature: 0, responseMimeType: "application/json" } }),
    });
    const body = await res.json();
    if (!res.ok) throw new Error(body.error?.message || `HTTP ${res.status}`);
    const text = body.candidates[0].content.parts.map(p => p.text || "").join("");
    const parsed = JSON.parse(text.slice(text.indexOf("{"), text.lastIndexOf("}") + 1));
    const proposals = parsed.fields || parsed;
    const kase = { id: "YOUR-NOTE", service, note, record, patient: { name: "Your note" } };
    const chart = note + "\n\n" + record.join("\n");
    const checked = Verify.checkCase(DATA.checklists[service].fields, proposals, chart);
    live.review = null;
    renderRequest(out, kase, checked);
    const g = checked.gaps.length;
    status.textContent = `Done. ${g ? `${g} field${g > 1 ? "s" : ""} on the missing list.` : "Nothing missing."}`;
  } catch (err) {
    out.innerHTML = "";
    status.className = "try-status err";
    status.textContent = `Couldn't draft: ${err.message}`;
  } finally {
    go.disabled = false;
  }
}

// ---------- views ----------
function show(view) {
  document.querySelectorAll(".view").forEach(v => v.hidden = v.id !== `view-${view}`);
  document.querySelectorAll(".views button").forEach(b =>
    b.dataset.view === view ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current"));
  if (view === "results") renderResults();
}

async function init() {
  try {
    DATA = await (await fetch("data/demo.json")).json();
  } catch {
    $("#workspace").innerHTML = `<article class="sheet"><h2>Couldn't load the cases</h2><p class="lede">Open this page through a web server (for example <code>python -m http.server</code> in the docs folder), not as a file.</p></article>`;
    return;
  }
  document.querySelectorAll(".views button").forEach(b => b.addEventListener("click", () => show(b.dataset.view)));
  $("#queue").addEventListener("click", e => { const b = e.target.closest(".queue-item"); if (b) { openCase(b.dataset.id); window.scrollTo({ top: 0, behavior: "smooth" }); } });
  $("#queue-select").addEventListener("change", e => openCase(e.target.value));
  $("#view-results").addEventListener("click", e => {
    const a = e.target.closest("[data-open]");
    if (a) { e.preventDefault(); show("review"); openCase(a.dataset.open); window.scrollTo({ top: 0 }); }
  });
  const svc = $("#try-service");
  for (const [k, s] of Object.entries(DATA.checklists)) svc.appendChild(new Option(`${s.name} (${s.code})`, k));
  $("#try-example").addEventListener("click", () => {
    svc.value = EXAMPLE.service; $("#try-note").value = EXAMPLE.note; $("#try-record").value = EXAMPLE.record;
  });
  $("#try-form").addEventListener("submit", draftLive);

  const hash = location.hash.slice(1);
  openCase(DATA.cases.some(c => c.id === hash) ? hash : DATA.cases[0].id, false);
}
init();

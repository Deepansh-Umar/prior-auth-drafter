// Same checks as padrafter/verify.py, for drafts made in the browser.
// tests/test_verify.py runs both on the same inputs.
(function (root) {
  const SUPPORTED = "supported", UNSUPPORTED = "unsupported", MISSING = "missing";

  function normalize(text) {
    return text.toLowerCase()
      .replace(/[\u2018\u2019\u201c\u201d"'`]/g, "")
      .replace(/[\u2010-\u2015]/g, "-")
      .replace(/\s+/g, " ").trim();
  }

  function numbers(text) {
    const out = new Set();
    for (const n of text.match(/\d+(?:\.\d+)?/g) || []) {
      const [whole, frac] = n.split(".");
      out.add((whole.replace(/^0+/, "") || "0") + (frac ? "." + frac : ""));
    }
    return out;
  }

  function quoteInChart(quote, chart) {
    const hay = normalize(chart);
    const parts = quote.split(/\.\.\.|\u2026|(?<=[.;])\s+(?=[A-Z])/)
      .map(p => normalize(p).replace(/^[ .,;:]+|[ .,;:]+$/g, ""))
      .filter(Boolean);
    return parts.length > 0 && parts.every(p => hay.includes(p));
  }

  function checkField(proposal, chart) {
    proposal = proposal || {};
    let value = proposal.value == null ? "" : String(proposal.value).trim();
    const quote = (proposal.quote || "").trim();
    const out = { value: value || null, quote: quote || null,
                  source: proposal.source || null, llm_reason: proposal.reason || null };
    if (!value || ["null", "none", "n/a", "not documented", "unknown"].includes(value.toLowerCase()))
      return { ...out, value: null, status: MISSING, why: proposal.reason || "Not found in the chart." };
    if (!quote) return { ...out, status: UNSUPPORTED, why: "The draft gave no quote for this value." };
    if (!quoteInChart(quote, chart)) return { ...out, status: UNSUPPORTED, why: "The quoted text is not in the chart." };
    const q = numbers(quote);
    const stray = [...numbers(value)].filter(n => !q.has(n)).sort((a, b) => a - b);
    if (stray.length) return { ...out, status: UNSUPPORTED, why: `${stray.join(", ")} in the value does not appear in the quote.` };
    return { ...out, status: SUPPORTED, why: "" };
  }

  function checkCase(fields, proposals, chart) {
    const checked = {};
    for (const f of fields) checked[f.key] = checkField(proposals[f.key], chart);
    const gaps = fields.filter(f => checked[f.key].status !== SUPPORTED)
      .map(f => ({ key: f.key, label: f.label, ask: f.ask, why: checked[f.key].why }));
    return { fields: checked, gaps };
  }

  root.Verify = { normalize, numbers, quoteInChart, checkField, checkCase, SUPPORTED, UNSUPPORTED, MISSING };
  if (typeof module !== "undefined") module.exports = root.Verify;
})(typeof window !== "undefined" ? window : globalThis);

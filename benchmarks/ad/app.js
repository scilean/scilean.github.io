"use strict";
/* The AD benchmark viewer: GradBench results of SciLean (NumLeanAD) and the hand-written C++ tool. It follows the BLAS
   viewer of NumLeanPerf (benchmarks/site/app.js there). No dependencies. The data is results.json, made by
   scripts/ad_results.py from the logs of a GradBench run. */

const TOOLS = [
  { id: "scilean", color: "--s-scilean", marker: "circle", dash: "" },
  { id: "manual", color: "--s-manual", marker: "triangle", dash: "6 3" },
];

function fmtTime(s) {
  if (s >= 1) return s.toPrecision(3) + " s";
  if (s >= 1e-3) return (s * 1e3).toPrecision(3) + " ms";
  if (s >= 1e-6) return (s * 1e6).toPrecision(3) + " µs";
  return (s * 1e9).toPrecision(3) + " ns";
}
function fmtRatio(x) {
  if (x >= 100) return x.toFixed(0) + "×";
  if (x >= 1) return x.toPrecision(3) + "×";
  return x.toPrecision(2) + "×";
}
function logTicks(lo, hi) {
  const ticks = [], e0 = Math.floor(Math.log10(lo)), e1 = Math.ceil(Math.log10(hi)), dense = e1 - e0 <= 3;
  for (let e = e0; e <= e1; e++) for (const m of dense ? [1, 2, 5] : [1]) {
    const v = m * 10 ** e;
    if (v >= lo * 0.999 && v <= hi * 1.001) ticks.push(v);
  }
  return ticks;
}
/** A short label of an input for the axis: `ba10_n1197_m…` is `ba10`, `2_5_1000` stays. */
function shortInput(s) {
  const m = /^([a-z]+\d+)_/.exec(s);
  return m ? m[1] : s;
}

(function () {
  const $ = (id) => document.getElementById(id);
  const SVGNS = "http://www.w3.org/2000/svg";
  const RESULTS = document.currentScript?.dataset.results || "results.json";
  const state = { doc: null, sel: {}, hidden: new Set() };

  function el(tag, attrs, parent) {
    const e = document.createElementNS(SVGNS, tag);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
    if (parent) parent.appendChild(e);
    return e;
  }
  function cssVar(name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); }
  function fill(sel, options, value) {
    sel.innerHTML = "";
    for (const [v, label] of options) {
      const o = document.createElement("option");
      o.value = v; o.textContent = label; sel.appendChild(o);
    }
    if (options.some(([v]) => v === value)) sel.value = value;
  }
  function readHash() { state.sel = Object.fromEntries(new URLSearchParams(location.hash.slice(1)).entries()); }
  function writeHash() {
    const h = new URLSearchParams();
    for (const [k, v] of Object.entries(state.sel)) if (v) h.set(k, v);
    history.replaceState(null, "", "#" + h.toString());
  }
  const toolName = (id) => state.doc.tools[id] || id;

  function refresh() {
    const doc = state.doc;
    const evals = Object.keys(doc.evals);
    const ev = evals.includes(state.sel.e) ? state.sel.e : evals[0];
    state.sel.e = ev;
    fill($("evalSel"), evals.map((e) => [e, `${doc.evals[e].title} (${e})`]), ev);
    const E = doc.evals[ev];
    const fns = [...new Set(Object.values(E.tools).flatMap((t) => t.points.map((p) => p.function)))];
    const fnLabel = (f) => f === E.primal ? `${f} (primal)` : f === E.derivative ? `${f} (derivative)` : f;
    const fn = fns.includes(state.sel.f) ? state.sel.f : (fns.includes(E.derivative) ? E.derivative : fns[0]);
    state.sel.f = fn;
    fill($("fnSel"), fns.map((f) => [f, fnLabel(f)]), fn);
    const hasBoth = Object.keys(E.tools).length > 1;
    const metric = hasBoth && state.sel.metric === "ratio" ? "ratio" : "time";
    state.sel.metric = metric;
    fill($("metricSel"), [["time", "Time per call"]].concat(hasBoth ? [["ratio", "SciLean ÷ C++"]] : []), metric);
    const stat = state.sel.stat === "min" ? "min" : "mean";
    state.sel.stat = stat;
    $("statSel").value = stat;
    writeHash();
    render(E, fn, metric, stat);
  }

  /** The points of one view: inputs in the eval's order, and per tool {input: point}. */
  function view(E, fn) {
    const inputs = [], byTool = {};
    for (const [id, t] of Object.entries(E.tools)) {
      byTool[id] = {};
      for (const p of t.points) if (p.function === fn) {
        if (!inputs.includes(p.input)) inputs.push(p.input);
        byTool[id][p.input] = p;
      }
    }
    return { inputs, byTool };
  }

  function value(metric, stat, id, input, byTool) {
    const p = byTool[id]?.[input];
    if (!p || p[stat] == null) return null;
    if (metric === "time") return p[stat];
    const c = byTool.manual?.[input];
    return id === "scilean" && c && c[stat] ? p[stat] / c[stat] : null;
  }

  function render(E, fn, metric, stat) {
    const doc = state.doc, { inputs, byTool } = view(E, fn);
    const badges = $("badges"); badges.innerHTML = "";
    const add = (text, cls) => { const s = document.createElement("span"); s.className = "badge " + (cls || ""); s.textContent = text; badges.appendChild(s); };
    add(`run of ${doc.date}`);
    add(doc.machine);
    add(`NumLeanAD ${doc.numleanad.slice(0, 8)}`);
    const wrong = Object.entries(byTool).flatMap(([id, ps]) => Object.values(ps).filter((p) => p.valid === false).map(() => id));
    if (wrong.length) add(`wrong outputs: ${[...new Set(wrong)].map(toolName).join(", ")}`, "warn");

    $("evalDesc").textContent = (stat === "mean"
      ? "A time is the mean of all runs of a call, as GradBench scores it, the first run included."
      : "A time is the fastest run of a call.")
      + (metric === "ratio" ? " Below 1×, SciLean is faster than the C++." : "")
      + (Object.keys(E.tools).length < 2 ? " GradBench has no hand-written C++ for this eval." : "");

    const tools = TOOLS.filter((t) => E.tools[t.id]);
    const legend = $("legend"); legend.innerHTML = "";
    for (const info of tools) {
      const lab = document.createElement("label");
      const cb = document.createElement("input"); cb.type = "checkbox"; cb.checked = !state.hidden.has(info.id);
      cb.disabled = metric === "ratio";
      cb.addEventListener("change", () => { cb.checked ? state.hidden.delete(info.id) : state.hidden.add(info.id); render(E, fn, metric, stat); });
      const sw = document.createElementNS(SVGNS, "svg"); sw.setAttribute("class", "sw"); sw.setAttribute("viewBox", "0 0 22 10");
      el("line", { x1: 0, x2: 22, y1: 5, y2: 5, stroke: `var(${info.color})`, "stroke-width": 2, "stroke-dasharray": info.dash }, sw);
      const t = document.createElement("span"); t.textContent = toolName(info.id);
      lab.append(cb, sw, t); legend.appendChild(lab);
    }
    const visible = metric === "ratio" ? tools.filter((t) => t.id === "scilean") : tools.filter((t) => !state.hidden.has(t.id));
    drawChart(visible, inputs, byTool, metric, stat);
    drawTable(tools, inputs, byTool, metric, stat);
    drawLinks(E);
  }

  function drawChart(visible, inputs, byTool, metric, stat) {
    const svg = $("chart"); svg.innerHTML = "";
    const W = 900, H = 460, L = 70, R = 24, T = 14, B = inputs.some((s) => shortInput(s).length > 6) ? 86 : 52, PR = 120;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    const pts = visible.flatMap((i) => inputs.map((s, k) => ({ id: i.id, s, k, v: value(metric, stat, i.id, s, byTool) })).filter((q) => q.v > 0));
    if (!pts.length) { const t = el("text", { x: W / 2, y: H / 2, "text-anchor": "middle", fill: cssVar("--muted") }, svg); t.textContent = "No series selected"; return; }
    let y0 = Math.min(...pts.map((q) => q.v)), y1 = Math.max(...pts.map((q) => q.v));
    if (metric === "ratio") { y0 = Math.min(y0, 1); y1 = Math.max(y1, 1); }
    if (y0 === y1) { y0 /= 2; y1 *= 2; }
    const ly0 = Math.log10(y0) - 0.15, ly1 = Math.log10(y1) + 0.15;
    const n = inputs.length, x0 = L + 20, x1 = W - R - PR;
    const X = (k) => n === 1 ? (x0 + x1) / 2 : x0 + (k / (n - 1)) * (x1 - x0);
    const Y = (v) => H - B - ((Math.log10(v) - ly0) / (ly1 - ly0)) * (H - T - B);
    const gx = el("g", { class: "grid" }, svg), ax = el("g", { class: "axis" }, svg);
    for (const t of logTicks(10 ** ly0, 10 ** ly1)) {
      el("line", { x1: L, x2: x1, y1: Y(t), y2: Y(t) }, gx);
      const tx = el("text", { x: L - 8, y: Y(t) + 4, "text-anchor": "end" }, ax);
      tx.textContent = metric === "time" ? fmtTime(t) : fmtRatio(t);
    }
    const tilt = B > 60;
    inputs.forEach((s, k) => {
      el("line", { x1: X(k), x2: X(k), y1: T, y2: H - B }, gx);
      const tx = el("text", tilt ? { x: X(k), y: H - B + 14, "text-anchor": "end", transform: `rotate(-35 ${X(k)} ${H - B + 14})` }
        : { x: X(k), y: H - B + 16, "text-anchor": "middle" }, ax);
      tx.textContent = shortInput(s) || "–";
    });
    const xl = el("text", { x: (L + x1) / 2, y: H - 6, "text-anchor": "middle" }, ax);
    xl.textContent = "GradBench input";
    const yl = el("text", { transform: `translate(14 ${(T + H - B) / 2}) rotate(-90)`, "text-anchor": "middle" }, ax);
    yl.textContent = metric === "time" ? "time per call (log)" : "SciLean ÷ C++ (log)";
    if (metric === "ratio") el("line", { x1: L, x2: x1, y1: Y(1), y2: Y(1), stroke: cssVar("--muted"), "stroke-dasharray": "3 3" }, svg);

    for (const info of visible) {
      const color = `var(${info.color})`, q = pts.filter((z) => z.id === info.id);
      if (!q.length) continue;
      el("polyline", { points: q.map((z) => `${X(z.k)},${Y(z.v)}`).join(" "), fill: "none", stroke: color, "stroke-width": 2, "stroke-dasharray": info.dash, "stroke-linejoin": "round" }, svg);
      for (const z of q) drawMarker(svg, info.marker, X(z.k), Y(z.v), color);
      const last = q[q.length - 1];
      const t = el("text", { x: X(last.k) + 9, y: Y(last.v) + 4, fill: cssVar("--fg"), "font-size": 11 }, svg);
      t.textContent = metric === "ratio" ? "SciLean ÷ C++" : toolName(info.id);
    }
    const cross = el("line", { y1: T, y2: H - B, stroke: cssVar("--muted"), "stroke-width": 1, visibility: "hidden" }, svg);
    const hit = el("rect", { x: L, y: T, width: x1 - L + 30, height: H - T - B, fill: "transparent" }, svg);
    const tip = $("tip");
    hit.addEventListener("pointermove", (e) => {
      const r = svg.getBoundingClientRect(), px = (e.clientX - r.left) * (W / r.width);
      let k = 0;
      for (let j = 1; j < n; j++) if (Math.abs(X(j) - px) < Math.abs(X(k) - px)) k = j;
      const s = inputs[k];
      cross.setAttribute("x1", X(k)); cross.setAttribute("x2", X(k)); cross.setAttribute("visibility", "visible");
      const rows = TOOLS.filter((t) => byTool[t.id]?.[s]).map((t) => {
        const p = byTool[t.id][s];
        return `<div class="row"><span><span class="sw" style="background:var(${t.color})"></span>${toolName(t.id)}</span><span>${p[stat] != null ? fmtTime(p[stat]) : "–"}</span></div>`
          + `<div class="muted">${p.runs} run${p.runs === 1 ? "" : "s"}${p.valid === false ? ", wrong output" : ""}</div>`;
      });
      const ratio = value("ratio", stat, "scilean", s, byTool);
      tip.innerHTML = `<b>${s || "–"}</b>` + rows.join("") + (ratio ? `<div class="row"><span>SciLean ÷ C++</span><span>${fmtRatio(ratio)}</span></div>` : "");
      tip.hidden = false;
      const wrap = $("chartWrap").getBoundingClientRect();
      let left = e.clientX - wrap.left + 14;
      if (left + tip.offsetWidth > wrap.width) left = e.clientX - wrap.left - tip.offsetWidth - 14;
      tip.style.left = Math.max(0, left) + "px"; tip.style.top = Math.max(0, e.clientY - wrap.top - 20) + "px";
    });
    hit.addEventListener("pointerleave", () => { tip.hidden = true; cross.setAttribute("visibility", "hidden"); });
  }

  function drawMarker(svg, kind, x, y, color) {
    const s = 4.5, a = { fill: color, stroke: cssVar("--surface"), "stroke-width": 1.5 };
    if (kind === "circle") el("circle", { cx: x, cy: y, r: s, ...a }, svg);
    else el("polygon", { points: `${x},${y - s - 1} ${x + s + 1},${y + s} ${x - s - 1},${y + s}`, ...a }, svg);
  }

  function drawTable(tools, inputs, byTool, metric, stat) {
    const t = $("table"); t.innerHTML = "";
    const head = t.createTHead().insertRow();
    head.insertCell().outerHTML = "<th>input</th>";
    for (const info of tools) head.insertCell().outerHTML = `<th>${toolName(info.id)}</th>`;
    if (tools.length > 1) head.insertCell().outerHTML = "<th>SciLean ÷ C++</th>";
    const body = t.createTBody();
    for (const s of inputs) {
      const row = body.insertRow();
      row.insertCell().textContent = s || "–";
      for (const info of tools) {
        const c = row.insertCell(), p = byTool[info.id]?.[s];
        c.textContent = p && p[stat] != null ? fmtTime(p[stat]) + (p.valid === false ? " (wrong)" : "") : "–";
        if (p) c.title = `mean ${p.mean != null ? fmtTime(p.mean) : "–"}, fastest ${p.min != null ? fmtTime(p.min) : "–"}, ${p.runs} runs`;
      }
      if (tools.length > 1) { const r = value("ratio", stat, "scilean", s, byTool); row.insertCell().textContent = r ? fmtRatio(r) : "–"; }
    }
  }

  function drawLinks(E) {
    const box = $("links"); box.innerHTML = "";
    const link = (href, text) => { const a = document.createElement("a"); a.href = href; a.textContent = text; box.appendChild(a); };
    if (E.tools.scilean) link(E.tools.scilean.source, "SciLean (NumLeanAD) source");
    if (E.tools.manual) link(E.tools.manual.source, "Hand-written C++ source");
    link(E.eval, "The eval in GradBench");
  }

  for (const [id, key] of [["evalSel", "e"], ["fnSel", "f"], ["metricSel", "metric"], ["statSel", "stat"]]) {
    $(id).addEventListener("change", () => { state.sel[key] = $(id).value; if (key === "e") delete state.sel.f; refresh(); });
  }
  new MutationObserver(() => { if (state.doc) refresh(); })
    .observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  window.addEventListener("hashchange", () => { readHash(); refresh(); });
  window.addEventListener("resize", () => { $("tip").hidden = true; });

  readHash();
  fetch(RESULTS, { cache: "no-cache" }).then((r) => { if (!r.ok) throw new Error(RESULTS); return r.json(); })
    .then((doc) => { state.doc = doc; refresh(); })
    .catch((e) => { $("evalDesc").textContent = "Could not load results: " + e.message; });
})();

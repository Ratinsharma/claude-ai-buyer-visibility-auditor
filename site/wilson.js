"use strict";

// Checked copy of scripts/score_answers.py wilson() and the rounding in rate().
// Z and the algebra match that function. Do not tune these numbers to a table.

const Z = 1.959964;

function wilson(hits, n) {
  if (!n) return [0.0, 1.0];
  const p = hits / n;
  const d = 1 + (Z * Z) / n;
  const mid = (p + (Z * Z) / (2 * n)) / d;
  const half = (Z * Math.sqrt(p * (1 - p) / n + (Z * Z) / (4 * n * n))) / d;
  return [Math.max(0.0, mid - half), Math.min(1.0, mid + half)];
}

// Python 3 round: half goes to even. Used so the page prints rate()'s decimals.
function pythonRound(value, ndigits) {
  if (!Number.isFinite(value)) return value;
  const sign = value < 0 || Object.is(value, -0) ? -1 : 1;
  const pow = 10 ** ndigits;
  const shifted = Math.abs(value) * pow;
  const base = Math.floor(shifted);
  const frac = shifted - base;
  const eps = 1e-8;
  let whole;
  if (frac > 0.5 + eps) whole = base + 1;
  else if (frac < 0.5 - eps) whole = base;
  else if (Math.abs(frac - 0.5) <= eps) whole = base % 2 === 0 ? base : base + 1;
  else whole = Math.round(shifted);
  const out = (sign * whole) / pow;
  return ndigits === 0 ? Math.trunc(out) : out;
}

function rate(hits, n) {
  const pair = wilson(hits, n);
  return {
    hits: hits,
    runs: n,
    percent: n ? pythonRound((100 * hits) / n, 1) : null,
    low: pythonRound(100 * pair[0], 1),
    high: pythonRound(100 * pair[1], 1),
    low4: pythonRound(pair[0], 4),
    high4: pythonRound(pair[1], 4),
  };
}

function fmt(value) {
  return Number(value).toFixed(1);
}

function show(row) {
  if (!row.runs) return "no runs";
  return row.hits + "/" + row.runs + " (" + fmt(row.percent) + "%, likely " + fmt(row.low) + "% to " + fmt(row.high) + "%)";
}

const api = { Z: Z, wilson: wilson, pythonRound: pythonRound, rate: rate, show: show, fmt: fmt };

if (typeof module !== "undefined" && module.exports) module.exports = api;
if (typeof window !== "undefined") window.AuditorWilson = api;

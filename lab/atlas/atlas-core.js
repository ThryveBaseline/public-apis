/* Boundary Atlas core engine.
 *
 * A THIRD, independent implementation of the Caliper verifier (after
 * caliper.py which writes registers and check_caliper.py which checks them
 * with no shared scoring code): canonical JSON, SHA-256, exact rational
 * arithmetic over BigInt, and the full register/outcomes/scorecard
 * verification, ported to run in a browser. Plus the one-fault parity-144
 * fixture engine: world construction, history replay, the six candidate
 * statistics, and the exact adaptive worst-case value function V, so the
 * LEMMA-HUNT-01 collision witnesses can be recomputed live by a reader.
 *
 * Runs in both the page (globals) and node (module.exports) so the exact
 * code that ships is the code the test harness exercised.
 */
"use strict";

/* ---------- canonical JSON (mirrors python json.dumps sort_keys=True,
 * separators=(",",":"), ensure_ascii=False on ASCII-safe data) ---------- */
function canonical(v) {
  if (v === null) return "null";
  const t = typeof v;
  if (t === "string") return JSON.stringify(v);
  if (t === "boolean") return v ? "true" : "false";
  if (t === "number") {
    if (!Number.isInteger(v)) throw new Error("non-integer number in canonical data");
    return String(v);
  }
  if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
  if (t === "object") {
    return "{" + Object.keys(v).sort()
      .map(k => JSON.stringify(k) + ":" + canonical(v[k])).join(",") + "}";
  }
  throw new Error("uncanonicalizable value");
}

/* ---------- SHA-256, pure synchronous JS over UTF-8 bytes ---------- */
const SHA_K = new Uint32Array([
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]);

function sha256hex(str) {
  const bytes = new TextEncoder().encode(str);
  const l = bytes.length;
  const padded = new Uint8Array((((l + 9) + 63) >> 6) << 6);
  padded.set(bytes);
  padded[l] = 0x80;
  const dv = new DataView(padded.buffer);
  dv.setUint32(padded.length - 8, Math.floor(l / 0x20000000));
  dv.setUint32(padded.length - 4, (l << 3) >>> 0);
  const H = new Uint32Array([0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a,
                             0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]);
  const w = new Uint32Array(64);
  const rotr = (x, n) => ((x >>> n) | (x << (32 - n))) >>> 0;
  for (let off = 0; off < padded.length; off += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(off + i * 4);
    for (let i = 16; i < 64; i++) {
      const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
      const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
    }
    let a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
    for (let i = 0; i < 64; i++) {
      const S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
      const ch = (e & f) ^ (~e & g);
      const t1 = (h + S1 + ch + SHA_K[i] + w[i]) >>> 0;
      const S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
      const maj = (a & b) ^ (a & c) ^ (b & c);
      const t2 = (S0 + maj) >>> 0;
      h = g; g = f; f = e; e = (d + t1) >>> 0;
      d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    H[0] = (H[0] + a) >>> 0; H[1] = (H[1] + b) >>> 0; H[2] = (H[2] + c) >>> 0; H[3] = (H[3] + d) >>> 0;
    H[4] = (H[4] + e) >>> 0; H[5] = (H[5] + f) >>> 0; H[6] = (H[6] + g) >>> 0; H[7] = (H[7] + h) >>> 0;
  }
  return Array.from(H).map(x => x.toString(16).padStart(8, "0")).join("");
}

/* ---------- exact rational arithmetic over BigInt ---------- */
function bgcd(a, b) {
  a = a < 0n ? -a : a; b = b < 0n ? -b : b;
  while (b) { const t = a % b; a = b; b = t; }
  return a;
}
class Frac {
  constructor(n, d = 1n) {
    if (d === 0n) throw new Error("zero denominator");
    if (d < 0n) { n = -n; d = -d; }
    const g = bgcd(n, d) || 1n;
    this.n = n / g; this.d = d / g;
  }
  static parse(s) {
    s = String(s).trim();
    let m = s.match(/^(-?\d+)\s*\/\s*(\d+)$/);
    if (m) return new Frac(BigInt(m[1]), BigInt(m[2]));
    m = s.match(/^(-?)(\d+)(?:\.(\d+))?$/);
    if (m) {
      const sign = m[1] === "-" ? -1n : 1n;
      const frac = m[3] || "";
      return new Frac(sign * BigInt(m[2] + frac), 10n ** BigInt(frac.length));
    }
    throw new Error("unparseable rational: " + s);
  }
  static zero() { return new Frac(0n); }
  static one() { return new Frac(1n); }
  add(o) { return new Frac(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { return new Frac(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { return new Frac(this.n * o.n, this.d * o.d); }
  div(o) { return new Frac(this.n * o.d, this.d * o.n); }
  sq() { return this.mul(this); }
  eq(o) { return this.n === o.n && this.d === o.d; }
  lt(o) { return this.n * o.d < o.n * this.d; }
  gt(o) { return this.n * o.d > o.n * this.d; }
  toString() { return this.d === 1n ? String(this.n) : this.n + "/" + this.d; }
  toNumber() { return Number(this.n) / Number(this.d); }
}

/* ---------- Caliper verification (port of check_caliper.verify) ---------- */
const GENESIS = "0".repeat(64);

class Invalid extends Error {}
function require_(ok, msg) { if (!ok) throw new Invalid(msg); }
function deepEq(a, b) { return JSON.stringify(a) === JSON.stringify(b); }
function keySetEq(obj, keys) {
  if (!obj || typeof obj !== "object" || Array.isArray(obj)) return false;
  const k = Object.keys(obj);
  return k.length === keys.length && keys.every(x => Object.prototype.hasOwnProperty.call(obj, x));
}

function verify(reg, outcomes, card) {
  try {
    require_(reg && reg.schema === "caliper.register.v1", "bad register schema");
    let head = GENESIS;
    const ids = new Set();
    for (const e of reg.forecasts) {
      require_(keySetEq(e, ["forecast", "prev", "hash"]), "bad entry shape");
      require_(e.prev === head, "chain break: prev mismatch");
      const h = sha256hex(canonical({ forecast: e.forecast, prev: e.prev }));
      require_(h === e.hash, "chain break: entry hash mismatch");
      const f = e.forecast;
      require_(keySetEq(f, ["id", "by", "statement", "p", "resolve_by", "criteria", "provenance"]),
               "bad forecast shape");
      require_(!ids.has(f.id), "duplicate forecast id");
      ids.add(f.id);
      let p;
      require_(typeof f.p === "string", "p must be a decimal string");
      try { p = Frac.parse(f.p); } catch (err) { throw new Invalid("illegal probability"); }
      require_(p.gt(Frac.zero()) && p.lt(Frac.one()), "illegal probability");
      head = e.hash;
    }
    require_(reg.head === head, "head mismatch");
    require_(outcomes && outcomes.schema === "caliper.outcomes.v1"
             && outcomes.register_id === reg.id, "bad outcomes");
    const byId = {};
    for (const e of reg.forecasts) byId[e.forecast.id] = e;
    const seen = new Set();
    for (const o of outcomes.outcomes) {
      require_(keySetEq(o, ["forecast_id", "result", "evidence", "resolved_on", "forecast_hash"]),
               "bad outcome");
      require_(o.forecast_id in byId, "outcome for unknown forecast");
      require_(!seen.has(o.forecast_id), "duplicate outcome");
      seen.add(o.forecast_id);
      require_(o.forecast_hash === byId[o.forecast_id].hash,
               "outcome bound to a different forecast version");
      require_(["TRUE", "FALSE", "AMBIGUOUS"].includes(o.result), "illegal result");
    }
    require_(card && card.schema === "caliper.scorecard.v1"
             && card.register_id === reg.id
             && card.register_head === reg.head, "scorecard not bound to this register");
    const authors = {};
    const ambiguous = [];
    for (const o of outcomes.outcomes) {
      const f = byId[o.forecast_id].forecast;
      if (o.result === "AMBIGUOUS") { ambiguous.push(f.id); continue; }
      const p = Frac.parse(f.p);
      const y = o.result === "TRUE" ? 1 : 0;
      (authors[f.by] = authors[f.by] || []).push({ id: f.id, ps: f.p, p, y, result: o.result });
    }
    const pending = reg.forecasts.map(e => e.forecast.id).filter(id => !seen.has(id));
    require_(deepEq(card.ambiguous, ambiguous), "ambiguous roster mismatch");
    require_(deepEq(card.pending, pending), "pending roster mismatch");
    require_(deepEq(Object.keys(card.authors).sort(), Object.keys(authors).sort()),
             "author roster mismatch");
    for (const name of Object.keys(authors)) {
      const rows = authors[name];
      const a = card.authors[name];
      const n = rows.length;
      /* TYPEPIN-02: type gates before comparison. JSON.parse erases the
       * 1 vs 1.0 distinction, so a JS verifier cannot reject n=1.0 from
       * parsed data (declared limit); it can and does reject booleans,
       * strings and non-integers, and it requires exact-value fields to
       * be strings — String(0.04) === "0.04" previously let a float stand
       * in for the rational 1/25. */
      require_(typeof a.n === "number" && Number.isInteger(a.n),
               "n must be a JSON integer");
      require_(a.n === n, "n mismatch");
      for (const fld of ["brier_exact", "reliability", "resolution", "uncertainty"]) {
        require_(typeof a[fld] === "string", fld + " must be an exact rational string");
      }
      for (const r of (a.forecasts || [])) {
        require_(typeof r.brier === "string", "per-forecast brier must be an exact rational string");
      }
      const nF = new Frac(BigInt(n));
      let meanB = Frac.zero();
      for (const r of rows) meanB = meanB.add(r.p.sub(new Frac(BigInt(r.y))).sq());
      meanB = meanB.div(nF);
      require_(Frac.parse(a.brier_exact).eq(meanB), "Brier mismatch");
      const ybar = new Frac(BigInt(rows.reduce((s, r) => s + r.y, 0)), BigInt(n));
      const bins = new Map();
      for (const r of rows) {
        const k = r.p.toString();
        if (!bins.has(k)) bins.set(k, { p: r.p, ys: [] });
        bins.get(k).ys.push(r.y);
      }
      let rel = Frac.zero(), res = Frac.zero();
      for (const { p, ys } of bins.values()) {
        const gbar = new Frac(BigInt(ys.reduce((s, v) => s + v, 0)), BigInt(ys.length));
        const wt = new Frac(BigInt(ys.length), BigInt(n));
        rel = rel.add(wt.mul(p.sub(gbar).sq()));
        res = res.add(wt.mul(gbar.sub(ybar).sq()));
      }
      const unc = ybar.mul(Frac.one().sub(ybar));
      require_(Frac.parse(a.reliability).eq(rel)
               && Frac.parse(a.resolution).eq(res)
               && Frac.parse(a.uncertainty).eq(unc), "Murphy decomposition mismatch");
      require_(meanB.eq(rel.sub(res).add(unc)), "Murphy identity violated");
      const got = (a.forecasts || []).map(r => [r.id, r.p, r.result, Frac.parse(r.brier).toString()]);
      const want = rows.map(r => [r.id, r.ps, r.result,
                                  r.p.sub(new Frac(BigInt(r.y))).sq().toString()]);
      require_(deepEq(got, want), "per-forecast rows mismatch");
    }
    return {
      valid: true, errors: [],
      metrics: { forecasts: reg.forecasts.length, resolved: seen.size - ambiguous.length,
                 ambiguous: ambiguous.length, pending: pending.length }
    };
  } catch (err) {
    return { valid: false, errors: [String(err && err.message || err).slice(0, 300)], metrics: {} };
  }
}

/* ---------- the nine forgeries from the campaign's attack suite ---------- */
const FORGERIES = [
  ["probability laundered post-hoc (0.6 → 0.9)",
   (r, o, c) => { r.forecasts[1].forecast.p = "0.9"; }],
  ["statement rewritten after resolution",
   (r, o, c) => { r.forecasts[0].forecast.statement = "a weaker claim"; }],
  ["forecast quietly deleted",
   (r, o, c) => { r.forecasts.splice(2, 1); }],
  ["forecasts reordered to fake precedence",
   (r, o, c) => { r.forecasts.reverse(); }],
  ["outcome duplicated to double-count a win",
   (r, o, c) => { o.outcomes.push(JSON.parse(JSON.stringify(o.outcomes[0]))); }],
  ["outcome bound to a different forecast version",
   (r, o, c) => { o.outcomes[0].forecast_hash = "ab".repeat(32); }],
  ["AMBIGUOUS smuggled into the Brier as TRUE",
   (r, o, c) => { o.outcomes[4].result = "TRUE"; }],
  ["scorecard Brier laundered",
   (r, o, c) => { c.authors.Fable.brier_exact = "0"; }],
  ["pending roster hides an unresolved forecast",
   (r, o, c) => { c.pending = c.pending.filter(x => x !== "FWD-2"); }],
];

function runForgery(idx, reg, outcomes, card) {
  const r = JSON.parse(JSON.stringify(reg));
  const o = JSON.parse(JSON.stringify(outcomes));
  const c = JSON.parse(JSON.stringify(card));
  FORGERIES[idx][1](r, o, c);
  return { name: FORGERIES[idx][0], out: verify(r, o, c), mutated: { r, o, c } };
}

/* ---------- the one-fault parity-144 fixture ---------- */
const QMASKS = [2, 3, 5, 6, 8, 10, 12, 13];
const NBITS = 8;

function parity(v) { let c = 0; while (v) { c ^= v & 1; v >>= 1; } return c; }

function cmpPair(a, b) {
  return a[0] - b[0] || (a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0);
}

function buildFixture() {
  const worlds = [];           // {x, e, t, tg, clean}
  const clean = new Set();     // "transcript|target" of uncorrupted worlds
  for (let x = 0; x < 16; x++) {
    let base = 0;
    QMASKS.forEach((q, i) => { base |= parity(x & q) << i; });
    clean.add(base + "|" + (x & 1));
    const errs = [0];
    for (let i = 0; i < NBITS; i++) errs.push(1 << i);
    for (const e of errs) {
      worlds.push({ x, e, t: base ^ e, tg: String(x & 1), clean: e === 0 });
    }
  }
  const root = worlds.map(w => [w.t, w.tg]).sort(cmpPair);
  return { worlds, root, clean };
}

/* replay a reaching history over the raw world list (keeps x,e identity for
 * rendering); the roster of survivors is the belief, duplicates kept, as in
 * the python search */
function replayWorlds(worlds, history, upto) {
  let cur = worlds;
  const n = Math.min(upto, history.length);
  for (let k = 0; k < n; k++) {
    const { bit, outcome } = history[k];
    cur = cur.filter(w => ((w.t >> bit) & 1) === outcome);
  }
  return cur;
}
function rosterOf(worldSubset) {
  return worldSubset.map(w => [w.t, w.tg]).sort(cmpPair);
}

/* exact adaptive worst-case value function V on a sorted roster */
function makeValueFn() {
  const memo = new Map();
  function V(roster) {
    const key = roster.map(p => p[0] + "|" + p[1]).join(",");
    const hit = memo.get(key);
    if (hit !== undefined) return hit;
    const tgs = new Set();
    for (const p of roster) tgs.add(p[1]);
    if (tgs.size === 1) { memo.set(key, 0); return 0; }
    let best = null;
    for (let i = 0; i < NBITS; i++) {
      const zero = roster.filter(p => !((p[0] >> i) & 1));
      if (!zero.length || zero.length === roster.length) continue;
      const one = roster.filter(p => (p[0] >> i) & 1);
      const v = 1 + Math.max(V(zero), V(one));
      if (best === null || v < best) best = v;
    }
    memo.set(key, best);
    return best;
  }
  return { V, memo };
}

/* the six candidate statistics from LEMMA-HUNT-01, exactly as listed */
function beliefStats(roster, clean) {
  const n = roster.length;
  const n1 = roster.filter(p => p[1] === "1").length;
  const n0 = n - n1;
  let active = 0;
  for (let i = 0; i < NBITS; i++) {
    const s = new Set();
    for (const p of roster) s.add((p[0] >> i) & 1);
    if (s.size > 1) active++;
  }
  let live = 0, mind = NBITS + 1;
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      if (roster[i][1] !== roster[j][1]) {
        let d = 0, x = roster[i][0] ^ roster[j][0];
        while (x) { d += x & 1; x >>= 1; }
        if (d < mind) mind = d;
        if (d === 1) live++;
      }
    }
  }
  const nclean = roster.filter(p => clean.has(p[0] + "|" + p[1])).length;
  return { n, targets: [Math.min(n0, n1), Math.max(n0, n1)], active, live, mind, clean: nclean };
}

const SIGMAS = {
  "size alone": s => [s.n],
  "target split": s => s.targets.slice(),
  "size + active bits": s => [s.n, s.active],
  "target split + active bits": s => [...s.targets, s.active],
  "split + active + live pairs": s => [...s.targets, s.active, s.live],
  "split + active + live + min-dist + clean":
    s => [...s.targets, s.active, s.live, s.mind, s.clean],
};

/* full live re-audit of one collision witness */
function checkCollision(coll, fx, Vfn) {
  const out = {};
  for (const bkey of ["belief_1", "belief_2"]) {
    const w = coll[bkey];
    const survivors = replayWorlds(fx.worlds, w.reaching_history, w.reaching_history.length);
    const roster = rosterOf(survivors);
    const shipped = w.worlds.map(p => [p[0], p[1]]);
    const st = beliefStats(roster, fx.clean);
    const sigma = (SIGMAS[coll.statistic])(st);
    out[bkey] = {
      roster, survivors,
      rosterOk: deepEq(roster, shipped),
      v: Vfn(roster),
      vOk: Vfn(roster) === w.value,
      sigma,
    };
  }
  out.sigmaEqual = deepEq(out.belief_1.sigma, out.belief_2.sigma);
  out.sigmaMatchesShipped = deepEq(out.belief_1.sigma, coll.sigma)
    && deepEq(out.belief_2.sigma, coll.sigma);
  out.valuesDiffer = out.belief_1.v !== out.belief_2.v;
  out.ok = out.belief_1.rosterOk && out.belief_2.rosterOk
    && out.belief_1.vOk && out.belief_2.vOk
    && out.sigmaEqual && out.sigmaMatchesShipped && out.valuesDiffer;
  return out;
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    canonical, sha256hex, Frac, verify, FORGERIES, runForgery,
    buildFixture, replayWorlds, rosterOf, makeValueFn, beliefStats,
    SIGMAS, checkCollision, deepEq, GENESIS, NBITS, QMASKS,
  };
}

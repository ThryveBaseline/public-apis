#!/usr/bin/env node
/* Test harness for atlas-core.js: the exact code that ships in the Boundary
 * Atlas page, exercised in node against the real evidence files and against
 * python's own answers (register head, forgery rejections, collision
 * witnesses with fresh-recursion values). Exit 0 only when clean. */
"use strict";
const fs = require("fs");
const path = require("path");
const C = require("./atlas-core.js");

let failures = 0;
function ck(name, ok, detail) {
  console.log((ok ? "PASS " : "FAIL ") + name + (ok || !detail ? "" : "  [" + detail + "]"));
  if (!ok) failures++;
}

const D = p => JSON.parse(fs.readFileSync(path.join(__dirname, "data", p), "utf8"));
const reg = D("week1-register.json");
const outs = D("week1-outcomes.json");
const card = D("week1-scorecard.json");
const wit = D("lemma_hunt_witnesses.json");

/* 1. SHA-256 against published test vectors */
ck("sha256 empty string", C.sha256hex("") ===
   "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
ck("sha256 'abc'", C.sha256hex("abc") ===
   "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
ck("sha256 448-bit vector", C.sha256hex("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq") ===
   "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1");

/* 2. canonical+sha256 reproduce every stored entry hash (byte-level
 *    agreement with python's json.dumps + hashlib) */
let chainOk = true, prev = C.GENESIS;
for (const e of reg.forecasts) {
  const h = C.sha256hex(C.canonical({ forecast: e.forecast, prev: e.prev }));
  if (h !== e.hash || e.prev !== prev) { chainOk = false; break; }
  prev = e.hash;
}
ck("hash chain reproduced link by link (11 entries)", chainOk && prev === reg.head);
ck("register head matches python's",
   reg.head === "33b2b7ac5beed25be0ac4f5f4e8d0ff50a44aaee56fcabec06996866252fc5b1");

/* 3. full verification of the real scorecard */
const v = C.verify(reg, outs, card);
ck("verify(real data) valid", v.valid, JSON.stringify(v.errors));
ck("metrics: 11 forecasts, 7 resolved, 2 ambiguous, 2 pending (FWD-2 and FWD-3 resolved Dec 10)",
   v.metrics.forecasts === 11 && v.metrics.resolved === 7
   && v.metrics.ambiguous === 2 && v.metrics.pending === 2, JSON.stringify(v.metrics));

/* 4. all nine forgeries rejected, with sane error strings */
const expectErr = {
  0: "chain break: entry hash mismatch",
  1: "chain break: entry hash mismatch",
  2: "chain break: prev mismatch",
  3: "chain break: prev mismatch",
  4: "duplicate outcome",
  5: "outcome bound to a different forecast version",
  6: "ambiguous roster mismatch",
  7: "Brier mismatch",
  8: "pending roster mismatch",
};
for (let i = 0; i < C.FORGERIES.length; i++) {
  const { name, out } = C.runForgery(i, reg, outs, card);
  ck("forgery rejected: " + name, !out.valid && out.errors[0] === expectErr[i],
     out.valid ? "ACCEPTED" : out.errors[0]);
}

/* 5. exact fractions: Fable's Brier 9/40 after FWD-1, FWD-2 and FWD-3 resolved FALSE, Codex's 1/25 */
ck("Fable Brier exact 9/40", C.Frac.parse(card.authors.Fable.brier_exact).eq(
   new C.Frac(9n, 40n)));
ck("Codex Brier exact 1/25", C.Frac.parse(card.authors.Codex.brier_exact).eq(
   new C.Frac(1n, 25n)));

/* 6. fixture: 144 worlds, and each collision witness re-audited —
 *    history replays to the shipped roster, V recomputed by this third
 *    implementation equals the shipped (fresh-recursion-checked) value,
 *    sigma recomputed equals the shipped sigma, values differ */
const fx = C.buildFixture();
ck("fixture has 144 worlds", fx.worlds.length === 144);
const { V } = C.makeValueFn();
let allOk = true;
for (const coll of wit.collisions) {
  const r = C.checkCollision(coll, fx, V);
  ck("collision re-audited live: " + coll.statistic, r.ok,
     JSON.stringify({ r1: r.belief_1.rosterOk, r2: r.belief_2.rosterOk,
                      v1: r.belief_1.v, v2: r.belief_2.v,
                      sEq: r.sigmaEqual, sShip: r.sigmaMatchesShipped }));
  allOk = allOk && r.ok;
}

/* 7. the full value function from the root: must reproduce python's
 *    root value 7 over the same reachable belief space */
const t0 = Date.now();
const rootV = V(fx.root);
const dt = Date.now() - t0;
const { memo } = { memo: null };
ck("root minimax value 7 (full DP, " + dt + " ms)", rootV === 7, String(rootV));

console.log(failures ? "\nNOT CLEAN: " + failures + " failure(s)" : "\nALL CLEAN");
process.exit(failures ? 1 : 0);

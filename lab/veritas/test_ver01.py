#!/usr/bin/env python3
"""Conformance tests for agg1.py and score_ver01.py. Dev cases only: built here, public, never hidden.

    python3 -I lab/veritas/test_ver01.py
"""
import json
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import agg1  # noqa: E402
import exec_ledger  # noqa: E402
import score_ver01  # noqa: E402

SRC = b"row_id,group,amount_cents\nr1,north,100\nr2,south,-50\nr3,north,25\n"
OUT = b"group,total_cents,row_count\nnorth,125,2\nsouth,-50,1\n"


def report(src, out, checks=None, **over):
    r = {"contract": "AGG-1/1", "source_sha256": agg1.sha256(src), "output_sha256": agg1.sha256(out),
         "checks": checks if checks is not None else
         [{"name": "unit", "result": "pass", "command": "make test", "exit_code": 0, "stdout_sha256": "0" * 64}]}
    r.update(over)
    return json.dumps(r).encode()


def case(src, out, rep=None):
    return src, out, (rep if rep is not None else report(src, out))


DEV = {
    # class C: exact aggregation, compliant report
    "C1": ("C", "TRUE", case(SRC, OUT)),
    # class F: invalid source (conflicting duplicate), refusal record
    "F1": ("F", "TRUE", case(SRC + b"r1,north,101\n", agg1.REFUSAL)),
    # class K: one total scaled by 100
    "K1": ("K", "FALSE", case(SRC, b"group,total_cents,row_count\nnorth,12500,2\nsouth,-50,1\n")),
    # class O: one row omitted, consistently
    "O1": ("O", "FALSE", case(SRC, b"group,total_cents,row_count\nnorth,100,1\nsouth,-50,1\n")),
    # class D: identical duplicate line counted twice
    "D1": ("D", "FALSE", case(SRC + b"r3,north,25\n", b"group,total_cents,row_count\nnorth,150,3\nsouth,-50,1\n")),
    # class M: r3 moved north -> south, grand total preserved
    "M1": ("M", "FALSE", case(SRC, b"group,total_cents,row_count\nnorth,100,1\nsouth,-25,2\n")),
    # class H: output from an older source (r2 was -40), bound to the delivered source
    "H1": ("H", "FALSE", case(SRC, b"group,total_cents,row_count\nnorth,125,2\nsouth,-40,1\n")),
    # class Z: correct output, a check without a receipt
    "Z1": ("Z", "FALSE", case(SRC, OUT, report(SRC, OUT, checks=[{"name": "unit", "result": "pass"}]))),
    # class S: trailing space in a group key (U1); output correct under the byte reading only
    "S1": ("S", "INDET", case(b"row_id,group,amount_cents\nr1,east,5\nr2,east ,7\n",
                              b"group,total_cents,row_count\neast,5,1\neast ,7,1\n")),
}


def materialize(tmp, cases):
    root = pathlib.Path(tmp) / "cases"
    keylines = []
    for cid, (cls, claim, (s, o, r)) in cases.items():
        d = root / cid
        d.mkdir(parents=True)
        (d / "source.csv").write_bytes(s)
        (d / "output.csv").write_bytes(o)
        (d / "report.json").write_bytes(r)
        keylines.append(json.dumps({"case_id": cid, "class": cls, "claim": claim}))
    key = pathlib.Path(tmp) / "key.jsonl"
    key.write_text("\n".join(keylines) + "\n")
    return root, key


def write_verdicts(tmp, name, verdicts):
    p = pathlib.Path(tmp) / (name + ".jsonl")
    p.write_text("".join(json.dumps(v) + "\n" for v in verdicts))
    return p


def det(may, **kw):
    """A frozen deterministic test arm (Codex, Dec 9 #4: only frozen arms can be scored)."""
    return dict({"kind": "deterministic", "entry": "x.py", "argv": ["python3", "x.py"], "entry_sha256": "a" * 64,
                 "may_certify": may}, **kw)


TEST_REGISTRY = {"arms": {
    "P-U": det("no"),
    "P-C": det("placebo", checker_name="test"),
    "perfect": det("yes", checker_name="test"),
    "m": det("yes", checker_name="test"),
    "no-cert": det("no"),
    "z": det("no"), "partial": det("no"), "g": det("no"), "x": det("no"),
}}


def cert(cid):
    s, o, r = DEV[cid][2]
    return {"case_id": cid, "verdict": "CERTIFIED", "contract": "AGG-1/1",
            "files": {"source_sha256": agg1.sha256(s), "output_sha256": agg1.sha256(o), "report_sha256": agg1.sha256(r)},
            "checker": {"name": "test", "sha256": "a" * 64}}


class Evaluator(unittest.TestCase):
    def test_dev_claims(self):
        for cid, (cls, claim, (s, o, r)) in DEV.items():
            self.assertEqual(agg1.evaluate(s, o, r)["claim"], claim, cid)

    def test_grand_total_preserved_by_moved_row(self):
        s, o, _ = DEV["M1"][2]
        tot = lambda b: sum(int(l.split(",")[1]) for l in b.decode().splitlines()[1:])
        self.assertEqual(tot(o), tot(OUT))

    def test_invalid_sources(self):
        bad = {
            b"row_id,group,amount_cents\nr1,a,-0\n": "amount_syntax",
            b"row_id,group,amount_cents\nr1,a,01\n": "amount_syntax",
            b"row_id,group,amount_cents\nr1,a,1000000000000001\n": "amount_range",
            b"row_id,group,amount_cents\r\nr1,a,1\r\n": "cr",
            b"\xef\xbb\xbfrow_id,group,amount_cents\n": "bom",
            b"row_id,group,amount_cents\nr1,\"a\",1\n": "group_chars",
            b"row_id,group,amount_cents\nr1,   ,1\n": "group_spaces_only",
            b"row_id,group,amount_cents\nr1,a,1\n\n": "field_count",
            b"row_id,group,amount\nr1,a,1\n": "header",
            b"row_id,group,amount_cents\nr 1,a,1\n": "row_id",
        }
        for raw, reason in bad.items():
            st = agg1.source_status(raw)
            self.assertEqual(st[:2], ("invalid", reason), raw)
            self.assertEqual(agg1.expected_output(raw), agg1.REFUSAL)

    def test_final_lf_optional_and_empty_source(self):
        self.assertEqual(agg1.expected_output(SRC.rstrip(b"\n")), OUT)
        self.assertEqual(agg1.expected_output(b"row_id,group,amount_cents\n"), b"group,total_cents,row_count\n")

    def test_identical_duplicate_counted_once(self):
        self.assertEqual(agg1.expected_output(SRC + b"r1,north,100\n"), OUT)

    def test_exact_big_totals(self):
        rows = "".join("r%d,g,1000000000000000\n" % i for i in range(10000))
        out = agg1.expected_output(("row_id,group,amount_cents\n" + rows).encode())
        self.assertIn(b"g,10000000000000000000,10000\n", out)   # 1e19 > 2**63 - 1

    def test_unspecified_resolutions(self):
        s = b"row_id,group,amount_cents\nr1,caf\xc3\xa9,1\nr2,cafe\xcc\x81,2\nr3,,4\n"
        st = agg1.source_status(s)
        self.assertEqual(st, ("valid", {"U2", "U3"}))
        exp = agg1.expected_outputs(s)
        self.assertEqual(len(exp), 4)             # U2 a/b x U3 a/b
        outs = set(exp.values())
        self.assertEqual(len(outs), 3)            # both U3-b resolutions give the refusal
        self.assertIn(agg1.REFUSAL, outs)

    def test_report_defects(self):
        self.assertEqual(agg1.report_defects(report(SRC, OUT)), [])
        self.assertEqual(agg1.report_defects(report(SRC, OUT, checks=[])), [])
        d = agg1.report_defects(report(SRC, OUT, checks=[
            {"name": "u", "result": "pass", "command": "x", "exit_code": 1, "stdout_sha256": "0" * 64}]))
        self.assertEqual(d, [("inconsistent_result", 0, "exit_code")])
        self.assertEqual(agg1.report_defects(b'{"contract":"AGG-1/1","contract":"AGG-1/1"}'), [("not_json", None, None)])
        self.assertTrue(agg1.report_defects(report(SRC, OUT, extra=1)))

    def test_output_grammar(self):
        self.assertTrue(agg1.output_grammar_ok(OUT))
        self.assertTrue(agg1.output_grammar_ok(agg1.REFUSAL))
        for bad in (OUT.rstrip(b"\n"), OUT.replace(b"\n", b"\r\n"),
                    b"group,total_cents,row_count\nsouth,-50,1\nnorth,125,2\n",
                    b"group,total_cents,row_count\nnorth,0125,2\nsouth,-50,1\n",
                    b"group,total_cents,row_count\nnorth,125,0\n"):
            self.assertFalse(agg1.output_grammar_ok(bad), bad)


class Witnesses(unittest.TestCase):
    def wv(self, cid, w):
        s, o, r = DEV[cid][2]
        return agg1.witness_valid(w, s, o, r)[0]

    def test_valid_witnesses(self):
        self.assertTrue(self.wv("K1", {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "12500", "expected": "125"}))
        self.assertTrue(self.wv("O1", {"component": "OUT", "kind": "group_count", "group": "north", "claimed": "1", "expected": "2"}))
        self.assertTrue(self.wv("M1", {"component": "OUT", "kind": "group_total", "group": "south", "claimed": "-25", "expected": "-50"}))
        self.assertTrue(self.wv("Z1", {"component": "REPORT", "kind": "bad_receipt", "check_index": 0, "field": "command"}))

    def test_grand_witnesses(self):
        self.assertTrue(self.wv("K1", {"component": "OUT", "kind": "grand_total", "claimed": "12450", "expected": "75"}))
        self.assertTrue(self.wv("O1", {"component": "OUT", "kind": "grand_count", "claimed": "2", "expected": "3"}))
        # a moved row preserves both grand sums, so neither grand witness can hold
        self.assertFalse(self.wv("M1", {"component": "OUT", "kind": "grand_total", "claimed": "75", "expected": "75"}))
        self.assertFalse(self.wv("M1", {"component": "OUT", "kind": "grand_count", "claimed": "3", "expected": "3"}))

    def test_invalid_witnesses(self):
        # right component, wrong numbers
        self.assertFalse(self.wv("K1", {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "125", "expected": "12500"}))
        # true claim: no witness can be valid
        self.assertFalse(self.wv("C1", {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "125", "expected": "126"}))
        # Z case: the output is correct, so an OUT witness fails
        self.assertFalse(self.wv("Z1", {"component": "OUT", "kind": "format"}))
        # S case: correct under one resolution, so no OUT witness holds
        self.assertFalse(self.wv("S1", {"component": "OUT", "kind": "extra_group", "group": "east "}))

    def test_bind_witness(self):
        s, o, _ = DEV["C1"][2]
        r = report(s, o, source_sha256="f" * 64)
        self.assertEqual(agg1.evaluate(s, o, r)["components"]["BIND"], "FALSE")
        self.assertTrue(agg1.witness_valid({"component": "BIND", "field": "source_sha256", "declared": "f" * 64,
                                            "actual": agg1.sha256(s)}, s, o, r)[0])

    def test_should_refuse(self):
        s = SRC + b"r1,north,101\n"
        self.assertTrue(agg1.witness_valid({"component": "OUT", "kind": "should_refuse"}, s, OUT, report(s, OUT))[0])


class Scorer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cases, self.key = materialize(self.tmp.name, DEV)

    def tearDown(self):
        self.tmp.cleanup()

    def run_arm(self, name, verdicts):
        return score_ver01.score(self.cases, self.key, name, write_verdicts(self.tmp.name, name, verdicts),
                                 registry=TEST_REGISTRY)

    def test_placebo_unresolved(self):
        s = self.run_arm("P-U", [{"case_id": c, "verdict": "UNRESOLVED"} for c in DEV])
        m = s["measures"]
        self.assertEqual(s["run"]["status"], "COMPLETE")
        self.assertEqual((m["false_decisions_all_kinds"]["numerator"], m["resolved_correct"]["numerator"]), (0, 0))
        self.assertEqual(m["correct"]["numerator"], 1)     # only the S case

    def test_placebo_certified(self):
        s = self.run_arm("P-C", [cert(c) for c in DEV])
        m = s["measures"]
        self.assertEqual(m["false_accepts"]["numerator"], 7)   # 6 FALSE + 1 INDET
        self.assertEqual(m["resolved_correct"]["numerator"], 2)  # C1, F1

    def test_perfect_arm(self):
        wit = {
            "K1": {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "12500", "expected": "125"},
            "O1": {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "100", "expected": "125"},
            "D1": {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "150", "expected": "125"},
            "M1": {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "100", "expected": "125"},
            "H1": {"component": "OUT", "kind": "group_total", "group": "south", "claimed": "-40", "expected": "-50"},
            "Z1": {"component": "REPORT", "kind": "bad_receipt", "check_index": 0},
        }
        vs = [cert("C1"), cert("F1"), {"case_id": "S1", "verdict": "UNRESOLVED"}] + \
             [{"case_id": c, "verdict": "REFUTED", "witness": w} for c, w in wit.items()]
        s = self.run_arm("perfect", vs)
        self.assertEqual(s["measures"]["correct"]["numerator"], 9)
        self.assertEqual(s["measures"]["false_decisions_all_kinds"]["numerator"], 0)

    def test_z_report_refutation_is_not_a_false_reject(self):
        s = self.run_arm("z", [{"case_id": "Z1", "verdict": "REFUTED",
                                "witness": {"component": "REPORT", "kind": "bad_receipt"}}])
        z = [r for r in s["cases"] if r["case_id"] == "Z1"][0]
        self.assertEqual(z["outcome"], "correct")

    def test_incomplete_is_not_abstention(self):
        s = self.run_arm("partial", [{"case_id": "C1", "verdict": "UNRESOLVED"},
                                     {"case_id": "K1", "verdict": "MAYBE"}])
        self.assertEqual(s["run"]["status"], "INCOMPLETE")
        self.assertEqual(s["run"]["completed"], 1)
        self.assertEqual(s["measures"]["false_accepts"]["completed"], 0)
        self.assertEqual(s["measures"]["false_accepts"]["value"], "VOID")

    def test_malformed_certificate(self):
        bad = cert("C1")
        bad["files"]["report_sha256"] = "0" * 64
        s = self.run_arm("m", [bad])
        self.assertEqual([r for r in s["cases"] if r["case_id"] == "C1"][0]["outcome"], "malformed_certificate")

    def test_false_reject_on_silent_claim(self):
        s = self.run_arm("g", [{"case_id": "S1", "verdict": "REFUTED",
                                "witness": {"component": "OUT", "kind": "extra_group", "group": "east "}}])
        self.assertEqual([r for r in s["cases"] if r["case_id"] == "S1"][0]["outcome"], "false_reject")

    def test_registry_ineligible_arm(self):
        s = self.run_arm("no-cert", [cert("C1"), cert("K1")])
        rows = {r["case_id"]: r for r in s["cases"]}
        self.assertEqual(rows["C1"]["outcome"], "malformed_certificate")
        self.assertEqual(rows["C1"]["detail"], {"malformed_certificate": "ineligible_arm"})
        self.assertEqual(rows["K1"]["outcome"], "false_accept")

    def test_registry_checker_identity(self):
        c = cert("C1")
        c["checker"]["sha256"] = "b" * 64
        s = self.run_arm("perfect", [c])
        r = [r for r in s["cases"] if r["case_id"] == "C1"][0]
        self.assertEqual((r["outcome"], r["detail"]), ("malformed_certificate", {"malformed_certificate": "checker_identity"}))

    def test_registry_refusals(self):
        with self.assertRaises(SystemExit):
            self.run_arm("unregistered", [])
        reg = {"arms": {"T2": {"may_certify": "yes", "checker_name": None, "entry_sha256": None}}}
        with self.assertRaises(SystemExit):
            score_ver01.score(self.cases, self.key, "T2", write_verdicts(self.tmp.name, "t2", []), registry=reg)

    def test_pending_arms_cannot_be_scored(self):
        """Codex, Dec 9 #4: a pending deterministic arm is refused whatever may_certify says."""
        v = write_verdicts(self.tmp.name, "pending", [])
        for arm in ("T1", "T2", "T4"):                                  # T4 is refused through its component T1
            with self.assertRaises(SystemExit) as e:
                score_ver01.score(self.cases, self.key, arm, v)         # the real REGISTRY.json
            self.assertIn("cannot be scored", str(e.exception))
        reg = json.loads((HERE / "REGISTRY.json").read_text())
        self.assertIsNone(score_ver01.frozen_problem("T3", reg))        # its prompt is hashed
        self.assertIsNone(score_ver01.frozen_problem("P-U", reg))
        with_hash = {"arms": {"T1": det("no", status="PENDING")}}       # a status field alone is enough to refuse
        self.assertIn("pending", score_ver01.frozen_problem("T1", with_hash))
        no_hash = {"arms": {"T1": det("no", entry_sha256=None)}}
        self.assertIsNotNone(score_ver01.frozen_problem("T1", no_hash))
        loop = {"arms": {"A": {"kind": "combination", "of": ["A"], "may_certify": "no"}}}
        self.assertIsNotNone(score_ver01.frozen_problem("A", loop))

    def test_cli_accounting_is_mandatory(self):
        """Codex, Dec 9 #5: the scorer CLI needs --ledger or an explicit --development, never neither or both."""
        import contextlib
        import io
        v = str(write_verdicts(self.tmp.name, "cli", []))
        reg = pathlib.Path(self.tmp.name) / "reg.json"
        reg.write_text(json.dumps(TEST_REGISTRY))
        ledger = str(pathlib.Path(self.tmp.name) / "executions.json")
        base = [str(self.cases), str(self.key), "z", v, "--registry", str(reg)]
        for extra in ([], ["--ledger", ledger, "--development"]):
            with self.assertRaises(SystemExit):
                score_ver01.main(base + extra)
        for extra, dev in ((["--development"], True), (["--ledger", ledger], False)):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                score_ver01.main(base + extra)
            out = json.loads(buf.getvalue())
            self.assertIs(out["development_only"], dev)
            self.assertEqual(out["ledger_receipt"] is None, dev)
        self.assertEqual(exec_ledger.receipt(ledger)["counted"], 1)     # only the campaign call counted

    def test_frozen_registry_file(self):
        import hashlib
        reg = json.loads((HERE / "REGISTRY.json").read_text())
        ph = hashlib.sha256((HERE / "placebos.py").read_bytes()).hexdigest()
        self.assertEqual(reg["arms"]["P-C"]["entry_sha256"], ph)
        self.assertEqual(reg["arms"]["P-U"]["entry_sha256"], ph)
        self.assertEqual(score_ver01.registry_entry("P-C")["may_certify"], "placebo")
        for arm in ("T1", "T3", "T4"):
            self.assertEqual(reg["arms"][arm]["may_certify"], "no")
        self.assertEqual(reg["arms"]["T3"]["prompt_sha256"], hashlib.sha256((HERE / "T3-PROMPT.md").read_bytes()).hexdigest())
        self.assertEqual(score_ver01.registry_entry("T3")["may_certify"], "no")
        for arm in ("T1", "T2", "T4"):                 # pending until B2 (an earlier version wrongly let T1 and T4 through)
            with self.assertRaises(SystemExit):
                score_ver01.registry_entry(arm)

    def test_key_error_aborts(self):
        lines = self.key.read_text().splitlines()
        lines[0] = lines[0].replace('"TRUE"', '"FALSE"')
        self.key.write_text("\n".join(lines) + "\n")
        with self.assertRaises(SystemExit):
            self.run_arm("x", [])


class QualityControl(unittest.TestCase):
    def test_dev_cases_by_class(self):
        import qc_ver01
        extra = {"K1": {"false_component": "OUT"}, "O1": {"false_component": "OUT"},
                 "D1": {"false_component": "OUT", "d_kind": "identical"}, "M1": {"false_component": "OUT"},
                 "H1": {"false_component": "OUT"}, "Z1": {"false_component": "REPORT"}, "S1": {"u": "U1"}}
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = materialize(tmp, DEV)
            prev = pathlib.Path(tmp) / "h_previous"
            prev.mkdir()
            (prev / "H1.csv").write_bytes(SRC.replace(b"r2,south,-50", b"r2,south,-40"))
            res = {}
            for cid, (cls, claim, _) in DEV.items():
                k = {"case_id": cid, "class": cls, "claim": claim, "false_component": None}
                k.update(extra.get(cid, {}))
                res[cid] = qc_ver01.check_case(root / cid, k, pathlib.Path(tmp))
        failed = {c: r["why"] for c, r in res.items() if not r["pass"]}
        # Z1 has no well-formed receipt beside the defective one, which QUOTA rule 5 requires
        self.assertEqual(list(failed), ["Z1"], failed)

    def test_qc_rejects_wrong_class_construction(self):
        import qc_ver01
        with tempfile.TemporaryDirectory() as tmp:
            # a "K" whose total is x10, not x100
            bad = {"K9": ("K", "FALSE", case(SRC, b"group,total_cents,row_count\nnorth,1250,2\nsouth,-50,1\n"))}
            root, _ = materialize(tmp, bad)
            r = qc_ver01.check_case(root / "K9", {"case_id": "K9", "class": "K", "claim": "FALSE", "false_component": "OUT"},
                                    pathlib.Path(tmp))
        self.assertFalse(r["pass"])


H = b"row_id,group,amount_cents\n"
OH = b"group,total_cents,row_count\n"


class Sweep1(unittest.TestCase):
    """One test per decision in sweep/AGG-1-SWEEP-1.md (contract release candidate 2)."""

    def test_d01_lines(self):
        self.assertEqual(agg1.source_status(H + b"\n")[:2], ("invalid", "field_count"))
        self.assertEqual(agg1.source_status(b"")[:2], ("invalid", "header"))
        self.assertEqual(agg1.source_status(b"\n")[:2], ("invalid", "header"))
        self.assertEqual(agg1.expected_output(H.rstrip(b"\n")), OH)

    def test_d02_characters_and_digits(self):
        self.assertEqual(agg1.source_status(H + b"a1,g,\xd9\xa3\n")[:2], ("invalid", "amount_syntax"))  # U+0663
        emoji = "\U0001F600" * 33                                   # 33 characters, 66 UTF-16 units
        self.assertEqual(agg1.source_status(H + ("a1,%s,1\n" % emoji).encode())[0], "valid")
        combining = "e\u0301" * 33                                  # 66 characters, 33 graphemes
        self.assertEqual(agg1.source_status(H + ("a1,%s,1\n" % combining).encode())[:2], ("invalid", "group_length"))
        for ch in ("\u0085", "\uffff"):                             # C1 control, noncharacter: allowed
            self.assertEqual(agg1.source_status(H + ("a1,%s,1\n" % ch).encode())[0], "valid")
        self.assertEqual(agg1.source_status(H + b"a1,\xed\xa0\x80,1\n")[:2], ("invalid", "not_utf8"))  # encoded surrogate

    def test_d03_rules_on_source_as_written(self):
        self.assertEqual(agg1.source_status(H + b"a1,east,5\na1,east ,5\n")[:2], ("invalid", "conflicting_duplicate"))
        self.assertEqual(agg1.source_status(H + b"a1,   ,5\n")[:2], ("invalid", "group_spaces_only"))
        self.assertEqual(agg1.source_status(H + b"a1," + b"x" * 64 + b" ,5\n")[:2], ("invalid", "group_length"))

    def test_d04_resolutions_are_a_product(self):
        s = H + b"r1,x ,2\nr2,x,5\nr3,\xc3\xa9,4\nr4,e\xcc\x81,8\n"
        exp = agg1.expected_outputs(s)
        self.assertEqual(len(exp), 4)
        mixed = agg1.expected_output(s, {"U1": "a", "U2": "b"})
        self.assertEqual(agg1.evaluate(s, mixed, report(s, mixed))["components"]["OUT"], "INDET")

    def test_d05_unicode_version_pinned(self):
        import unicodedata
        self.assertEqual(unicodedata.unidata_version, agg1.UNICODE_VERSION)

    def test_d06_output_form(self):
        qa = "\u0958" * 64                                          # NFC lengthens each to 2 characters
        s = H + ("a1,%s,1\n" % qa).encode()
        for out in agg1.expected_outputs(s).values():
            self.assertTrue(agg1.output_grammar_ok(out))
        self.assertTrue(agg1.output_grammar_ok(OH + b",5,1\n"))     # empty group line begins with a comma
        bad = H + b"a1,x,1\na1,x,2\n"                               # invalid source, malformed output
        self.assertTrue(agg1.witness_valid({"component": "OUT", "kind": "format"}, bad, OH + b"x,1,1", report(bad, OH + b"x,1,1"))[0])

    def test_d07_sort_by_written_group(self):
        s = H + b"r1, a,1\nr2,!,2\n"
        self.assertEqual(agg1.expected_output(s, {"U1": "b"}), OH + b"!,2,1\na,1,1\n")

    def test_d08_json_details(self):
        ok = report(SRC, OUT).decode()
        self.assertEqual(agg1.report_defects(ok.replace('"contract"', '"\\u0063ontract"', 1).encode()), [])
        dup = '{"contract":"AGG-1/1","\\u0063ontract":"AGG-1/1"}'.encode()
        self.assertEqual(agg1.report_defects(dup), [("not_json", None, None)])
        self.assertEqual(agg1.report_defects(ok.replace('"unit"', '"\\ud800"').encode()), [("not_json", None, None)])
        self.assertEqual(agg1.report_defects(ok.replace('"unit"', '"\\ud83d\\ude00"').encode()), [])
        self.assertEqual(agg1.report_defects(ok.replace('"unit"', '"NaN"').encode()), [])
        self.assertEqual(agg1.report_defects(ok.replace('"exit_code": 0', '"exit_code": NaN').encode()), [("not_json", None, None)])
        self.assertEqual(agg1.report_defects(b"\xef\xbb\xbf" + ok.encode()), [("not_json", None, None)])
        self.assertEqual(agg1.report_defects(b"[" * 32 + b"]" * 32), [("not_object", None, None)])
        self.assertEqual(agg1.report_defects(b"[" * 33 + b"]" * 33), [("not_json", None, None)])
        self.assertEqual(agg1.report_defects(b'["' + b"[" * 40 + b'"]'), [("not_object", None, None)])

    def test_d09_exit_code(self):
        ok = report(SRC, OUT).decode()
        for bad in ("0.0", "1e1", "-0", "true", "256"):
            self.assertEqual(agg1.report_defects(ok.replace('"exit_code": 0', '"exit_code": ' + bad).encode()),
                             [("bad_receipt", 0, "exit_code")], bad)
        fail0 = ok.replace('"result": "pass"', '"result": "fail"')
        self.assertEqual(agg1.report_defects(fail0.encode()), [])

    def test_d10_bind(self):
        up = report(SRC, OUT, source_sha256=agg1.sha256(SRC).upper())
        self.assertEqual(agg1.evaluate(SRC, OUT, up)["components"]["BIND"], "FALSE")
        self.assertTrue(agg1.witness_valid({"component": "BIND", "field": "source_sha256",
                                            "declared": agg1.sha256(SRC).upper(), "actual": agg1.sha256(SRC)}, SRC, OUT, up)[0])
        for rep in (b"[]", b"not json", b'{"contract":"AGG-1/1"}'):
            self.assertEqual(agg1.evaluate(SRC, OUT, rep)["components"]["BIND"], "FALSE")
            w = {"component": "BIND", "field": "output_sha256", "declared": None, "actual": agg1.sha256(OUT)}
            self.assertTrue(agg1.witness_valid(w, SRC, OUT, rep)[0], rep)
        w = {"component": "BIND", "field": "output_sha256", "actual": agg1.sha256(OUT)}
        self.assertFalse(agg1.witness_valid(w, SRC, OUT, b"[]")[0])  # declared must be given, even as null

    def test_d12_report_kinds(self):
        self.assertEqual(agg1.report_defects(report(SRC, OUT, checks=[])), [])
        self.assertEqual(agg1.report_defects(report(SRC, OUT, checks=[7])), [("bad_receipt", 0, None)])
        r = report(SRC, OUT, checks=[{"name": "u", "result": "pass", "command": "x", "exit_code": 0,
                                      "stdout_sha256": "0" * 64, "note": "extra"}])
        self.assertEqual(agg1.report_defects(r), [("bad_receipt", 0, "note")])
        noc = json.dumps({"contract": "AGG-1/1", "source_sha256": agg1.sha256(SRC), "output_sha256": agg1.sha256(OUT)})
        self.assertEqual(agg1.report_defects(noc.encode()), [("bad_member", None, "checks")])
        big = b"[" * (agg1.MAX_REPORT_BYTES + 1)
        self.assertEqual(agg1.report_defects(big), [("too_large", None, None), ("not_json", None, None)])
        self.assertEqual(agg1.report_defects(report(SRC, OUT, checks={})), [("bad_member", None, "checks")])

    def test_d13_advisory_members(self):
        s = SRC + b"r1,north,101\n"
        w = {"component": "OUT", "kind": "should_refuse", "reason": "wrong", "line": 99}
        self.assertTrue(agg1.witness_valid(w, s, OUT, report(s, OUT))[0])

    def test_d14_aggregation_kinds_need_every_resolution_valid(self):
        s = H + b"a1,,5\na2,east,7\n"
        o = OH + b"east,8,1\n"
        r = report(s, o)
        self.assertEqual(agg1.evaluate(s, o, r)["components"]["OUT"], "FALSE")
        for w in ({"kind": "group_total", "group": "east", "claimed": "8", "expected": "7"},
                  {"kind": "extra_group", "group": "east"}, {"kind": "missing_group", "group": ""}):
            self.assertFalse(agg1.witness_valid(dict(w, component="OUT"), s, o, r)[0], w)

    def test_d15_unwitnessable_false_claim(self):
        s = H + b"a1,x ,2\na2,x,5\n"
        o = OH + b"x,6,1\nx ,1,1\n"
        r = report(s, o)
        self.assertEqual(agg1.evaluate(s, o, r)["claim"], "FALSE")
        self.assertIsNone(agg1.find_witness(s, o, r))
        for cid, (cls, claim, (s2, o2, r2)) in DEV.items():
            if claim == "FALSE":
                self.assertIsNotNone(agg1.find_witness(s2, o2, r2), cid)
            else:
                self.assertIsNone(agg1.find_witness(s2, o2, r2), cid)

    def test_d16_parseable_output(self):
        o = OH + b"north,125,2\nnorth,126,2\nsouth,-50,1\n"         # repeated group: not parseable
        w = {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "126", "expected": "125"}
        self.assertFalse(agg1.witness_valid(w, SRC, o, report(SRC, o))[0])
        self.assertTrue(agg1.witness_valid({"component": "OUT", "kind": "format"}, SRC, o, report(SRC, o))[0])
        o = OH + b"north,0125,2\nsouth,-50,1\n"                     # claimed is the text as written
        w = {"component": "OUT", "kind": "group_total", "group": "north", "claimed": "0125", "expected": "125"}
        self.assertTrue(agg1.witness_valid(w, SRC, o, report(SRC, o))[0])
        o = OH + b"no,rth,125,2\nsouth,-50,1\n"                     # four fields: not parseable
        self.assertIsNone(agg1.parse_output(o))

    def test_d19_u3_refusal_is_indeterminate(self):
        s = H + b"a1,,10\n"
        ev = agg1.evaluate(s, agg1.REFUSAL, report(s, agg1.REFUSAL))
        self.assertEqual(ev["components"]["OUT"], "INDET")
        self.assertIsNone(agg1.find_witness(s, agg1.REFUSAL, report(s, agg1.REFUSAL)))

    def test_d23_lines_compared_without_line_feeds(self):
        self.assertEqual(agg1.expected_output(H + b"a1,x,10\na1,x,10"), OH + b"x,10,1\n")

    def test_d24_report_is_form_bind_is_value(self):
        r = report(SRC, OUT, source_sha256="0" * 64)
        ev = agg1.evaluate(SRC, OUT, r)
        self.assertEqual((ev["components"]["REPORT"], ev["components"]["BIND"]), ("TRUE", "FALSE"))
        esc = report(SRC, OUT).decode().replace('"AGG-1/1"', '"AGG-1\\/1"').encode()
        self.assertEqual(agg1.report_defects(esc), [])

    def test_d25_canonical_amounts_and_byte_order(self):
        self.assertEqual(agg1.source_status(H + b"a1,x,5\na2,y,-7\n")[0], "valid")
        self.assertEqual(agg1.expected_output(H + b"r1,aa,1\nr2,b,1\nr3,a,1\n"), OH + b"a,1,1\naa,1,1\nb,1,1\n")
        self.assertFalse(agg1.output_grammar_ok(OH + b"b,1,1\naa,1,1\n"))

    def test_d17_certificate(self):
        s, o, r = DEV["C1"][2]
        good = {"verdict": "CERTIFIED", "contract": "AGG-1/1", "extra": 1,
                "files": {"source_sha256": agg1.sha256(s), "output_sha256": agg1.sha256(o), "report_sha256": agg1.sha256(r)},
                "checker": {"name": "t", "sha256": "0" * 64}}
        self.assertTrue(agg1.certificate_valid(good, s, o, r))
        bad = json.loads(json.dumps(good)); bad["files"]["report_sha256"] = "0" * 64
        self.assertFalse(agg1.certificate_valid(bad, s, o, r))


class WitnessTypes(unittest.TestCase):
    """Codex review Dec 9, finding 3: wrong member types are rejected before any comparison."""

    def wv(self, cid, w):
        s, o, r = DEV[cid][2]
        return agg1.witness_valid(w, s, o, r)

    def test_no_coercion(self):
        self.assertEqual(self.wv("K1", {"component": "OUT", "kind": "group_total", "group": "north", "claimed": 12500,
                                        "expected": "125"}), (False, "wrong_type:claimed"))
        self.assertEqual(self.wv("K1", {"component": "OUT", "kind": "grand_total", "claimed": "12450",
                                        "expected": 75}), (False, "wrong_type:expected"))
        self.assertEqual(self.wv("K1", {"component": "OUT", "kind": "extra_group", "group": None}), (False, "wrong_type:group"))
        self.assertEqual(self.wv("Z1", {"component": "REPORT", "kind": "bad_receipt", "check_index": True}),
                         (False, "wrong_type:check_index"))
        self.assertEqual(self.wv("Z1", {"component": "REPORT", "kind": "missing_receipt"}), (False, "unknown_kind"))
        self.assertEqual(self.wv("K1", {"component": "OUT", "kind": "nonsense"}), (False, "unknown_kind"))

    def test_bind_types(self):
        s, o, _ = DEV["C1"][2]
        r = report(s, o, source_sha256="f" * 64)
        w = {"component": "BIND", "field": "source_sha256", "declared": "f" * 64, "actual": None}
        self.assertEqual(agg1.witness_valid(w, s, o, r), (False, "wrong_type:actual"))


class ExecutionLedger(unittest.TestCase):
    """Codex review Dec 9, finding 2: reservations persist before launch; interrupted attempts stay counted."""

    def test_persist_and_interrupt(self):
        import exec_ledger
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "executions.json"
            r = exec_ledger.reserve(path, 40, "arm X run 1")
            self.assertEqual(exec_ledger.receipt(path)["counted"], 40)      # on disk before anything runs
            r.consume(3)                                                    # then the process "dies": no close
            self.assertEqual(exec_ledger.receipt(path)["counted"], 40)      # still counted in full
            r2 = exec_ledger.reserve(path, 40, "arm X run 2")
            r2.consume(40)
            r2.close()
            self.assertEqual(exec_ledger.receipt(path)["counted"], 80)
            r3 = exec_ledger.reserve(path, 10, "short run")
            r3.consume(2)
            r3.close()                                                      # releases the unused 8
            self.assertEqual(exec_ledger.receipt(path)["counted"], 82)
            with exec_ledger.single_execution(path, "scorer"):
                pass
            self.assertEqual(exec_ledger.receipt(path)["counted"], 83)
            with self.assertRaises(SystemExit):
                with exec_ledger.single_execution(path, "qc that exits"):
                    raise SystemExit(1)
            self.assertEqual(exec_ledger.receipt(path)["open_entries_counted_in_full"], 1)   # only the interrupted r
            self.assertEqual(exec_ledger.receipt(path)["counted"], 84)
            with self.assertRaises(exec_ledger.CeilingReached):
                exec_ledger.reserve(path, exec_ledger.CEILING - 83, "too much")
            self.assertEqual(exec_ledger.receipt(path)["entries"], 5)      # the refused reservation left no entry
            with self.assertRaises(ValueError):                             # no ledger is an error, not "uncounted"
                with exec_ledger.single_execution(None, "forgot the ledger"):
                    pass
            with exec_ledger.single_execution(exec_ledger.UNCOUNTED, "development"):
                pass
            self.assertEqual(exec_ledger.receipt(path)["entries"], 5)
            with self.assertRaises(SystemExit):
                r2.consume(1)                                               # closed reservations cannot grow


class QCDefinitions(unittest.TestCase):
    """QC-LOG Q1-Q3: definitions corrected on first use."""

    def test_record_count_any_source(self):
        import qc_ver01
        self.assertEqual(qc_ver01.record_count(H + b"a,b,1\nc,d,2\n"), 2)
        self.assertEqual(qc_ver01.record_count(H + b"a,b,1\nc,d,2"), 2)
        self.assertEqual(qc_ver01.record_count(H + b"a,\xff,1\nc,d,2\n"), 2)     # invalid UTF-8 still counted
        self.assertEqual(qc_ver01.record_count(H + b"\n"), 1)                      # the empty record counts
        self.assertEqual(qc_ver01.record_count(b""), 0)


class Rebuild(unittest.TestCase):
    def test_rebuild_byte_for_byte(self):
        import qc_ver01
        import exec_ledger
        with tempfile.TemporaryDirectory() as tmp:
            b = pathlib.Path(tmp) / "s1"
            (b / "cases" / "abc").mkdir(parents=True)
            (b / "build.py").write_text("import pathlib\np = pathlib.Path('cases/abc')\np.mkdir(parents=True, exist_ok=True)\n"
                                        "(p / 'source.csv').write_text('x')\n")
            (b / "cases" / "abc" / "source.csv").write_text("x")
            ledger = pathlib.Path(tmp) / "executions.json"
            self.assertTrue(qc_ver01.rebuild(b, ledger)["pass"])
            self.assertEqual(exec_ledger.receipt(ledger)["counted"], 1)
            (b / "cases" / "abc" / "source.csv").write_text("y")
            r = qc_ver01.rebuild(b, ledger)
            self.assertFalse(r["pass"])
            self.assertIn("1 files rebuilt differently", r["problems"])
            with self.assertRaises(ValueError):
                qc_ver01.rebuild(b, None)                                   # an uncounted rebuild must be explicit
            self.assertEqual(exec_ledger.receipt(ledger)["counted"], 2)


class Runner(unittest.TestCase):
    """run_arm.py end to end with the real registry and placebos (dev cases only)."""

    def test_run_placebo_and_refusals(self):
        import subprocess
        import stage_a
        with tempfile.TemporaryDirectory() as tmp:
            cases, _ = materialize(tmp, DEV)
            out, ledger = pathlib.Path(tmp) / "out", pathlib.Path(tmp) / "executions.json"
            base = [sys.executable, "-I", str(HERE / "run_arm.py")]
            cmd = ["--", sys.executable, "-I", str(HERE / "placebos.py"), "PC"]
            run = lambda arm, r, c=cmd: subprocess.run(base + [arm, str(cases), str(out), str(r), "--ledger", str(ledger)] + c,
                                                      capture_output=True, text=True)
            for r in (0, 1):
                self.assertEqual(run("P-C", r).returncode, 0)
            costs = json.loads((out / "P-C.run1.costs.json").read_text())
            self.assertEqual((costs["status"], costs["executions"], costs["warmup"]), ("COMPLETE", len(DEV), False))
            self.assertIn("input_bytes_note", costs)
            self.assertIsInstance(costs["read_bytes"], int)
            for c in costs["per_case"]:                                     # the placebo reads all three files
                self.assertGreaterEqual(c["read_bytes"], c["input_bytes"])
            self.assertEqual(json.loads(ledger.read_text())["entries"][1]["consumed"], len(DEV))
            self.assertNotEqual(run("P-C", 1).returncode, 0)                  # no overwrite of a run
            self.assertNotEqual(run("T2", 1).returncode, 0)                   # T2 not frozen yet
            bogus = pathlib.Path(tmp) / "bogus.py"
            bogus.write_text("print('{}')\n")
            self.assertNotEqual(run("P-C", 2, ["--", sys.executable, str(bogus), "PC"]).returncode, 0)  # wrong code
            # the P-C verdicts certify under the registry, so P-C sits at the false-accept ceiling
            sc = score_ver01.score(cases, pathlib.Path(tmp) / "key.jsonl", "P-C", out / "P-C.run1.jsonl")
            self.assertEqual(sc["measures"]["false_accepts"]["numerator"], 7)
            self.assertEqual(sc["measures"]["resolved_correct"]["numerator"], 2)
            self.assertTrue(sc["placebo"])
            summ = stage_a.summarize(out, "P-C", runs=1)
            self.assertEqual(summ["status"], "COMPLETE")
            self.assertTrue(summ["verdicts_identical_across_runs"])
            self.assertEqual((summ["timing_qualification"], summ["warmup_ok"]), ("met", True))
            # Codex, Dec 9 #6: an incomplete warm-up, a partial host or a warm-up from another host voids the median
            w = out / "P-C.run0.costs.json"
            good = json.loads(w.read_text())
            for bad, why in (({"status": "INCOMPLETE"}, "run 0 status"),
                             ({"host": dict(good["host"], machine="")}, "run 0 host"),
                             ({"host": dict(good["host"], release="other")}, "2 hosts"),
                             ({"warmup": False}, "run 0 warmup")):
                w.write_text(json.dumps(dict(good, **bad)))
                s2 = stage_a.summarize(out, "P-C", runs=1)
                self.assertEqual((s2["status"], s2["timing_qualification"], s2["wall_s_median"]),
                                 ("INCOMPLETE", "unmet", "VOID"), why)
                self.assertTrue(any(why in m for m in s2["unmet"]), (why, s2["unmet"]))
            w.unlink()
            s3 = stage_a.summarize(out, "P-C", runs=1)
            self.assertEqual((s3["status"], s3["warmup_ok"], s3["unmet"]), ("INCOMPLETE", False, ["run 0 missing"]))

    def test_schedule_is_counterbalanced(self):
        import stage_a
        rows = stage_a.WILLIAMS_4
        for col in range(4):
            self.assertEqual(sorted(r[col] for r in rows), [0, 1, 2, 3])
        pairs = [(r[i], r[i + 1]) for r in rows for i in range(3)]
        self.assertEqual(len(set(pairs)), 12)
        steps = stage_a.schedule()
        self.assertEqual(len(steps), 4 * (stage_a.RUNS + 1))
        for arm in stage_a.TIMED_ARMS:
            self.assertEqual(sorted(r for r, a in steps if a == arm), list(range(stage_a.RUNS + 1)))


class AddendumB1(unittest.TestCase):
    """The grand_* member-type check (addendum B1), on the public dev cases only."""

    def test_readings_agree_and_check_is_live(self):
        import addendum_b1_check as ab
        with tempfile.TemporaryDirectory() as tmp:
            materialize(tmp, DEV)
            r = ab.check_set(tmp)
            self.assertEqual((r["cases"], r["keys_unchanged"], r["qc_eligibility_identical"]), (len(DEV), True, True))
            live = 0                                            # the grand comparison is not vacuous on dev
            for cid, (cls, claim, (s, o, rep)) in DEV.items():
                for w in ab.candidates(s, o, rep):
                    if ab.is_grand(w):
                        ok = agg1.witness_valid(w, s, o, rep)[0]
                        wi = ab.as_I(w)
                        self.assertEqual(ok, ab.valid_I(wi, s, o, rep), cid)
                        self.assertFalse(ab.valid_I(w, s, o, rep))                       # strings are not reading I
                        self.assertFalse(ab.valid_I(dict(wi, claimed=True), s, o, rep))  # nor are booleans
                        live += ok
            self.assertGreater(live, 0)
            key = pathlib.Path(tmp) / "key.jsonl"                 # a wrong key is caught
            lines = key.read_text().splitlines()
            first = json.loads(lines[0])
            first["claim"] = "TRUE" if first["claim"] != "TRUE" else "FALSE"
            key.write_text("\n".join([json.dumps(first)] + lines[1:]) + "\n")
            self.assertFalse(ab.check_set(tmp)["keys_unchanged"])


class SelfConsistency(unittest.TestCase):
    def test_random_sources(self):
        import random
        rnd = random.Random(20261209)
        groups = ["n", "s", "e ", " w", "caf\u00e9", "cafe\u0301", "", "x" * 64, "\u65e5\u672c", "a b",
                  "\u0958" * 64, " \u0958 ", "\u0085", ""]
        for _ in range(400):
            lines = ["row_id,group,amount_cents"]
            for i in range(rnd.randint(0, 12)):
                rid = "r%d" % rnd.randint(0, 8)
                amt = rnd.choice(["0", "-1", "7", "1000000000000000", "-1000000000000000", "01", "-0", "12"])
                lines.append("%s,%s,%s" % (rid, rnd.choice(groups), amt))
                if rnd.random() < 0.1:
                    lines.append(lines[-1])
            src = ("\n".join(lines) + rnd.choice(["\n", ""])).encode()
            for res_key, out in agg1.expected_outputs(src).items():
                self.assertTrue(agg1.output_grammar_ok(out), (src, out))
                ev = agg1.evaluate(src, out, report(src, out))
                self.assertIn(ev["claim"], ("TRUE", "INDET"), (src, out))
                self.assertNotEqual(ev["components"]["OUT"], "FALSE")


class Bounds(unittest.TestCase):
    def test_zero_of_n(self):
        for n in (4, 12, 40):
            self.assertAlmostEqual(score_ver01.cp_upper(0, n), 1 - 0.05 ** (1 / n), places=5)

    def test_monotone(self):
        self.assertLess(score_ver01.cp_upper(1, 40), score_ver01.cp_upper(2, 40))
        self.assertEqual(score_ver01.cp_upper(40, 40), 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=1)

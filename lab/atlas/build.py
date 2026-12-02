#!/usr/bin/env python3
"""Assemble the Boundary Atlas page: inject the tested engine (atlas-core.js,
exercised by test_atlas_core.js) and the sealed evidence JSON into the page
template. The committed boundary-atlas.html is the exact published artifact."""
import json
import pathlib

here = pathlib.Path(__file__).parent
tpl = (here / "atlas-page.html").read_text()
core = (here / "atlas-core.js").read_text()
assert "</script" not in core.lower()

def embed(name):
    data = json.loads((here / "data" / name).read_text())
    return json.dumps(data, separators=(",", ":")).replace("</", "<\\/")

out = (tpl
       .replace("/*__CORE_JS__*/", core)
       .replace("__DATA_REGISTER__", embed("week1-register.json"))
       .replace("__DATA_OUTCOMES__", embed("week1-outcomes.json"))
       .replace("__DATA_SCORECARD__", embed("week1-scorecard.json"))
       .replace("__DATA_WITNESSES__", embed("lemma_hunt_witnesses.json")))
for token in ("__DATA_", "__CORE_JS__"):
    assert token not in out, f"unfilled placeholder {token}"
(here / "boundary-atlas.html").write_text(out)
print(f"boundary-atlas.html written: {len(out):,} bytes")

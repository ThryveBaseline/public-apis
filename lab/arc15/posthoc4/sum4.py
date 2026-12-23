"""ARC-15 post-hoc 4, summary. Reads the RESULT lines of posthoc4_<arm>_<stream>.txt in this folder and applies EXPECT.md.

    python3 -s sum4.py
"""
import glob
import os

HERE = os.path.dirname(os.path.abspath(__file__))
T = 14.7

if __name__ == "__main__":
    rows = [ln.split() for f in sorted(glob.glob(os.path.join(HERE, "posthoc4_*_*.txt"))) for ln in open(f) if ln.startswith("RESULT")]
    R = [{"stream": r[1], "arm": r[2], "adopted": int(r[4]), "stored": int(r[6]), "same": r[8] == "True", "out": float(r[10]), "stored_out": float(r[12]), "best": float(r[14]), "stored_best": float(r[16])} for r in rows]
    inv = [r for r in R if r["arm"] == "INV"]; nul = [r for r in R if r["arm"] == "NULL"]
    print(f"runs read: INV {len(inv)}, NULL {len(nul)} (17 each expected)")
    for r in R:
        print(f"  {r['stream']:8s} {r['arm']:4s} adopted {r['adopted']} (stored {r['stored']}) same terms {r['same']}; outside {r['out']:.3f} (stored {r['stored_out']:.3f}); best evidence {r['best']} (stored {r['stored_best']})")
    if len(inv) == 17 and len(nul) == 17:
        na = sum(r["adopted"] for r in nul); nb = max(r["best"] for r in nul)
        print(f"S2 {'held' if na == 0 and nb < T else 'FAILED'}: NULL adopted {na} over 17 streams; its best evidence {nb} (threshold {T}); stored run: adopted {sum(r['stored'] for r in nul)}, best {max(r['stored_best'] for r in nul)}")
        ns = sum(r["same"] for r in inv); print(f"S3 {'held' if ns >= 15 else 'FAILED'}: INV adopted the same families at the same searches on {ns} of 17 streams; differs on {[r['stream'] for r in inv if not r['same']]}")
        d = [abs(r["out"] - r["stored_out"]) for r in inv]; nd = sum(x <= 0.02 for x in d)
        print(f"S4 {'held' if nd >= 15 and sum(d) / 17 <= 0.01 else 'FAILED'}: INV's outside hit rate within 0.02 of the stored one on {nd} of 17 streams; mean absolute change {sum(d) / 17:.4f}; largest {max(d):.4f} ({inv[d.index(max(d))]['stream']})")
        dn = [abs(r["out"] - r["stored_out"]) for r in nul]; print(f"   NULL's outside hit rate: largest change {max(dn):.4f}")

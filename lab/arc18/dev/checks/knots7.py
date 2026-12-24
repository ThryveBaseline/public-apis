"""the rival's own error with 6 and with 7 knots an input on the three-input development panels (spread cells).
The fourth such panel (produc) was left out at first; the check of the registration text found that, and it was
added and run afterwards (knots7_produc_out.txt)."""
import sys, os, time
import numpy as np
S = sys.argv[1]; sys.path.insert(0, S + "/arc18reg"); sys.path.insert(1, S + "/audit18b/arc17")
import real18 as R
D = S + "/reh6/data/multi"; SPEC = {"guns": ("AER__Guns.csv", "state", "year", "prisoners+density+income", "violent"), "gasoline": ("plm__Gasoline.csv", "country", "year", "lincomep+lrpmg+lcarpcap", "lgaspcar"), "cigar": ("plm__Cigar.csv", "state", "year", "price+ndi+pimin", "sales"), "produc": ("plm__Produc.csv", "state", "year", "pcap+emp+unemp", "gsp")}
for name in sys.argv[2].split(","):
    f, idc, oc, xcs, yc = SPEC[name]; subj = R.load(os.path.join(D, f), idc, oc, xcs, yc); N, keep = R.plan(subj, 3)
    for seed in (1, 2, 3):
        Xtr, otr, ytr, Xte, ote, yte, ok = R.fleet(subj, keep, N, "spread", np.random.default_rng([seed, True])); row = []
        for k in (6, 7):
            R.GK[3] = k; t0 = time.time(); p, info = R.run("GAMM", Xtr, otr, ytr, Xte, ote, seed); row.append((float(np.sqrt(np.nanmean(np.where(ok, p - yte, np.nan) ** 2))), time.time() - t0, info["capped"], info["start"]))
        print(f"{name} spread {seed}: {len(keep)} subjects | 6 knots {row[0][0]:.4f} ({row[0][1]:.0f} s, capped {row[0][2]}, {row[0][3]}) | 7 knots {row[1][0]:.4f} ({row[1][1]:.0f} s, capped {row[1][2]}, {row[1][3]}) | log(6 / 7) {np.log(row[0][0] / row[1][0]):+.3f}", flush=True)

"""Check 2: the zero-fill of the influenza file. Values printed for 2023 and 2024 only; other years: structure and counts
that say nothing of levels (column names, label range, number of regions, non-numeric cells)."""
import csv, sys, os, collections
raw = sys.argv[1]
def rows(p):
    with open(p, newline="", encoding="utf-8-sig", errors="replace") as f:
        yield from csv.DictReader(f, delimiter="\t")
for folder, fn in (("rki_flu", "IfSG_Influenzafaelle.tsv"), ("rki_rsv", "IfSG_RSVfaelle.tsv")):
    p = os.path.join(raw, folder, fn); R = list(rows(p)); print("\n==", fn, "columns:", list(R[0].keys()), "rows", len(R))
    ages = sorted({r["Altersgruppe"] for r in R}); regs = sorted({r["Region"] for r in R}); print("age groups:", ages); print("regions:", len(regs), regs)
    labs = sorted({r["Meldewoche"] for r in R}); print("labels from", labs[0], "to", labs[-1], "count", len(labs), "; malformed labels:", [l for l in labs if not (len(l) == 8 and l[4:6] == "-W")][:5])
    st = [r for r in R if r["Altersgruppe"] == "00+" and r["Region"] != "Deutschland"]
    print("all-age state rows:", len(st), "; span of their labels:", min(r["Meldewoche"] for r in st), "to", max(r["Meldewoche"] for r in st))
    def isnum(t):
        try: float(t); return True
        except Exception: return False
    print("all-age state rows with a non-numeric Inzidenz (all years, count):", sum(not isnum(r["Inzidenz"]) for r in st), "; non-numeric Fallzahl:", sum(not isnum(r["Fallzahl"]) for r in st))
    print("regions per year among all-age state rows:", {y: len({r["Region"] for r in st if r["Meldewoche"][:4] == y}) for y in sorted({r["Meldewoche"][:4] for r in st})})
    # duplicate keys
    c = collections.Counter((r["Region"], r["Meldewoche"]) for r in st); print("duplicate (region, week) keys:", sum(v > 1 for v in c.values()))
    for year in ("2023", "2024"):
        nat = {int(r["Meldewoche"][6:8]): float(r["Fallzahl"]) for r in R if r["Altersgruppe"] == "00+" and r["Region"] == "Deutschland" and r["Meldewoche"][:4] == year}
        sums = collections.defaultdict(float); have = collections.defaultdict(set); zero_rows = 0
        for r in st:
            if r["Meldewoche"][:4] == year:
                w = int(r["Meldewoche"][6:8]); sums[w] += float(r["Fallzahl"]); have[w].add(r["Region"]); zero_rows += float(r["Fallzahl"]) == 0 and 32 <= w <= 49
        st_regs = sorted({r["Region"] for r in st})
        absent = [(w, s) for w in range(32, 50) for s in st_regs if s not in have[w]]
        mism = [(w, nat.get(w), sums[w]) for w in range(32, 50) if nat.get(w) != sums[w]]
        # state-weeks where the all-age row is absent but some other age-group row exists
        other = {(r["Region"], int(r["Meldewoche"][6:8])) for r in R if r["Altersgruppe"] != "00+" and r["Meldewoche"][:4] == year}
        ghost = [(w, s) for (w, s) in absent if (s, w) in other]
        print(f"{year}: season weeks 32-49: absent all-age state-weeks {len(absent)}; rows written with Fallzahl 0: {zero_rows}; weeks where national Fallzahl != sum of state rows: {len(mism)} {mism[:6]}; absent all-age rows that have another age group's row: {len(ghost)}")
        print("   absent by state:", dict(collections.Counter(s for w, s in absent)))
        # incidence 0 with cases > 0?
        print("   state rows in season with Inzidenz 0 but Fallzahl > 0:", sum(float(r['Inzidenz']) == 0 and float(r['Fallzahl']) > 0 for r in st if r['Meldewoche'][:4] == year and 32 <= int(r['Meldewoche'][6:8]) <= 49))

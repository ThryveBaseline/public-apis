"""Pick weather stations by rule from the station list alone (no measurement is read): the stations flagged as members of the
Global Surface Network, sorted by identifier, every k-th one so that TAKE are taken.   python3 -I pick_stations.py <ghcnd-stations.txt> <out json> [take]"""
import json, sys
take = int(sys.argv[3]) if len(sys.argv) > 3 else 80; gsn = []
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    if l[72:75] == "GSN":
        gsn.append({"id": l[0:11], "lat": float(l[12:20]), "lon": float(l[21:30]), "name": l[41:71].strip()})
gsn.sort(key=lambda s: s["id"]); k = len(gsn) / take; pick = [gsn[int(i * k)] for i in range(take)]
json.dump(pick, open(sys.argv[2], "w"), indent=0)
print(len(gsn), "flagged stations;", len(pick), "taken; northern", sum(s["lat"] > 0 for s in pick), "southern", sum(s["lat"] <= 0 for s in pick), "; identifier prefixes", sorted({s["id"][:2] for s in pick})[:60])

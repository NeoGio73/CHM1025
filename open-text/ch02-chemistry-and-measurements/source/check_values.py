"""Recheck every number in the Chapter 2 setups, so none depends on hand arithmetic.

Checks each entry of "calcs" in content.json (start × conversion factors = result, rounded to
its stated significant figures) and the worked solution of every word problem.
Run:  python3 check_values.py      (prints each value; exits with an error if one does not match)
"""
import json, re, sys
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
def num(s):
    m = re.match(r"^([\d.]+)(?: × 10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+))?$", s)
    return D(m.group(1)) * (D(10) ** int(m.group(2).translate(SUP)) if m.group(2) else 1)
def sigfigs(s):
    s = s.split(" ×")[0]
    d = s.replace(".", "").lstrip("0") if "." in s else s.lstrip("0").rstrip("0")
    return max(len(d), 1)
def rnd(x, n): return x.quantize(D(1).scaleb(x.adjusted() - n + 1), rounding=ROUND_HALF_UP)

c = json.loads((Path(__file__).resolve().parent / "content.json").read_text())
bad = 0
print("Setups shown in the reading and the worked examples")
for key, k in c["calcs"].items():
    x = D(k["start"][0])
    for top, bot in k["factors"]: x = x * D(top[0]) / D(bot[0])
    want, got = rnd(x, k["sf"]), num(k["result"][0])
    ok = want == got and (sigfigs(k["result"][0]) == k["sf"])
    bad += not ok
    print(f"  {key:8s} calculator {float(x):<14.8g} -> {k['result'][0]} {k['result'][1]}  ({k['sf']} significant figures)  {'ok' if ok else 'MISMATCH: expected ' + str(want)}")

EQ = {"km_m": ("1", "1000"), "m_cm": ("1", "100"), "m_mm": ("1", "1000"), "kg_g": ("1", "1000"), "g_mg": ("1", "1000"), "mg_ug": ("1", "1000"),
      "L_mL": ("1", "1000"), "L_dL": ("1", "10"), "dL_mL": ("1", "100"), "mL_cm3": ("1", "1"), "ft_in": ("1", "12"), "yd_ft": ("1", "3"),
      "mi_ft": ("1", "5280"), "gal_qt": ("1", "4"), "qt_pt": ("1", "2"), "lb_oz": ("1", "16"), "day_h": ("1", "24"), "h_min": ("1", "60"),
      "min_s": ("1", "60"), "in_cm": ("1", "2.54"), "m_yd": ("1", "1.09"), "km_mi": ("1", "0.621"), "L_qt": ("1", "1.06"), "qt_mL": ("1", "946"),
      "kg_lb": ("1", "2.20"), "lb_g": ("1", "454")}
MEASURED = {"m_yd", "km_mi", "L_qt", "qt_mL", "kg_lb", "lb_g"}
print("Word problems (answer for each set of numbers)")
for p in c["wordproblems"]:
    out = []
    for g in p["given"]["values"]:
        x, sf = D(g), [sigfigs(g)]
        for key, top in p["path"]:
            if key in p.get("local", {}):
                e = p["local"][key]; a, b = e[0], e[3]
                if not e[2]: sf.append(sigfigs(a))
                if not e[5]: sf.append(sigfigs(b))
            else:
                a, b = EQ[key]
                if key in MEASURED: sf.append(sigfigs(b))
            x = x * D(a) / D(b) if top == "a" else x * D(b) / D(a)
        out.append(f"{g} -> {rnd(x, min(sf)):f}" if abs(x) >= D("0.001") else f"{g} -> {rnd(x, min(sf)):.{min(sf)-1}E}")
    for k in p["tray"]: assert k in EQ or k in p.get("local", {}), (p["id"], k)
    print(f"  {p['id']:12s} {p['need']:10s} " + "; ".join(out))
sys.exit(1 if bad else 0)

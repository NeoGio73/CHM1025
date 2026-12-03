"""Every number on the Chapter 7 page, computed here so none is typed by hand.

Atomic masses: IUPAC standard atomic weights (from the `periodictable` package),
rounded to two decimal places (H to three), as on most intro periodic tables.
Run:  python3 compute_values.py   (prints the values; masses.json is written for the page)
"""
import json, re
from decimal import Decimal, ROUND_HALF_UP
import periodictable as pt

ELEMENTS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni "
            "Cu Zn Ga Ge As Se Br Kr Rb Sr Ag Sn I Xe Cs Ba Pt Au Hg Pb U").split()
def r(x, n): return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-n), ROUND_HALF_UP))
M = {e: (r(getattr(pt, e).mass, 3) if e == "H" else r(getattr(pt, e).mass, 2)) for e in ELEMENTS}
NA = 6.022e23

def parse(f):
    tokens = re.findall(r"([A-Z][a-z]?|\(|\)|\d+)", f)
    stack = [{}]; i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == "(":
            stack.append({})
        elif t == ")":
            g = stack.pop(); k = 1
            if i + 1 < len(tokens) and tokens[i + 1].isdigit(): k = int(tokens[i + 1]); i += 1
            for e, c in g.items(): stack[-1][e] = stack[-1].get(e, 0) + c * k
        else:
            k = 1
            if i + 1 < len(tokens) and tokens[i + 1].isdigit(): k = int(tokens[i + 1]); i += 1
            stack[-1][t] = stack[-1].get(t, 0) + k
        i += 1
    return stack[0]
def mm(f): return sum(M[e] * c for e, c in parse(f).items())
def sf(x, n):
    from math import log10, floor
    if x == 0: return "0"
    d = n - 1 - floor(log10(abs(x)))
    return f"{round(x, d):.{max(d,0)}f}"
def sci(x, n): m = f"{x:.{n-1}e}"; a, b = m.split("e"); return f"{a} × 10^{int(b)}"

out = {}
def show(k, v): out[k] = v; print(f"{k:34s} {v}")

# Part 1: counting
show("0.500 mol H2O molecules", sci(0.500 * NA, 3) + " molecules")
show("H atoms in 0.500 mol H2O", sci(0.500 * 2 * NA, 3) + " H atoms")
show("1.20e24 atoms Fe -> mol", sf(1.20e24 / NA, 3) + " mol Fe")
# Part 2: molar mass
for f in ["H2O", "CO2", "NaCl", "NaHCO3", "C8H10N4O2", "C6H12O6", "Ca3(PO4)2", "C9H8O4", "NH4NO3", "C6H8O6", "C3H4O3"]:
    show("M " + f, f"{mm(f):.2f} g/mol")
# Part 3: conversions
show("25.0 g NaCl -> mol", sf(25.0 / mm("NaCl"), 3) + " mol")
show("0.250 mol CO2 -> g", sf(0.250 * mm("CO2"), 3) + " g")
show("325 mg aspirin -> mol", sci(0.325 / mm("C9H8O4"), 3) + " mol")
show("325 mg aspirin -> molecules", sci(0.325 / mm("C9H8O4") * NA, 3) + " molecules")
show("200. mg caffeine -> mol", sci(0.200 / mm("C8H10N4O2"), 3) + " mol")
show("200. mg caffeine -> molecules", sci(0.200 / mm("C8H10N4O2") * NA, 3) + " molecules")
show("10.0 g H2O -> molecules", sci(10.0 / mm("H2O") * NA, 3) + " molecules")
show("2.50 mol glucose -> g", sf(2.50 * mm("C6H12O6"), 3) + " g")
# Part 4: percent composition
show("%H in H2O", f"{2*M['H']/mm('H2O')*100:.2f} %")
show("%O in H2O", f"{M['O']/mm('H2O')*100:.2f} %")
for e, c in parse("NH4NO3").items(): show(f"%{e} in NH4NO3", f"{c*M[e]/mm('NH4NO3')*100:.2f} %")
for e, c in parse("NaHCO3").items(): show(f"%{e} in NaHCO3", f"{c*M[e]/mm('NaHCO3')*100:.2f} %")
# from masses: 2.40 g C + 0.600 g H -> ethane-like 3.00 g sample
show("%C of 2.40 g C in 3.00 g", f"{2.40/3.00*100:.1f} %")
# Part 5: empirical formula of vitamin C from its true composition
pc = {e: c * M[e] / mm("C6H8O6") * 100 for e, c in parse("C6H8O6").items()}
for e in pc: show(f"vitC %{e}", f"{pc[e]:.2f} %")
given = {e: round(pc[e], 2) for e in pc}
mol = {e: given[e] / M[e] for e in given}
for e in mol: show(f"vitC mol {e} in 100 g", f"{mol[e]:.3f} mol")
small = min(mol.values())
for e in mol: show(f"vitC ratio {e}", f"{mol[e]/small:.3f}")
for e in mol: show(f"vitC x3 {e}", f"{3*mol[e]/small:.2f}")
# Part 5b: easy one: 40.0 % C, 6.71 % H, 53.3 % O -> CH2O (glucose / formaldehyde family)
g2 = {"C": 40.0, "H": 6.71, "O": 53.3}
m2 = {e: g2[e] / M[e] for e in g2}; s2 = min(m2.values())
for e in m2: show(f"CH2O mol {e}", f"{m2[e]:.3f} mol, ratio {m2[e]/s2:.2f}")
# Part 6: molecular formula
show("n vitC", f"{mm('C6H8O6')/mm('C3H4O3'):.2f}")
show("n glucose from CH2O (180.16)", f"{mm('C6H12O6')/mm('CH2O'):.2f}  CH2O={mm('CH2O'):.2f}")
# a 1.5 case: Fe2O3 from 69.94 % Fe
pFe = 2*M["Fe"]/mm("Fe2O3")*100; show("Fe2O3 %Fe", f"{pFe:.2f} %")
mf, mo = pFe/M["Fe"], (100-pFe)/M["O"]; show("Fe2O3 ratio O/Fe", f"{mo/mf:.3f}")

json.dump({"masses": M, "avogadro": NA}, open("masses.json", "w"))

# ---- check that the page quotes these values exactly ----
# (wrong answers are computed the way a student would, from the rounded molar masses shown)
def mmr(f): return round(mm(f), 2)
SUPS = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
def page_sci(x, n):
    a, b = f"{x:.{n-1}e}".split("e"); return f"{a} × 10{str(int(b)).translate(SUPS)}"
content = open("content.json", encoding="utf-8").read()
expect = {
    "0.500 mol H2O": page_sci(0.500 * NA, 3), "Fe atoms": None,
    "M H2O": f"{mm('H2O'):.2f} g/mol", "M Ca3(PO4)2": f"{mm('Ca3(PO4)2'):.2f} g/mol",
    "Ca subtotal": f"{3*M['Ca']:.2f} g/mol", "P subtotal": f"{2*M['P']:.2f} g/mol", "O subtotal": f"{8*M['O']:.2f} g/mol",
    "M glucose": f"{mm('C6H12O6'):.2f} g", "M NaHCO3": f"{mm('NaHCO3'):.2f} g/mol",
    "M caffeine": f"{mm('C8H10N4O2'):.2f} g/mol", "M CO2": f"{mm('CO2'):.2f} g/mol",
    "NaCl mol": f"{25.0/mm('NaCl'):.3f} mol",
    "aspirin mol": page_sci(0.325/mm('C9H8O4'), 3), "aspirin molecules": page_sci(0.325/mm('C9H8O4')*NA, 3),
    "H atoms": page_sci(0.500*2*NA, 3), "water molecules": page_sci(10.0/mm('H2O')*NA, 3),
    "glucose g": page_sci(2.50*mm('C6H12O6'), 3) + " g", "H atoms 1 mol": page_sci(2*NA, 4),
    "O atoms in 2.00 mol CO2": page_sci(2.00*2*NA, 3), "mass of 3.01e23 CO2": f"{3.01e23/NA*mm('CO2'):.1f} g",
    "mol H2O in 10 g": f"{10.0/mm('H2O'):.3f} mol", "mol CO2 in 10 g": f"{10.0/mm('CO2'):.3f} mol",
    # distractors, computed the way a student would
    "NaHCO (no O3)": f"{M['Na']+M['H']+M['C']+M['O']:.2f} g/mol", "NaHCO2": f"{M['Na']+M['H']+M['C']+2*M['O']:.2f} g/mol",
    "HCO3": f"{M['H']+M['C']+3*M['O']:.2f} g/mol", "CO": f"{M['C']+M['O']:.2f} g/mol", "C2O2": f"{2*M['C']+2*M['O']:.2f} g/mol",
    "NaCl x": page_sci(25.0*mm('NaCl'), 3) + " mol", "NaCl flip": f"{mm('NaCl')/25.0:.2f} mol",
    "water x": page_sci(10.0*mmr('H2O')*NA, 3), "glucose /": f"{mm('C6H12O6')/2.50:.1f} g", "glucose inv": page_sci(2.50/mm('C6H12O6'), 3) + " g",
    "aspirin x": page_sci(325*mmr('C9H8O4'), 3) + " mol", "aspirin inv": f"{mm('C9H8O4')/325:.3f} mol",
    "O atoms, forgot x2": page_sci(2.00*NA, 3), "O atoms, x4": page_sci(2.00*4*NA, 3),
    "CO2 mass x": page_sci(3.01e23*mmr('CO2'), 3) + " g",
    # Part 4 and the N2 question
    "N2": f"{2*M['N']:.2f} g/mol", "N/2": f"{r(M['N']/2, 2):.2f} g/mol", "3N": f"{3*M['N']:.2f} g/mol",
    "M (NH4)2CO3 H count": "8.00 mol H", "OH- in 0.100 mol": f"{0.100*2:.3f} mol",
    "water from H atoms": f"{3.00e23/NA/2*mm('H2O'):.2f} g", "forgot the 2": f"{3.00e23/NA*mmr('H2O'):.2f} g",
    "halved twice": f"{3.00e23/NA/4*mm('H2O'):.2f} g", "half molar mass": f"{mmr('H2O')/2:.2f} g",
    "antacid ions": page_sci(2*0.500/mm('CaCO3')*NA, 3), "M CaCO3": f"{mm('CaCO3'):.2f}",
}
bad = [f"{k}: {v}" for k, v in expect.items() if v is not None and v not in content]
# the fraction setups: check every result against a fresh calculation
C = json.loads(content)["calcs"]
def val(t): a, _, b = t.partition(" × 10"); return float(a) * (10 ** int(b.translate(str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-"))) if b else 1)
for key, c in C.items():
    x = val(c["start"][0])
    for top, bot in c["factors"]: x = x * val(top[0]) / val(bot[0])
    r = val(c["result"][0])
    if abs(x - r) > 0.006 * abs(r): bad.append(f"calc {key}: computed {x:.4g}, page says {c['result'][0]}")
print(f"checked {len(C)} fraction setups")
print("\nall page values found" if not bad else "\nMISSING:\n" + "\n".join(bad))

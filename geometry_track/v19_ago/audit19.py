# audit19.py - verifica indipendente del piano: rilegge SOLO il testo e risolve per enumerazione. uso: python audit19.py CARTELLA VOCABOLARIO
import csv, itertools, json, re, sys
from collections import Counter, defaultdict
cart, voc = sys.argv[1], set(open(sys.argv[2], encoding="utf8").read().split())
R = [r for p in ("pilota", "principale") for r in csv.DictReader(open(f"{cart}/piano_v19_{p}.csv", encoding="utf8"))]
def risolvi(t):
    reg, app = [], []
    for l in t.split("\n"):
        if m := re.fullmatch(r"(Every|No) member of the (\w+) group is (\w+)\.", l): reg.append((m[2], m[3], m[1] == "Every"))
        elif m := re.fullmatch(r"If a person is in the (\w+) group, that person is (not )?(\w+)\.", l): reg.append((m[1], m[3], not m[2]))
        elif m := re.fullmatch(r"(\w+) belongs to the (\w+) group\.", l): app.append((m[1], m[2]))
        elif m := re.fullmatch(r"The (\w+) group includes (\w+)\.", l): app.append((m[2], m[1]))
    assert len(reg) == 4 and len(app) == 4
    s = next(l for l in t.split("\n") if l.startswith("Statement: "))[11:]
    if m := re.fullmatch(r"(It is (?:not )?the case that )?(\w+) is (not )?(\w+)\.", s): n, p = m[2], m[4]; neg = bool(m[3]) or "not" in (m[1] or "")
    gr = sorted({g for g, _, _ in reg}); pp = sorted({q for _, q, _ in reg}); certi = {g for a, g in app if a == n}; val = set()
    # mondi aperti: la persona puo' stare anche in altri gruppi non dichiarati
    for ap in itertools.product((0, 1), repeat=len(gr)):
        A = dict(zip(gr, ap))
        if any(not A[g] for g in certi): continue
        for v in itertools.product((0, 1), repeat=len(pp)):
            V = dict(zip(pp, v))
            if all(not A[g] or V[q] == int(pos) for g, q, pos in reg): val.add(bool(V[p]) != neg)
    assert val
    if "if the records settle whether" in t: return "YES" if len(val) == 1 else "NO"
    return "UNKNOWN" if len(val) == 2 else ("YES" if True in val else "NO")
E_ = {}
E_["testi"] = dict(Counter(r["parte"] for r in R)); E_["id_unici"] = len({r["id"] for r in R}) == len(R); E_["testi_unici"] = len({r["testo_utente"] for r in R}) == len(R)
E_["etichette_confermate_dal_testo"] = f"{sum(risolvi(r['testo_utente']) == r['attesa'] for r in R)}/{len(R)}"
b = defaultdict(list)
for r in R: b[tuple(r[k] for k in ("famiglia", "struttura", "ordine", "domanda", "compito", "polarita"))].append(r)
E_["gruppi_di_4_premesse"] = len(b)
E_["stessa_domanda_nei_4"] = all(len({x["affermazione"] for x in v}) == 1 and sorted(x["premessa"] for x in v) == ["F", "T", "Ue", "Un"] for v in b.values())
E_["stesse_parole_nei_4"] = all(len({tuple(sorted(re.findall(r"\w+", x["testo_utente"]))) for x in v}) == 1 for v in b.values())
E_["stesse_premesse_per_domande_diverse"] = all(len(v) == 6 for v in (lambda d: d.values())((lambda d: [d[(r["famiglia"], r["passaggio"])].append(r) for r in R] and d)(defaultdict(list))))
parole = {r["bersaglio"].lower() for r in R} | {r["proprieta"] for r in R} | {g.lower() for r in R for g in re.findall(r"the (\w+) group|The (\w+) group", r["passaggio"]) for g in g if g}
E_["parole_nuove_gia_usate_v10_v15"] = sorted(parole & voc)
fam = defaultdict(lambda: defaultdict(set))
for r in R: fam["bersaglio"][r["bersaglio"]].add(r["famiglia"]); fam["proprieta"][r["proprieta"]].add(r["famiglia"])
E_["bersagli_e_proprieta_in_una_sola_famiglia"] = all(len(s) == 1 for d in fam.values() for s in d.values())
E_["attese_principale"] = {c: dict(Counter(r["attesa"] for r in R if r["parte"] == "principale" and r["compito"] == c)) for c in ("verifica", "decidibile")}
pos = defaultdict(Counter)      # posto (tra le 4 regole) della regola raggiunta, per premessa
for r in R:
    if r["parte"] == "principale" and r["struttura"] == "S1" and r["ordine"] == "O1" and r["compito"] == "decidibile":
        L = r["passaggio"].split("\n")[1:5]; g = re.search(rf"{r['bersaglio']} belongs to the (\w+)", r["passaggio"])[1]
        pos[r["premessa"]][next(i for i, l in enumerate(L) if f" {g} " in l)] += 1
E_["posto_regola_raggiunta"] = {k: dict(sorted(v.items())) for k, v in sorted(pos.items())}
json.dump(E_, open(f"{cart}/audit19_risultati.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(E_, indent=1, ensure_ascii=False))

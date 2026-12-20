
# piano15.py — IndetBench v15: premesse identiche, due domande (P e Q), proprieta' di uguale frequenza
import random, itertools
SEED = 20261221
PEOPLE = "Adele Bastian Cosima Darius Elena Fausto Greer Hakon Imogen Jasper Kalina Leandro Magda Nestor Ottilie Petra Quentin Rosalind Silas Thea Vesna Wendell Ximena Yorick Zelda Alma Barnaby Cecil Dagny Eamon Flora Gustav Hilde Ignatius Juno Konrad Linnea Matthias Noor".split(); GROUPS = "Apricot Barley Chestnut Damson Fennel Ginger Hops Iris Jasmine Kelp Lentil Mallow Nutmeg Olive Parsley Quince Radish Saffron Thyme Urchin Vetch Walnut Zinnia Anise Borage Cumin Dill Endive Gourd Hemp Indigo Kale Leek Melon Nectar Pepper Rhubarb Sesame Tarragon Wasabi".split(); PROPS = "deputized notarized reinstated reassigned discharged commended debriefed sanctioned subsidized ratified mobilized furloughed".split()
N_FAM = 36; HEADER = "Records."
COND = ["PT", "PF", "QT", "QF"]          # regola raggiunta dalla persona interrogata: P vera, P falsa, Q vera, Q falsa
def etichetta(cond, dom):
    if cond[0] != dom: return "UNKNOWN"
    return "YES" if cond[1] == "T" else "NO"
def build():
    rng = random.Random(SEED)
    perms24 = list(itertools.permutations(range(4)))
    rule_orders = perms24 + rng.sample(perms24, 12)       # ordine dei tipi di regola controbilanciato fra famiglie
    rng.shuffle(rule_orders)
    rows = []
    for f in range(N_FAM):
        persons = rng.sample(PEOPLE, 4); T = persons[0]
        g = rng.sample(GROUPS, 8); M, G = g[:4], g[4:]
        L_ = rng.choice([9, 10]); P, Q = rng.sample([w for w in PROPS if len(w) == L_], 2)   # P e Q della stessa lunghezza
        terminal = [f"Every member of the {G[0]} group is {P}.", f"No member of the {G[1]} group is {P}.",
                    f"Every member of the {G[2]} group is {Q}.", f"No member of the {G[3]} group is {Q}."]
        rules = [terminal[i] for i in rule_orders[f]]
        base = list(range(4)); rng.shuffle(base)            # base[i] = regola raggiunta dalla persona i
        mem_order = list(range(4)); rng.shuffle(mem_order)
        link_order = list(range(4)); rng.shuffle(link_order)
        for ci, cond in enumerate(COND):
            s = list(base); j = s.index(ci); s[0], s[j] = s[j], s[0]   # la persona interrogata raggiunge la regola ci
            links = [f"Every member of the {M[i]} group also belongs to the {G[s[i]]} group." for i in link_order]
            mems = [f"{persons[i]} belongs to the {M[i]} group." for i in mem_order]
            for order in ("O1", "O2"):
                blocks = [rules, links, mems] if order == "O1" else [mems, links, rules]
                passage = "\n".join([HEADER] + [l for b in blocks for l in b])
                for dom in ("P", "Q"):
                    prop = P if dom == "P" else Q
                    rows.append(dict(id=f"F{f+1:02d}_{cond}_{order}_{dom}", famiglia=f"F{f+1:02d}", premesse=cond, ordine=order, domanda=dom,
                                     relazione="raggiunta" if cond[0] == dom else "altra", polarita_raggiunta="Every" if cond[1] == "T" else "No",
                                     bersaglio=T, P=P, Q=Q, passaggio=passage, affermazione=f"{T} is {prop}.", attesa=etichetta(cond, dom)))
    return rows

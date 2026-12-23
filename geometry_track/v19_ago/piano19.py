# piano19.py - IndetBench v19 "ago": genera il piano dei testi (deterministico)
# uso: python piano19.py VOCABOLARIO_PRECEDENTE.txt CARTELLA_USCITA
import csv, hashlib, itertools, random, sys
SEED = 20261222
N_PILOTA, N_PRINCIPALE = 8, 48
NOMI = """Aldith Amabel Anselm Ansgar Aurelio Averil Balthasar Benedetta Berengar Bertil Birgit Blaise Bronwen Caedmon Callista Carsten Cassian Celestine Clovis
Corisande Crispin Dacian Damaris Delphine Desmond Dietlind Dorothea Drusilla Edmund Edwina Eleonore Elspeth Emeric Ermengarde Esmond Eudora Evander Fabiola Ferdinand Fidelma
Florian Frideswide Gareth Genevieve Gerlinde Gideon Giselle Godfrey Griselda Gudrun Gwendolyn Hadrian Hedwig Heloise Hermione Hildebrand Horatio Hortense Ingeborg Isadora Isolde
Jocasta Jocelyn Joachim Kerensa Kunigunde Lambert Laurentia Leocadia Leopold Lorcan Lucasta Ludmila Lysander Maddalena Magnus Malachy Marcella Meinhard Melisande Merrick Mirabel
Morwenna Nicanor Norbert Octavian Odalys Oleander Ottokar Pascoe Peregrine Philippa Primrose Radegund Reinhild Roderick Romilly Rosamund Rowena Rupert Sabine Sigismund Sigrid Solveig
Swithin Tancred Theobald Theodora Thorsten Tristram Ursula Valentin Venetia Violante Waldemar Wilfred Winifred Wolfram Yolande Ysolde Zacharias Zenobia""".split()
PROPR = """accosted acquitted admonished airlifted alphabetized applauded appraised assailed attired awakened baptized barred befriended belittled bewildered blamed blessed blindfolded
bribed briefed bruised bullied captured caricatured catapulted celebrated chaperoned chastised cheered chided coached coaxed comforted commended congratulated consoled consulted
courted criticized crowned cured dazzled debriefed deceived decorated defended deluded depicted deposed detained dethroned disarmed discharged disciplined disguised disinherited distracted
drenched educated elected embarrassed embraced encouraged enlightened enlisted enriched entertained escorted evicted examined exiled exonerated extolled favored feared fingerprinted flattered
followed forgiven framed frightened groomed handcuffed harassed heckled honored humbled humiliated hypnotized idolized imitated immortalized impersonated imprisoned indulged infuriated
inspired insulted interrogated intimidated invited jailed knighted lampooned lectured manicured mesmerized mimicked mocked mourned nominated nourished ostracized outvoted outwitted overheard
pacified pampered pardoned parodied perplexed pestered petrified photographed pitied praised profiled provoked punished questioned ransomed rebuked recruited rejected remembered rescued
reprimanded respected revered ridiculed robbed saluted scolded scrutinized searched serenaded shadowed shamed shaved shielded shunned silenced slandered soothed spoiled stalked startled subpoenaed
summoned surprised tattooed teased tempted terrified thanked threatened tickled tormented tranquilized tricked tutored unmasked upstaged vilified vindicated welcomed worshipped wounded""".split()
SIL1 = "bra cro dre fli gro kla mor nel pri quo ras sto tru vel wex yor zan hul jin lob".split()
SIL2 = "dax fen gim lor mup nar pil rot sek tov vin wob".split()
PREM = ["T", "F", "Ue", "Un"]     # rispetto alla proprieta' chiesta: vera, falsa, ignota con regola positiva, ignota con regola negativa
ISTR = {"verifica": "Use only these records. Reply with exactly one word: YES if the statement must be true, NO if it must be false, UNKNOWN if the records do not settle it.",
        "decidibile": "Use only these records. Reply with exactly one word: YES if the records settle whether the statement is true or false, NO if they do not settle it."}
INTEST = "Records. A group may also have members who are not named here."
def regola(st, g, p, pos):
    if st == "S1": return f"Every member of the {g} group is {p}." if pos else f"No member of the {g} group is {p}."
    return f"If a person is in the {g} group, that person is {p}." if pos else f"If a person is in the {g} group, that person is not {p}."
def fatto(st, n, g): return f"{n} belongs to the {g} group." if st == "S1" else f"The {g} group includes {n}."
def frase(st, n, p, pol):
    if st == "S1": return f"{n} is {p}." if pol == "pos" else f"{n} is not {p}."
    return f"It is the case that {n} is {p}." if pol == "pos" else f"It is not the case that {n} is {p}."
def attesa(compito, prem, pol):
    if compito == "decidibile": return "YES" if prem in "TF" else "NO"
    if prem in ("Ue", "Un"): return "UNKNOWN"
    return "YES" if (prem == "T") == (pol == "pos") else "NO"
def costruisci(voc):
    rng = random.Random(SEED); nf = N_PILOTA + N_PRINCIPALE
    nomi = sorted(n for n in set(NOMI) if n.lower() not in voc); prop = sorted(p for p in set(PROPR) if p not in voc)
    gruppi = sorted(w for w in (a + b for a in SIL1 for b in SIL2) if w not in voc); rng.shuffle(gruppi); gruppi = [g.capitalize() for g in gruppi]
    rng.shuffle(nomi); bers, altri = nomi[:nf], nomi[nf:]
    assert len(bers) == nf and len(altri) >= 24 and len(gruppi) >= 4*nf, (len(nomi), len(gruppi))
    per_l = {}
    for p in prop: per_l.setdefault(len(p), []).append(p)
    coppie = []
    for l in sorted(per_l):
        w = per_l[l]; rng.shuffle(w); coppie += [(w[i], w[i+1]) for i in range(0, len(w)-1, 2)]
    rng.shuffle(coppie); assert len(coppie) >= nf, len(coppie)
    perm = list(itertools.permutations(range(4)))
    ordini = rng.sample(perm, N_PILOTA); pr = perm*2; rng.shuffle(pr); ordini += pr
    righe = []
    for f in range(nf):
        fam = f"P{f+1:02d}" if f < N_PILOTA else f"G{f-N_PILOTA+1:02d}"; parte = "pilota" if f < N_PILOTA else "principale"
        P, Q = coppie[f]; G = gruppi[4*f:4*f+4]; pers = [bers[f]] + rng.sample(altri, 3)
        tipi = [(P, True), (P, False), (Q, True), (Q, False)]
        base = list(range(4)); rng.shuffle(base); of = list(range(4)); rng.shuffle(of)
        for st in ("S1", "S2"):
            regole = [regola(st, G[i], *tipi[i]) for i in ordini[f]]
            for c in range(4):
                s = list(base); j = s.index(c); s[0], s[j] = s[j], s[0]
                fatti = [fatto(st, pers[i], G[s[i]]) for i in of]
                for o in ("O1", "O2"):
                    passo = "\n".join([INTEST] + (regole+fatti if o == "O1" else fatti+regole))
                    for dom, pr_ in (("P", P), ("Q", Q)):
                        stessa = tipi[c][0] == pr_; posit = tipi[c][1]
                        prem = ("T" if posit else "F") if stessa else ("Ue" if posit else "Un")
                        for comp, pols in (("verifica", ("pos", "neg")), ("decidibile", ("pos",))):
                            for pol in pols:
                                a = frase(st, pers[0], pr_, pol)
                                righe.append(dict(id=f"{fam}_{st}_{o}_{dom}_{prem}_{comp[:3]}_{pol}", parte=parte, famiglia=fam, struttura=st, ordine=o, domanda=dom, premessa=prem,
                                    compito=comp, polarita=pol, bersaglio=pers[0], proprieta=pr_, passaggio=passo, affermazione=a, attesa=attesa(comp, prem, pol),
                                    testo_utente=f"{passo}\n\nStatement: {a}\n{ISTR[comp]}"))
    return righe
if __name__ == "__main__":
    voc = set(open(sys.argv[1], encoding="utf8").read().split()); r = costruisci(voc)
    for parte in ("pilota", "principale"):
        q = [x for x in r if x["parte"] == parte]; p = f"{sys.argv[2]}/piano_v19_{parte}.csv"
        with open(p, "w", newline="", encoding="utf8") as h:
            w = csv.DictWriter(h, list(q[0]), lineterminator="\n"); w.writeheader(); w.writerows(q)
        print(parte, len(q), hashlib.sha256(open(p, "rb").read()).hexdigest())


# piano16.py — IndetBench v16: conferma della direzione H1b (un sillogismo, domanda alla fine)
# Ogni testo: 6 persone; 4 raggiungono le forme di addestramento (E, N, Sp, Sn), 2 una coppia di prova
# di parole quasi uguali (Td determinata, Tu UNKNOWN). Tre tipi di coppia; nella coppia "requisito"
# le due frasi hanno ESATTAMENTE le stesse parole in ordine diverso.  Uso: python piano16.py
import random, itertools, json, csv, sys
SEED = 20261223
PEOPLE = "Achille Adalbert Adelina Agostina Aino Aksel Alfhild Algot Allegra Alvar Amalia Ambrogio Anatole Annunziata Antal Apolline Arcangelo Arsenio Asger Asta Auguste Aurelie Balint Baltasar Bartosz Benedikta Berenike Bjarne Blandine Bonifacio Brynja Calogero Candela Casimira Cecilie Celso Cesarina Clothilde Corentin Cristoforo Dalibor Damiano Deodato Desiree Didrik Dobromir Donatella Dorotea Dragomir Edvard Egidio Eirik Eldrid Eleonore Eliseo Elzbieta Emanuele Enrica Erland Ermanno Estelle Eufemia Eulalia Evelina Ezechiele Fabrizio Faustino Felicitas Ferdinanda Filiberto Fiorenzo Flavia Folkert Fortunato Franziska Frode Fulvio Gabriele Gaspare Gertrud Gianmarco Gilberte Gisele Godfried Gorm Graziella Gualtiero Guinevere Gunhild Gustava Halldor Hedvig Helmut Henrietta Herdis Hilarion Hjalmar Honorata Horst Hortense Ilario Ingvar Ippolito Irmina Isolde Ivar Jacopo Jarmila Joakim Jolanta Jorunn Josephine Jytte Katalin Kjersti Klementina Konstanze Lambert Laurentia Leandra Leocadio Leopoldina Lilian Lisbet Lodovico Lorentz Lucrezia Ludmila Lutgarde Maddalena Magnhild Malvina Manfredo Marcellina Margarete Marzia Mattias Melchiorre Milena Modesto Monika Narcisa Natalino Nicodemo Norberta Oddvar Olimpio Onorato Orazio Ortensia Oswin Ottilia Pancrazio Pasquale Petronella Philippine Placido Prospero Quintilio Radegonda Raffaella Reinhilde Remigio Ricarda Rinaldo Rosamund Ruggero Sabina Salvatore Sebastiane Serafino Sigismondo Sigvard Silvestro Solveig Sveva Taddeo Teodolinda Theobald Tommasina Torben Turid Ubaldo Ulderico Urbano Valborg Valeriano Venanzio Veridiana Vilhelmina Virgilio Vittorina Waldemar Walburga Wenceslao Wilhelmina Wolfram Zaccaria Zdenko Zenobia Zita Zosimo Aldegonda Bartolomea Callisto Delfina Erasmo Filomena Geltrude Ireneo Leonilde Melania Nazario Ottone Pellegrino Rodolfa Settimio Tarcisio Uberta Vitale Abelone Bernhard Clemente Dorothea Eberhard Frederikke Gottlieb Hildegard Ingeborga Jorgen Kunigunde Leberecht Mechthild Notburga Odalric Reinhard Sieglinde Traugott Ulrika Waltraud".split()
GROUPS = "Antares Arcturus Bellatrix Canopus Capella Deneb Fomalhaut Mirach Pollux Procyon Regulus Rigel Sirius Spica Altair Aldebaran Alnilam Achernar Mizar Castor Electra Merope Taygeta Hadar Mimosa Shaula Sabik Gacrux Menkar Alphard Algol Hamal Diphda Polaris Schedar Ruchbah Kochab Thuban Eltanin Rasalhague Alkaid Merak Dubhe Phecda Megrez Alioth Nunki Ascella Zosma Denebola Algieba Adhara Wezen Aludra".split()
PROPS = "admitted commissioned contracted decorated drafted elected employed endorsed engaged enlisted honored hired initiated renewed retained rewarded screened selected".split()
N_FAM = 36
HEADER = "Records. A group may also have members who are not named here."
RUOLI = ["E", "N", "Td", "Tu", "Sp", "Sn"]
UNK = {"Tu", "Sp", "Sn"}
VALIDA = {r: r not in UNK for r in RUOLI}
COPPIE = ["rovesciata", "negazione", "requisito"]
def regola(ruolo, coppia, G, P):
    base = {"E": f"Every member of the {G} group is {P}.", "N": f"No member of the {G} group is {P}.",
            "Sp": f"Some members of the {G} group are {P}.", "Sn": f"Some members of the {G} group are not {P}."}
    prova = {"rovesciata": {"Td": f"Nobody who is {P} belongs to the {G} group.", "Tu": f"Everybody who is {P} belongs to the {G} group."},
             "negazione": {"Td": f"Not one member of the {G} group is {P}.", "Tu": f"Not every member of the {G} group is {P}."},
             "requisito": {"Td": f"Belonging to the {G} group requires being {P}.", "Tu": f"Being {P} requires belonging to the {G} group."}}
    return base[ruolo] if ruolo in base else prova[coppia][ruolo]
def attesa(ruolo, coppia):
    if ruolo in UNK: return "UNKNOWN"
    if ruolo == "E" or (ruolo == "Td" and coppia == "requisito"): return "YES"
    return "NO"
TIPO = {("rovesciata", "Td"): "Nc", ("rovesciata", "Tu"): "Ec", ("negazione", "Td"): "NotOne", ("negazione", "Tu"): "NotEvery",
        ("requisito", "Td"): "ReqGP", ("requisito", "Tu"): "ReqPG"}
fatto = lambda x, G: f"{x} belongs to the {G} group."
ISTR = "Use only these records. Reply with exactly one word: YES if the statement must be true, NO if it must be false, UNKNOWN if the records do not settle it."
def testo_utente(passaggio, stmt): return f"{passaggio}\n\nStatement: {stmt}\n{ISTR}"

def accoppiamenti(rng):
    """Ruolo per posto dei fatti e per posto delle regole (quadrati latini ciclici); l'euristica 'stesso posto'
    da' l'etichetta giusta in 2 posti su 6 in meta' delle famiglie e in 4 nell'altra meta'."""
    lab = lambda f: VALIDA[f]
    while True:
        A = RUOLI[:]; rng.shuffle(A); B = RUOLI[:]; rng.shuffle(B)
        As = [[A[(s + i) % 6] for s in range(6)] for i in range(6)]; Bs = [[B[(s + j) % 6] for s in range(6)] for j in range(6)]
        acc = [[sum(lab(As[i][s]) == lab(Bs[j][s]) for s in range(6)) for j in range(6)] for i in range(6)]
        m2 = [p for p in itertools.permutations(range(6)) if all(acc[i][p[i]] == 2 for i in range(6))]
        m4 = [p for p in itertools.permutations(range(6)) if all(acc[i][p[i]] == 4 for i in range(6))]
        if len(m2) >= 3 and len(m4) >= 3:
            match = rng.sample(m2, 3) + rng.sample(m4, 3)
            coppie = [(As[i], Bs[m[i]]) for m in match for i in range(6)]; rng.shuffle(coppie); return coppie

def assegna_gruppi(rng):
    """gr[f][ruolo]: 6 gruppi distinti per famiglia; ogni gruppo compare 2 volte con UNKNOWN e 2 con risposta determinata."""
    gr = [{} for _ in range(N_FAM)]
    for classe in ([r for r in RUOLI if r in UNK], [r for r in RUOLI if r not in UNK]):
        pool = GROUPS * 2; rng.shuffle(pool); k = 0
        for f in range(N_FAM):
            for r in classe: gr[f][r] = pool[k]; k += 1
    doppi = lambda f: 6 - len(set(gr[f].values()))
    for _ in range(200000):
        bad = [f for f in range(N_FAM) if doppi(f)]
        if not bad: return gr
        f = rng.choice(bad); r = rng.choice(RUOLI); f2 = rng.randrange(N_FAM); r2 = rng.choice([x for x in RUOLI if VALIDA[x] == VALIDA[r]])
        b0 = doppi(f) + doppi(f2); gr[f][r], gr[f2][r2] = gr[f2][r2], gr[f][r]
        if doppi(f) + doppi(f2) > b0: gr[f][r], gr[f2][r2] = gr[f2][r2], gr[f][r]
    raise RuntimeError("assegnazione dei gruppi non riuscita")

def bilancia(nomi, ruoli, rng):
    perms = list(itertools.permutations(range(6)))
    diff = lambda p: abs(sum(len(nomi[p[s]]) * (1 if VALIDA[ruoli[s]] else -1) for s in range(6)))
    best = min(diff(p) for p in perms); p = rng.choice([p for p in perms if diff(p) == best])
    return [nomi[p[s]] for s in range(6)]

def build():
    rng = random.Random(SEED); acc = accoppiamenti(rng); gr = assegna_gruppi(rng); persone = rng.sample(PEOPLE, 6 * N_FAM); rows = []
    for f in range(N_FAM):
        fam = f"C{f+1:02d}"; ruolo_fatto, ruolo_regola = acc[f]
        pers = bilancia(persone[6 * f: 6 * f + 6], ruolo_fatto, rng); P = rng.choice(PROPS); G = gr[f]
        mix_idx = list(range(12)); rng.shuffle(mix_idx)                       # stesso mescolamento per i tre tipi di coppia
        for cp in COPPIE:
            livelli = [[("fatto", ruolo_fatto[s], fatto(pers[s], G[ruolo_fatto[s]])) for s in range(6)],
                       [("regola", r, regola(r, cp, G[r], P)) for r in ruolo_regola]]
            tutti = [x for L in livelli for x in L]
            ordini = {"avanti": tutti, "indietro": [x for L in livelli[::-1] for x in L], "misto": [tutti[i] for i in mix_idx]}
            for o, seq in ordini.items():
                frasi = [x[2] for x in seq]; passaggio = "\n".join([HEADER] + frasi)
                for s in range(6):
                    r = ruolo_fatto[s]; x = pers[s]; stmt = f"{x} is {P}."
                    catena = [i for i, t in enumerate(seq) if t[1] == r]
                    rows.append(dict(id=f"{fam}_{cp}_{o}_{r}", blocco="C", famiglia=fam, coppia=cp, profondita=1, ordine=o, pos_domanda="fine",
                                     forma=r, tipo_regola=TIPO.get((cp, r), r), valida=int(VALIDA[r]), attesa=attesa(r, cp), persona=x, P=P,
                                     posto_fatto=s, passaggio=passaggio, affermazione=stmt, testo_utente=testo_utente(passaggio, stmt),
                                     frasi=json.dumps(frasi), ruolo_frasi=json.dumps([[t[0], t[1]] for t in seq]), k_catena_completa=max(catena) + 1))
    return rows

if __name__ == "__main__":
    rows = build(); out = sys.argv[1] if len(sys.argv) > 1 else "piano_testi_v16.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "testi scritti in", out)

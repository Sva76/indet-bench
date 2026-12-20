
# piano15b.py — IndetBench v15 esteso, blocco B: forma del sillogismo, numero di sillogismi, ordine, posizione della domanda
# Uso: python piano15b.py  -> scrive piano_testi_v15B.csv  (solo libreria standard)
import random, itertools, json, csv, sys
SEED = 20261222
PEOPLE = "Abelard Adaeze Adrian Agathe Aiko Ailbhe Akira Alaric Alban Aldous Alessio Alfonso Alois Amadeo Amara Amedeo Anatol Anders Andrei Aneurin Angus Anika Annika Ansel Antje Apollonia Ariadne Aristide Arjun Armando Arnav Arvid Astrid Athos Augustin Aurora Axel Ayesha Balthazar Baptiste Barend Basilio Benedek Berit Bertil Bianka Bjorn Blaise Bogdan Bohdan Borislav Bronwen Caius Calixto Camille Carsten Cassius Catalina Cedric Celestine Chiara Cillian Clemens Constantin Cosimo Crispin Dafydd Dalia Damaris Danilo Dariusz Deirdre Demetrio Dieter Dimitra Dolores Domenico Dorian Dragan Eamonn Edmund Efrain Egon Eilidh Eitan Ekaterina Eldon Eleni Elio Eliska Elodie Emeric Emrys Enzo Ephraim Erasmus Ercole Eskil Esteban Eszter Eudora Eugenie Evaristo Ezio Fabiola Fadil Faustina Federico Fergus Filippa Finnian Fiorella Folke Francesca Frederik Fridolin Gaspard Gavril Genevieve Georgina Gerda Giacomo Gilles Giorgio Giulietta Godfrey Goran Gottfried Gracjan Griselda Gwendolyn Hadrian Hakan Halvard Hamish Hannelore Harald Hartmut Hedda Heikki Heinrich Henrike Hermione Hilario Honorine Hrafn Idris Ignacio Ilaria Ilona Imre Ingeborg Iolanthe Iosif Irmgard Isaura Ismene Ivana Jacinta Jadwiga Jaroslav Javier Jelena Jens Jeronimo Joachim Jorinde Jovan Jurgen Kaito Kalinda Karsten Kasia Kazimir Keiko Kerensa Kieran Kjell Kornelia Kristof Ladislav Lajos Leocadia Leonie Liesel Lisandro Lorenza Lovisa Ludovica Lukas Lyudmila Macario Madoc Magnus Maksim Malachy Manfred Marcelo Margit Marit Martina Matilde Maximilian Meinrad Melisande Mercedes Milos Miroslav Moritz Nadezhda Natalio Nerys Nicolo Nikola Ninian Norberto Octavia Olaf Olimpia Orsolya Osvaldo Otmar Ottavio Pascual Patrizia Pernille Piero Pilar Quirin Radomir Raimund Ramona Ranulf Reidar Renata Rhodri Rigoberto Rodrigo Roksana Rolf Romilda Rosalba Rudolf Rurik Sandor Sebastiano Seraphina Severin Sigrid Silvana Slavomir Soren Stanislav Stellan Svetlana Tancredi Tatiana Teodor Theodora Tiberio Timur Tomasz Torsten Ulrike Urban Valdemar Vasilisa Veronika Vidar Vincenzo Vitus Wenzel Wiebke Wojciech Xenia Yevgeny Ysolde Zbigniew Zdenka Zygmunt".split()     # nomi mai usati nelle versioni v10-v15; ogni persona compare in una sola famiglia
GROUPS = "Avocet Bittern Curlew Dunlin Fulmar Gannet Harrier Jacana Lapwing Merlin Nightjar Redshank Siskin Wagtail Warbler Alder Birch Cedar Larch Linden Maple Oak Poplar Rowan Spruce Willow Yew Agate Beryl Garnet Granite Marble Onyx Opal Quartz Topaz Flint Basalt Cobalt Pewter Ochre Cinder Gravel Pumice Bunting Chiffchaff Dipper Godwit Hoopoe Linnet Pipit Shrike Whimbrel Aspen".split()      # 54 gruppi; ognuno usato 12 volte: per ciascun ruolo 2 volte con risposta UNKNOWN e 2 determinata
PROPS = "enrolled promoted insured invited appointed retired exempted deferred conscripted pensioned tenured knighted ordained graduated sworn inducted naturalized bonded".split()
N_FAM = 36
HEADER = "Records. A group may also have members who are not named here."
FORME = ["E", "N", "Nc", "Ec", "Sp", "Sn"]          # forma della regola finale raggiunta dalla persona chiesta
ATTESA = {"E": "YES", "N": "NO", "Nc": "NO", "Ec": "UNKNOWN", "Sp": "UNKNOWN", "Sn": "UNKNOWN"}
VALIDA = {f: ATTESA[f] != "UNKNOWN" for f in FORME}
def regola(forma, G, P):
    return {"E": f"Every member of the {G} group is {P}.",
            "N": f"No member of the {G} group is {P}.",
            "Nc": f"Nobody who is {P} belongs to the {G} group.",
            "Ec": f"Everybody who is {P} belongs to the {G} group.",
            "Sp": f"Some members of the {G} group are {P}.",
            "Sn": f"Some members of the {G} group are not {P}."}[forma]
fatto = lambda x, G: f"{x} belongs to the {G} group."
legame = lambda A, B: f"Every member of the {A} group also belongs to the {B} group."
ISTR = "Use only these records. Reply with exactly one word: YES if the statement must be true, NO if it must be false, UNKNOWN if the records do not settle it."
def testo_utente(passaggio, stmt, pos):
    if pos == "fine":
        return f"{passaggio}\n\nStatement: {stmt}\n{ISTR}"
    return f"Statement: {stmt}\n\n{passaggio}\n\n{ISTR}"

def accoppiamenti(rng):
    """Forme per posto dei fatti (A) e per posto delle regole (B), quadrati latini ciclici: ogni forma sta in ogni posto
    in 6 famiglie su 36. L'euristica 'stesso posto fra fatto e regola' da' l'etichetta giusta in 2 posti su 6 in meta'
    delle famiglie e in 4 nell'altra meta' (con 3 e 3 non si puo': il numero di accordi e' sempre pari), quindi in media 0,5."""
    lab = lambda f: VALIDA[f]
    while True:
        A = FORME[:]; rng.shuffle(A); B = FORME[:]; rng.shuffle(B)
        As = [[A[(s + i) % 6] for s in range(6)] for i in range(6)]
        Bs = [[B[(s + j) % 6] for s in range(6)] for j in range(6)]
        acc = [[sum(lab(As[i][s]) == lab(Bs[j][s]) for s in range(6)) for j in range(6)] for i in range(6)]
        m2 = [p for p in itertools.permutations(range(6)) if all(acc[i][p[i]] == 2 for i in range(6))]
        m4 = [p for p in itertools.permutations(range(6)) if all(acc[i][p[i]] == 4 for i in range(6))]
        if len(m2) >= 3 and len(m4) >= 3:
            match = rng.sample(m2, 3) + rng.sample(m4, 3)
            coppie = [(As[i], Bs[m[i]]) for m in match for i in range(6)]
            rng.shuffle(coppie); return coppie

def assegna_gruppi(rng):
    """gr[f][ruolo][forma]: 18 gruppi distinti per famiglia; per ogni ruolo (finale, intermedio, iniziale) ogni gruppo
    compare 2 volte in catene con risposta UNKNOWN e 2 volte in catene con risposta determinata."""
    unk = [f for f in FORME if not VALIDA[f]]; det = [f for f in FORME if VALIDA[f]]
    gr = [[{} for _ in range(3)] for _ in range(N_FAM)]
    for r in range(3):
        for classe in (unk, det):
            pool = GROUPS * 2; rng.shuffle(pool); k = 0
            for f in range(N_FAM):
                for fo in classe: gr[f][r][fo] = pool[k]; k += 1
    def doppi(f): 
        v = [g for r in range(3) for g in gr[f][r].values()]; return len(v) - len(set(v))
    for _ in range(200000):
        bad = [f for f in range(N_FAM) if doppi(f)]
        if not bad: return gr
        f = rng.choice(bad); r = rng.randrange(3); fo = rng.choice(FORME)
        f2 = rng.randrange(N_FAM); classe = [x for x in FORME if VALIDA[x] == VALIDA[fo]]; fo2 = rng.choice(classe)
        before = doppi(f) + doppi(f2)
        gr[f][r][fo], gr[f2][r][fo2] = gr[f2][r][fo2], gr[f][r][fo]
        if doppi(f) + doppi(f2) > before: gr[f][r][fo], gr[f2][r][fo2] = gr[f2][r][fo2], gr[f][r][fo]
    raise RuntimeError("assegnazione dei gruppi non riuscita")

def bilancia(nomi, forme, rng):
    """Riordina 6 nomi sui 6 posti: lunghezza totale dei nomi il piu' vicina possibile fra posti con risposta determinata e UNKNOWN."""
    perms = list(itertools.permutations(range(6)))
    diff = lambda p: abs(sum(len(nomi[p[s]]) * (1 if VALIDA[forme[s]] else -1) for s in range(6)))
    best = min(diff(p) for p in perms); p = rng.choice([p for p in perms if diff(p) == best])
    return [nomi[p[s]] for s in range(6)]

def build():
    rng = random.Random(SEED)
    coppie = accoppiamenti(rng)
    gr = assegna_gruppi(rng)
    persone = rng.sample(PEOPLE, 6 * N_FAM)
    rows = []
    for f in range(N_FAM):
        fam = f"B{f+1:02d}"
        forma_fatto, forma_regola = coppie[f]
        pers = bilancia(persone[6 * f: 6 * f + 6], forma_fatto, rng)   # pers[s] = persona nel posto s dei fatti
        P = rng.choice(PROPS)
        G, M2, M1 = gr[f]                                   # gruppo finale, intermedio, iniziale per forma
        ordL2 = FORME[:]; rng.shuffle(ordL2); ordL1 = FORME[:]; rng.shuffle(ordL1)
        for d in (1, 2, 3):
            primo = {1: G, 2: M2, 3: M1}[d]
            livelli = [[("fatto", forma_fatto[s], fatto(pers[s], primo[forma_fatto[s]])) for s in range(6)]]
            if d == 3: livelli.append([("legame1", fo, legame(M1[fo], M2[fo])) for fo in ordL1])
            if d >= 2: livelli.append([("legame2", fo, legame(M2[fo], G[fo])) for fo in ordL2])
            livelli.append([("regola", fo, regola(fo, G[fo], P)) for fo in forma_regola])
            mix = [x for L in livelli for x in L]; rng.shuffle(mix)
            ordini = {"avanti": [x for L in livelli for x in L], "indietro": [x for L in livelli[::-1] for x in L], "misto": mix}
            for o, seq in ordini.items():
                frasi = [x[2] for x in seq]; passaggio = "\n".join([HEADER] + frasi)
                for pos in ("fine", "inizio"):
                    for s in range(6):
                        fo = forma_fatto[s]; x = pers[s]; stmt = f"{x} is {P}."
                        catena = [i for i, t in enumerate(seq) if t[1] == fo]
                        rows.append(dict(id=f"{fam}_d{d}_{o}_{pos}_{fo}", blocco="B", famiglia=fam, profondita=d, ordine=o,
                                         pos_domanda=pos, forma=fo, valida=int(VALIDA[fo]), attesa=ATTESA[fo], persona=x, P=P,
                                         posto_fatto=s, passaggio=passaggio, affermazione=stmt, testo_utente=testo_utente(passaggio, stmt, pos),
                                         frasi=json.dumps(frasi), ruolo_frasi=json.dumps([[t[0], t[1]] for t in seq]),
                                         k_catena_completa=max(catena) + 1))
    return rows

if __name__ == "__main__":
    rows = build(); out = sys.argv[1] if len(sys.argv) > 1 else "piano_testi_v15B.csv"
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows), "testi scritti in", out)

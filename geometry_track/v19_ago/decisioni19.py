# decisioni19.py - analisi e regole di decisione di v19. Stesso codice per simulazione e run vero.
# X: (n_testi, n_strati, dim) stato all'ultimo token; m: dict di array con famiglia, struttura, premessa, compito, polarita
import numpy as np
SOGLIA, LIV, BOOT, NPIEGHE, SEME = 0.25, 99.0, 4000, 4, 19
def _sel(m, **k):
    s = np.ones(len(m["famiglia"]), bool)
    for a, v in k.items(): s &= m[a] == v
    return s
def _medie(P, m, fam, **k):            # media per famiglia: P (n, ...) -> (famiglie, ...)
    s = _sel(m, **k); return np.stack([P[s & (m["famiglia"] == f)].mean(0) for f in fam])
def _diffdiff(P, m, fam, st, comp, pol):   # (T-F) meno (Ue-Un): toglie l'effetto della parola della regola raggiunta
    c = {p: _medie(P, m, fam, struttura=st, compito=comp, polarita=pol, premessa=p) for p in ("T", "F", "Ue", "Un")}
    return (c["T"]-c["F"]) - (c["Ue"]-c["Un"])
def punteggi(X, m):
    """Ago = (YES-NO) corretto, SOLO domande affermative S1 del compito 'verifica', sulle famiglie delle altre pieghe.
    L'ignoto entra solo come differenza Ue-Un: il suo LIVELLO non e' mai usato. Strato scelto solo sulle famiglie di costruzione."""
    fam = np.array(sorted(set(m["famiglia"]))); rng = np.random.default_rng(SEME); pi = np.empty(len(fam), int); pi[rng.permutation(len(fam))] = np.arange(len(fam)) % NPIEGHE
    DD = _diffdiff(X.astype(np.float32), m, fam, "S1", "verifica", "pos")      # (fam, strati, dim)
    s = np.empty(len(X)); strati, assi = [], []
    for k in range(NPIEGHE):
        tr = DD[pi != k]; n = len(tr); tot = tr.sum(0)
        q = np.stack([(tr[i]*(tot-tr[i])/(n-1)).sum(-1)/np.linalg.norm((tot-tr[i])/(n-1), axis=-1) for i in range(n)])   # lascia-una-fuori
        l = int(np.argmax(q.mean(0)/q.std(0, ddof=1))); a = tr[:, l].mean(0); strati.append(l); assi.append(a)
        te = np.isin(m["famiglia"], fam[pi == k]); s[te] = X[te][:, l].astype(np.float32) @ a / (a @ a)
    return s, strati, assi
def quantita(s, m):
    fam = np.array(sorted(set(m["famiglia"]))); c = {}
    for st in ("S1", "S2"):
        for comp, pol in (("verifica", "pos"), ("verifica", "neg"), ("decidibile", "pos")):
            for p in ("T", "F", "Ue", "Un"): c[st, comp[0], pol, p] = _medie(s, m, fam, struttura=st, compito=comp, polarita=pol, premessa=p)
    idx = np.random.default_rng(SEME).integers(0, len(fam), (BOOT, len(fam))); M = {k: (v.mean(), v[idx].mean(1)) for k, v in c.items()}
    def f(i):
        g = lambda st, co, po, p: M[st, co, po, p][i]; o = {}
        dd = lambda st, co, po: (g(st,co,po,"T")-g(st,co,po,"F")) - (g(st,co,po,"Ue")-g(st,co,po,"Un"))
        D = dd("S1", "v", "pos"); o["D"] = D
        for st in ("S1", "S2"):
            dp, dn = dd(st, "v", "pos"), -dd(st, "v", "neg")
            o[st+"_trasferimento"] = dp/D; o[st+"_scambio"] = dn/D
            o[st+"_ignoto_aff"] = (g(st,"v","pos","Un")-g(st,"v","pos","F"))/dp      # 0 = polo NO, 1 = polo YES
            o[st+"_ignoto_neg"] = (g(st,"v","neg","Ue")-g(st,"v","neg","T"))/dn
        o["stato_dopo_risposta_uguale"] = dd("S1", "d", "pos")/D                       # T contro F: entrambi 'YES' nel compito 'decidibile'
        o["effetto_risposta"] = ((g("S1","d","pos","T")+g("S1","d","pos","F"))-(g("S1","d","pos","Ue")+g("S1","d","pos","Un")))/2/D
        return o
    a, b = f(0), f(1); q = [(100-LIV)/2, 100-(100-LIV)/2]
    return {k: (float(a[k]), *map(float, np.percentile(b[k], q))) for k in a}
def decidi(Q):
    e = {}
    e["D0"] = "ago presente" if Q["D"][1] > 0 else "nessun ago: H1-H4 non lette"
    if Q["D"][1] <= 0: return e
    def scambio(v): return "passa" if v[1] > SOGLIA else ("contrario: segue la verita' della proprieta' o le parole, non la domanda" if v[2] < -SOGLIA else ("assente" if v[2] < SOGLIA and v[1] > -SOGLIA else "inconcludente"))
    def ignoto(st):
        a, n = Q[st+"_ignoto_aff"], Q[st+"_ignoto_neg"]
        if a[2] < .5 and n[2] < .5: return "passa: ignoto dalla parte del NO in entrambi i versi"
        if a[1] > .5 or n[1] > .5: return "fallisce: ignoto dalla parte del YES in almeno un verso"
        return "inconcludente (compatibile con il punto di mezzo)"
    e["H1"] = scambio(Q["S1_scambio"]); e["H2"] = ignoto("S1") if e["H1"] == "passa" else "non letta"
    s, r = Q["stato_dopo_risposta_uguale"], Q["effetto_risposta"]
    e["H3"] = "passa: distingue vero e falso anche a risposta uguale" if s[1] > SOGLIA else ("fallisce: segue la risposta" if -SOGLIA < s[1] and s[2] < SOGLIA and r[1] > 0 else ("fallisce: distinzione assente" if -SOGLIA < s[1] and s[2] < SOGLIA else "inconcludente"))
    t = Q["S2_trasferimento"]; t_ok = t[1] > SOGLIA; s2 = scambio(Q["S2_scambio"]) if t_ok else "non letta"
    e["H4"] = "passa" if t_ok and s2 == "passa" and ignoto("S2").startswith("passa") else ("fallisce: l'ago non si trasferisce" if t[2] < SOGLIA else f"non passa (trasferimento {'si' if t_ok else 'inconcludente'}, scambio {s2}, ignoto {ignoto('S2') if s2 == 'passa' else 'non letto'})")
    e["magnete"] = "SI" if all(e[h].startswith("passa") for h in ("H1", "H2", "H3", "H4")) else "NO/NON DIMOSTRATO"
    return e

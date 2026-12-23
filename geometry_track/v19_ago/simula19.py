# simula19.py - prova delle regole su stati finti con risposta nota. uso: python simula19.py RIPETIZIONI
import csv, json, sys
from collections import Counter
import numpy as np, decisioni19 as d
d.BOOT = 1000
R = list(csv.DictReader(open("piano_v19_principale.csv", encoding="utf8"))); m = {k: np.array([r[k] for r in R]) for k in ("famiglia", "struttura", "premessa", "compito", "polarita")}
T, F, U = m["premessa"] == "T", m["premessa"] == "F", np.char.startswith(m["premessa"], "U"); neg = m["polarita"] == "neg"; dec = m["compito"] == "decidibile"; S2 = m["struttura"] == "S2"
dim = np.where(neg, F, T).astype(float); conf = np.where(neg, T, F).astype(float); risp = np.where(dec, T | F, dim).astype(float); reg = (T | (m["premessa"] == "Ue")).astype(float)
NL, H = 3, 128
SC = {"magnete dimostrato/non dimostrato": dim, "segue la risposta YES": risp, "segue la verita' della proprieta' (ignora 'not')": T.astype(float), "solo parola della regola": reg,
      "ignoto a meta'": dim + .5*U, "ignoto dalla parte del YES": dim + 1.*U, "magnete solo nella struttura S1": np.where(S2, 0, dim), "meta' stato, meta' risposta": .5*dim + .5*risp, "nessun segnale": 0*dim}
FI = np.unique(m["famiglia"], return_inverse=True)[1]; out = {}
for forza in (3.0, 2.0, 1.5):
    for nome, z in SC.items():
        C = {h: Counter() for h in ("D0", "H1", "H2", "H3", "H4", "magnete")}
        for k in range(int(sys.argv[1])):
            g = np.random.default_rng([k, int(forza*10), list(SC).index(nome)]); v = g.normal(size=(NL, H)); v /= np.linalg.norm(v, axis=1, keepdims=True); w = [g.normal(size=(NL, H))/H**.5 for _ in range(4)]
            X = g.normal(size=(len(R), NL, H)) + g.normal(size=(48, NL, H))[FI]
            X += forza*z[:, None, None]*v*np.array([.5, 1, .8])[None, :, None]
            # disturbi sempre presenti: parola della regola, 'not', compito, struttura
            for q, u in zip((reg, neg, dec, S2), w): X += 1.0*q.astype(float)[:, None, None]*u
            s, _, _ = d.punteggi(X, m); e = d.decidi(d.quantita(s, m))
            for h in C: C[h][e.get(h, "non letta").split(":")[0].split(" (")[0]] += 1
        out[f"{nome} | forza {forza}"] = {h: dict(c) for h, c in C.items()}; print(nome, forza, {h: dict(c) for h, c in C.items()}, flush=True)
json.dump(out, open("simulazione19_risultati.json", "w"), indent=1, ensure_ascii=False)

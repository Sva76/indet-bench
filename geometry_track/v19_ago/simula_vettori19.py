# simula_vettori19.py - casi finti con risposta nota per vettori19.py. uso: python simula_vettori19.py RIPETIZIONI
import csv, json, sys
from collections import Counter
import numpy as np, vettori19 as v
v.BOOT_V = 500
R = list(csv.DictReader(open("piano_v19_principale.csv", encoding="utf8"))); m = {k: np.array([r[k] for r in R]) for k in ("famiglia", "struttura", "premessa", "compito", "polarita")}
T, F = m["premessa"] == "T", m["premessa"] == "F"; neg = m["polarita"] == "neg"; ver = m["compito"] == "verifica"; H = 128; FI = np.unique(m["famiglia"], return_inverse=True)[1]
dim = np.where(neg, F, T)*1.; prop = T*1.; out = {}
for forza in (3., 1.5):
    C = {k: Counter() for k in ("capisce il not", "ignora il not", "due direzioni", "si gira lungo gli strati: primo", "si gira lungo gli strati: ultimo", "nessun segnale")}
    for k in range(int(sys.argv[1])):
        g = np.random.default_rng([k, int(forza*10)]); a, b, u, w = np.linalg.qr(g.normal(size=(H, 4)))[0].T
        S = [dim[:, None]*a, prop[:, None]*a, np.where(neg, 0, T)[:, None]*a + np.where(neg, F, 0)[:, None]*b, prop[:, None]*a, dim[:, None]*a, 0*dim[:, None]*a]
        X = np.stack([forza*s for s in S], 1) + g.normal(size=(len(R), 6, H)) + g.normal(size=(48, 6, H))[FI] + 3*neg[:, None, None]*u + 1*(T | (m["premessa"] == "Ue"))[:, None, None]*w
        for n, x in zip(C, v.leggi(v.vettori(X, m))): C[n][x] += 1
    out[f"forza {forza}"] = {n: dict(c) for n, c in C.items()}; print(forza, json.dumps(out[f"forza {forza}"], ensure_ascii=False, indent=0))
json.dump(out, open("simulazione_vettori19_risultati.json", "w"), indent=1, ensure_ascii=False)

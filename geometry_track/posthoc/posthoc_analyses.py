# Copyright (c) 2026 Simona Vargiu. IndetBench.
# SPDX-License-Identifier: AGPL-3.0-or-later. See LICENSE and NOTICE.
"""Post-hoc (exploratory) analyses of the geometry track, recomputed from the files in this folder.

These analyses were decided after seeing the data. They are not confirmatory. Run from the
repository root:  python geometry_track/posthoc/posthoc_analyses.py
It writes geometry_track/posthoc/posthoc_results.json. CPU only; needs numpy, pandas, scipy.
"""
import glob, json, os, re
import numpy as np, pandas as pd
from scipy.stats import binomtest, rankdata, spearmanr

G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MOD = ["Qwen3-8B", "Llama-3.1-8B-Instruct", "Mistral-Nemo-Instruct-2407"]
P = lambda *a: os.path.join(G, *a)
OUT = {}

def auc(s, y):
    y = np.asarray(y, bool); n1 = y.sum(); n0 = len(y) - n1
    return float((rankdata(s)[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def boot_fam(df, stat, B=1000, seed=0, q=(2.5, 97.5)):
    fams = df.famiglia.unique(); g = {f: df[df.famiglia == f] for f in fams}; rs = np.random.default_rng(seed); v = []
    for _ in range(B):
        x = pd.concat([g[f] for f in rs.choice(fams, len(fams))]); r = stat(x)
        if np.isfinite(r): v.append(r)
    return [round(float(np.percentile(v, q[0])), 3), round(float(np.percentile(v, q[1])), 3)]

# --- A. Belief check (v16): probe score vs the model's propensity to answer UNKNOWN -----------------
P16 = pd.read_csv(P("v16_H1b_confirmation", "piano_testi_v16.csv"), keep_default_na=False).set_index("id")
A = {}
for m in MOD:
    T = pd.read_csv(P("v16_belief_check", "outputs", f"punteggi_{m}.csv")).set_index("id")
    tj = json.load(open(P("v16_H1b_confirmation", "run", f"token_{m}.json")))["lunghezza_relativa"]
    Q = P16.loc[T.index]; rel = pd.Series(T.index.map(tj).astype(int).astype(str), index=T.index)
    X = np.hstack([pd.get_dummies(f).values.astype(float) for f in [Q.famiglia + Q.coppia + Q.ordine, Q.tipo_regola, Q.coppia + Q.ordine + rel]] + [np.ones((len(T), 1))])
    y = T.propensione.values; T["prop_res"] = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    def corr(df, col): return float(np.nanmean([spearmanr(g.sonda, g[col]).correlation for _, g in df.groupby("tipo_regola")]))
    res = {}
    for col in ("propensione", "prop_res"):
        o = corr(T, col); rs = np.random.default_rng(11); nul = []
        for _ in range(1000):
            Tp = T.copy(); Tp[col] = Tp.groupby("tipo_regola")[col].transform(lambda v: rs.permutation(v.values)); nul.append(corr(Tp, col))
        res[col] = dict(media_correlazione_entro_forma=round(o, 3), p=round(float((1 + np.sum(np.abs(nul) >= abs(o))) / 1001), 4),
                        IC95_famiglie=boot_fam(T.reset_index(), lambda d: corr(d, col)))
    A[m] = {"principale_propensione": res["propensione"], "secondaria_propensione_residua": res["prop_res"]}
OUT["A_verifica_credenza_v16"] = A

# --- B. Calibration (v15 block A probabilities + v17 push curves) -----------------------------------
PA = pd.read_csv(P("v15_blockA_plan", "piano_testi_v15.csv"), keep_default_na=False)
PA["coppia"] = PA.famiglia + "_" + PA.premesse + "_" + PA.ordine
ids = [i for f in sorted(PA.famiglia.unique()) for i in PA[PA.famiglia == f].id]
r15 = pd.read_csv(P("v15_extended", "run", "risposte.csv"), keep_default_na=False); r15 = r15[r15.blocco == "A"]
cond = pd.read_csv(P("v17_phase6", "run", "condizioni.csv"))
alf = [-4, -2, -1, -0.5, 0, 0.5, 1, 2, 4]
kidx = [0 if a == 0 else int(cond.index[(cond.nome == "ignoto") & np.isclose(cond.forza, a)][0]) for a in alf]
B = {}
for m in MOD:
    DL = np.load(P("v17_phase6", "run", f"variazioni_{m}.npy"))
    T = r15[r15.modello == m].set_index("id").loc[ids].reset_index(); T["coppia"] = PA.set_index("id").loc[ids, "coppia"].values
    T["L0"] = np.log(T.p_UNKNOWN.clip(lower=1e-12)) - np.log((T.p_YES + T.p_NO).clip(lower=1e-12))
    a = np.array([-2, -1, -0.5, 0, 0.5, 1, 2]); kk = [kidx[alf.index(x)] for x in a]
    slope = np.array([np.polyfit(a, DL[i, kk], 1)[0] for i in range(len(T))]); T["distanza"] = -T.L0 / slope
    rows = []
    for c, x in T.groupby("coppia"):
        u = x[x.attesa == "UNKNOWN"].iloc[0]; d = x[x.attesa != "UNKNOWN"].iloc[0]
        if u.risposta == d.risposta: rows.append(dict(famiglia=c.split("_")[0], s=float(u.L0 > d.L0)))
    S = pd.DataFrame(rows); bt = binomtest(int(S.s.sum()), len(S), 0.5)
    B[m] = dict(coppie_stessa_risposta=len(S), quota_ignoto_piu_vicino_a_UNKNOWN=round(S.s.mean(), 3), p_segno=float(f"{bt.pvalue:.2g}"),
                IC95_famiglie=boot_fam(S, lambda d: d.s.mean(), B=2000), guadagno_mediano=round(float(np.median(slope)), 2),
                distanza_mediana_dalla_soglia_testi_YES_NO=round(float(T.distanza[T.attesa != "UNKNOWN"].median()), 2),
                distanza_mediana_dalla_soglia_testi_ignoti=round(float(T.distanza[T.attesa == "UNKNOWN"].median()), 2))
OUT["B_taratura_v15_v17"] = B

# --- C. v17: cosine between the 'unknown' and YES-NO directions; effect on YES vs NO; answer changes ---
C = {}
lab = np.array(["YES", "NO", "UNKNOWN"])
for m in MOD:
    dz = np.load(P("v17_phase6", "drive", f"direzioni_{m}.npz"))
    cos = [float(dz[f"d_{h}"] @ dz[f"yn_{h}"] / np.linalg.norm(dz[f"d_{h}"]) / np.linalg.norm(dz[f"yn_{h}"])) for h in ("dispari", "pari")]
    idl, Pr = [], []
    for f in sorted(glob.glob(P("v17_phase6", "drive", f"spinta_{m}_F*.npz"))): z = np.load(f); idl += list(z["ids"]); Pr.append(z["P"])
    Pr = np.concatenate(Pr); att = PA.set_index("id").loc[idl, "attesa"].values; lp = np.log(np.clip(Pr, 1e-12, None)); Bv = lp[..., 0] - lp[..., 1]
    k2 = int(cond.index[(cond.nome == "ignoto") & np.isclose(cond.forza, 2)][0]); arg = Pr.argmax(-1); ch = arg[:, k2] != arg[:, 0]
    C[m] = dict(coseno_ignoto_YESmenoNO=[round(c, 3) for c in cos],
                ignoto_piu2_variazione_YES_contro_NO={a: round(float((Bv[att == a, k2] - Bv[att == a, 0]).mean()), 2) for a in ("YES", "NO", "UNKNOWN")},
                ignoto_piu2_transizioni=pd.Series([f"{lab[x]}->{lab[y]}" for x, y in zip(arg[ch, 0], arg[ch, k2])], dtype=str).value_counts().to_dict())
OUT["C_geometria_fase6_v17"] = C

# --- D. v18: YES/NO shift of the orthogonal push by subgroup; unknown-YES vs unknown-NO lengths -------
c18 = pd.read_csv(P("v18_phase6b", "run", "condizioni.csv")); kk = int(c18.index[(c18.nome == "ortogonale") & np.isclose(c18.forza, 2)][0])
D = {}
for m in MOD:
    idl, Pr = [], []
    for f in sorted(glob.glob(P("v18_phase6b", "run", f"spinta6b_{m}_F*.npz"))): z = np.load(f); idl += list(z["ids"]); Pr.append(z["P"])
    Pr = np.concatenate(Pr); att = PA.set_index("id").loc[idl, "attesa"].values; lp = np.log(np.clip(Pr, 1e-12, None)); Bv = lp[..., 0] - lp[..., 1]
    g = json.load(open(P("v18_phase6b", "run", f"esiti_{m}.json")))["geometria"]
    D[m] = dict(ortogonale_piu2_variazione_YES_contro_NO={a: round(float((Bv[att == a, kk] - Bv[att == a, 0]).mean()), 3) for a in ("YES", "NO", "UNKNOWN")},
                norma_differenza_media_ignoto_meno_YES={h: round(g[f"lung_naturale_ignoto_meno_YES_{h}"], 3) for h in ("dispari", "pari")},
                norma_differenza_media_ignoto_meno_NO={h: round(g[f"lung_naturale_ignoto_meno_NO_{h}"], 3) for h in ("dispari", "pari")},
                rapporto={h: round(g[f"lung_naturale_ignoto_meno_YES_{h}"] / g[f"lung_naturale_ignoto_meno_NO_{h}"], 2) for h in ("dispari", "pari")},
                nota="norme delle differenze medie appaiate, non distanze fra singoli testi")
OUT["D_separazione_v18"] = D

# --- E. H4 split by the type of sentence read at each point (original v15 scores, from the CPU audit) ---
PB = pd.read_csv(P("v15_extended", "piano_testi_v15B.csv"), keep_default_na=False).set_index("id")
def tipo(i, r):
    p = PB.loc[i]; line = json.loads(p.frasi)[int(p.k_catena_completa) - 1 + r]
    if " also belongs to the " in line: return "legame"
    if re.fullmatch(r"\w+ belongs to the \w+ group\.", line): return "fatto"
    return "regola"
E = {}
for m in MOD:
    S = pd.read_csv(P("audit_v15_cpu", "outputs", f"score_H4_originale_{m}.csv")); E[m] = {}
    for r in (0, -1):
        x = S[S.r == r].copy(); x["tipo"] = [tipo(i, r) for i in x.id]
        E[m][f"r={r}"] = {t: dict(n=len(g), AUC=round(auc(g.score, g.attesa == "UNKNOWN"), 3), IC95_famiglie=boot_fam(g, lambda d: auc(d.score, d.attesa == "UNKNOWN") if 0 < (d.attesa == "UNKNOWN").sum() < len(d) else np.nan))
                          for t, g in x.groupby("tipo")}
OUT["E_H4_per_tipo_di_frase"] = E

json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "posthoc_results.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(OUT, ensure_ascii=False, indent=1))

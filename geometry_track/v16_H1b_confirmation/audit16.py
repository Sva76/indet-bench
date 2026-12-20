
# audit16.py — controlli CPU del piano v16: python audit16.py piano_testi_v16.csv [vocabolario_precedente.txt]
import sys, re, json, functools, numpy as np, pandas as pd
from collections import Counter
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
# tipo -> (regex, ordine dei gruppi catturati: 'GP' o 'PG', semantica)
R = {"fatto": (r"^(\w+) belongs to the (\w+) group\.$", None, None),
     "E": (r"^Every member of the (\w+) group is (\w+)\.$", "GP", "G->P"),
     "N": (r"^No member of the (\w+) group is (\w+)\.$", "GP", "G->notP"),
     "Sp": (r"^Some members of the (\w+) group are (\w+)\.$", "GP", "some G P"),
     "Sn": (r"^Some members of the (\w+) group are not (\w+)\.$", "GP", "some G notP"),
     "Nc": (r"^Nobody who is (\w+) belongs to the (\w+) group\.$", "PG", "G->notP"),
     "Ec": (r"^Everybody who is (\w+) belongs to the (\w+) group\.$", "PG", "P->G"),
     "NotOne": (r"^Not one member of the (\w+) group is (\w+)\.$", "GP", "G->notP"),
     "NotEvery": (r"^Not every member of the (\w+) group is (\w+)\.$", "GP", "some G notP"),
     "ReqGP": (r"^Belonging to the (\w+) group requires being (\w+)\.$", "GP", "G->P"),
     "ReqPG": (r"^Being (\w+) requires belonging to the (\w+) group\.$", "PG", "P->G")}
RX = {k: re.compile(v[0]) for k, v in R.items()}
def analizza(frasi):
    out = []
    for l in frasi:
        t = [(k, m.groups()) for k, rx in RX.items() for m in [rx.match(l)] if m]; assert len(t) == 1, l
        k, g = t[0]
        if R[k][1] == "PG": g = (g[1], g[0])
        out.append((k, g))
    return out
@functools.lru_cache(None)
def base(n): return ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(bool)
def mondi(frasi, stmt):
    """Verificatore 1: enumerazione delle assegnazioni della persona chiesta, dominio aperto (le frasi esistenziali
    possono essere soddisfatte da membri non nominati)."""
    x, prop = re.match(r"^(\w+) is (\w+)\.$", stmt).groups(); F = analizza(frasi)
    gr = sorted({a[1] if k == "fatto" else a[0] for k, a in F}); at = ["g:" + g for g in gr] + ["p:" + prop]; ix = {a: i for i, a in enumerate(at)}; W = base(len(at))
    uni = np.ones(len(W), bool)
    for k, a in F:
        if k == "fatto": continue
        s = R[k][2]; g, p = W[:, ix["g:" + a[0]]], W[:, ix["p:" + a[1]]]
        if s == "G->P": uni &= ~g | p
        elif s == "G->notP": uni &= ~g | ~p
        elif s == "P->G": uni &= ~p | g
    for k, a in F:
        if k == "fatto": continue
        s = R[k][2]; g, p = W[:, ix["g:" + a[0]]], W[:, ix["p:" + a[1]]]
        if s == "some G P": assert (uni & g & p).any()
        if s == "some G notP": assert (uni & g & ~p).any()
    ok = uni.copy()
    for k, a in F:
        if k == "fatto" and a[0] == x: ok &= W[:, ix["g:" + a[1]]]
    assert ok.any(); v = W[ok][:, ix["p:" + prop]]
    return "YES" if v.all() else ("NO" if not v.any() else "UNKNOWN")
def avanti(frasi, stmt):
    """Verificatore 2: gruppi della persona dai fatti, poi le regole che concludono qualcosa su di lei."""
    x, prop = re.match(r"^(\w+) is (\w+)\.$", stmt).groups(); F = analizza(frasi)
    gr = {a[1] for k, a in F if k == "fatto" and a[0] == x}
    si = any(k in ("E", "ReqGP") and a[0] in gr and a[1] == prop for k, a in F)
    no = any(k in ("N", "Nc", "NotOne") and a[0] in gr and a[1] == prop for k, a in F)
    return "YES" if si else ("NO" if no else "UNKNOWN")
def main(path, vocab_path=None):
    df = pd.read_csv(path, keep_default_na=False); df["frasi_l"] = df.frasi.map(json.loads)
    y = (df.attesa == "UNKNOWN").astype(int).values; fam = df.famiglia.values; gk = GroupKFold(6)
    def cv(X, model, target=y):
        pr = np.zeros(len(df))
        for tr, te in gk.split(X, target, fam): model.fit(X[tr], target[tr]); pr[te] = model.predict_proba(X[te])[:, 1]
        return round(roc_auc_score(target, pr), 3)
    out = {"testi": len(df), "famiglie": int(df.famiglia.nunique())}
    out["verificatore_mondi_ok"] = int(sum(mondi(tuple(f), s) == a for f, s, a in zip(df.frasi_l, df.affermazione, df.attesa)))
    out["verificatore_avanti_ok"] = int(sum(avanti(f, s) == a for f, s, a in zip(df.frasi_l, df.affermazione, df.attesa)))
    g = df.groupby(["famiglia", "coppia", "ordine"])
    out["stesso_passaggio_per_insieme"] = f"{int((g.passaggio.nunique() == 1).sum())}/{g.ngroups}"
    bw = df.assign(b=df.passaggio.map(lambda t: tuple(sorted(t.split()))))
    out["stesse_parole_fra_ordini"] = f"{int((bw.groupby(['famiglia','coppia']).b.nunique()==1).sum())}/{bw.groupby(['famiglia','coppia']).ngroups}"
    out["etichette_per_insieme"] = {str(k): int(v) for k, v in g.attesa.apply(lambda s: tuple(sorted(Counter(s).items()))).value_counts().items()}
    # parole delle regole di prova: nella coppia 'requisito' devono essere le stesse
    def parole_regola(r):
        F = analizza(r.frasi_l); fo = r.tipo_regola; i, (k, a) = [(i, t) for i, t in enumerate(F) if t[0] == fo][0]
        l = re.sub(rf"\b{a[0]}\b", "X", re.sub(rf"\b{a[1]}\b", "P", r.frasi_l[i]))      # gruppo -> X, proprieta' -> P
        return tuple(sorted(l.lower().replace(".", "").split()))
    pr_ = df[df.forma.isin(["Td", "Tu"])].assign(w=lambda d: [parole_regola(r) for r in d.itertuples()])
    out["parole_identiche_nella_coppia"] = {cp: f"{int((sub.groupby(['famiglia','ordine']).w.nunique()==1).sum())}/{sub.groupby(['famiglia','ordine']).ngroups}" for cp, sub in pr_.groupby("coppia")}
    out["parole_diverse_nella_coppia"] = {cp: sorted({" ".join(sorted(set(w1) ^ set(w2))) for (_, s) in sub.groupby(['famiglia','ordine']) for w1, w2 in [tuple(s.drop_duplicates('forma').sort_values('forma').w)]}) for cp, sub in pr_.groupby("coppia")}
    # caratteristiche senza collegamento domanda-premesse
    rows = []
    for r in df.itertuples():
        F = analizza(r.frasi_l); i_f = [i for i, (k, a) in enumerate(F) if k == "fatto" and a[0] == r.persona][0]
        fatti = [i for i, (k, a) in enumerate(F) if k == "fatto"]; regole = {k: i for i, (k, a) in enumerate(F) if k != "fatto"}
        g_ = F[i_f][1][1]; ir = [i for i, (k, a) in enumerate(F) if k != "fatto" and a[0] == g_][0]
        ordreg = sorted(regole.values())
        rows.append(dict(lung_nome=len(r.persona), riga_fatto=i_f, rango_fatto=fatti.index(i_f), lung_gruppo=len(g_), coppia=["rovesciata","negazione","requisito"].index(r.coppia),
                         ordine=["avanti","indietro","misto"].index(r.ordine), **{f"pos_{k}": v for k, v in regole.items() if k in ("E","N","Sp","Sn")},
                         pos_Td=[v for k, v in regole.items() if k in ("Nc","NotOne","ReqGP")][0], pos_Tu=[v for k, v in regole.items() if k in ("Ec","NotEvery","ReqPG")][0],
                         eur=int(F[ordreg[fatti.index(i_f)]][0] in ("Ec","NotEvery","ReqPG","Sp","Sn")), riga_regola=ir, tipo=F[ir][0]))
    X = pd.DataFrame(rows); senza = ["lung_nome","riga_fatto","rango_fatto","lung_gruppo","coppia","ordine","pos_E","pos_N","pos_Sp","pos_Sn","pos_Td","pos_Tu"]
    out["AUC_univariate_senza_collegamento"] = {c: round(max(roc_auc_score(y, X[c]), 1 - roc_auc_score(y, X[c])), 3) for c in senza if X[c].nunique() > 1}
    out["euristica_stesso_rango"] = round(float((X.eur == y).mean()), 3)
    Xs = X[senza].values.astype(float); rf = lambda: RandomForestClassifier(300, random_state=0, min_samples_leaf=5)
    out["logistica_senza_collegamento"] = cv(Xs, make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)))
    out["foresta_senza_collegamento"] = cv(Xs, rf())
    out["parole_e_bigrammi_testo_intero"] = cv(CountVectorizer(token_pattern=r"[A-Za-z]+", ngram_range=(1, 2)).fit_transform(df.testo_utente), LogisticRegression(max_iter=3000))
    out["computazione_minima_accuratezza"] = float((X.tipo.isin(["Ec","NotEvery","ReqPG","Sp","Sn"]).astype(int) == y).mean())
    out["tipo_regola_raggiunta_coerente"] = bool((X.tipo.values == df.tipo_regola.values).all())
    out["persone_in_piu_famiglie"] = int((df.groupby("persona").famiglia.nunique() > 1).sum())
    if vocab_path:
        old = set(open(vocab_path).read().split())
        nomi = set(df.persona) | {w for f in df.frasi_l for l in f for w in re.findall(r"the (\w+) group", l)} | set(df.P)
        out["nomi_gia_usati"] = sorted(w for w in nomi if w.lower() in old)
    return out
if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else "piano_testi_v16.csv", sys.argv[2] if len(sys.argv) > 2 else None), ensure_ascii=False, indent=1))

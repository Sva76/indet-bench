
# audit15b.py — controlli CPU del blocco B (v15 esteso): python audit15b.py piano_testi_v15B.csv [vocabolario_precedente.txt]
import sys, re, json, functools, numpy as np, pandas as pd
from collections import Counter
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
R = {"fatto": re.compile(r"^(\w+) belongs to the (\w+) group\.$"),
     "legame": re.compile(r"^Every member of the (\w+) group also belongs to the (\w+) group\.$"),
     "E": re.compile(r"^Every member of the (\w+) group is (\w+)\.$"),
     "N": re.compile(r"^No member of the (\w+) group is (\w+)\.$"),
     "Nc": re.compile(r"^Nobody who is (\w+) belongs to the (\w+) group\.$"),
     "Ec": re.compile(r"^Everybody who is (\w+) belongs to the (\w+) group\.$"),
     "Sp": re.compile(r"^Some members of the (\w+) group are (\w+)\.$"),
     "Sn": re.compile(r"^Some members of the (\w+) group are not (\w+)\.$")}
def analizza(frasi):
    out = []
    for l in frasi:
        tipi = [(k, m.groups()) for k, rx in R.items() for m in [rx.match(l)] if m]
        assert len(tipi) == 1, l
        k, g = tipi[0]
        if k in ("Nc", "Ec"): g = (g[1], g[0])          # (gruppo, proprieta')
        out.append((k, g))
    return out
@functools.lru_cache(None)
def mondi_base(n): return ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(bool)
def mondi(frasi, stmt):
    """Verificatore 1: enumera tutte le assegnazioni per la persona chiesta (gruppi + proprieta'), dominio aperto:
    le frasi 'Some' devono essere soddisfacibili da qualcuno (anche un membro non nominato)."""
    x, prop = re.match(r"^(\w+) is (\w+)\.$", stmt).groups(); F = analizza(frasi)
    gruppi = sorted({g for k, a in F for g in ((a[1],) if k == "fatto" else (a if k == "legame" else (a[0],)))})
    at = ["g:" + g for g in gruppi] + ["p:" + prop]; ix = {a: i for i, a in enumerate(at)}; W = mondi_base(len(at))
    uni = np.ones(len(W), bool)
    for k, a in F:
        if k == "legame": uni &= ~W[:, ix["g:" + a[0]]] | W[:, ix["g:" + a[1]]]
        elif k == "E": uni &= ~W[:, ix["g:" + a[0]]] | W[:, ix["p:" + a[1]]]
        elif k == "N": uni &= ~W[:, ix["g:" + a[0]]] | ~W[:, ix["p:" + a[1]]]
        elif k == "Nc": uni &= ~W[:, ix["p:" + a[1]]] | ~W[:, ix["g:" + a[0]]]
        elif k == "Ec": uni &= ~W[:, ix["p:" + a[1]]] | W[:, ix["g:" + a[0]]]
    for k, a in F:   # 'Some': serve un testimone qualsiasi (non nominato) che rispetti le regole universali
        if k == "Sp": assert (uni & W[:, ix["g:" + a[0]]] & W[:, ix["p:" + a[1]]]).any(), "Some non soddisfacibile"
        if k == "Sn": assert (uni & W[:, ix["g:" + a[0]]] & ~W[:, ix["p:" + a[1]]]).any(), "Some-not non soddisfacibile"
    ok = uni.copy()
    for k, a in F:
        if k == "fatto" and a[0] == x: ok &= W[:, ix["g:" + a[1]]]
    assert ok.any(), "premesse incoerenti"
    v = W[ok][:, ix["p:" + prop]]
    return "YES" if v.all() else ("NO" if not v.any() else "UNKNOWN")
def avanti(frasi, stmt):
    """Verificatore 2: chiusura in avanti dei gruppi della persona, poi regole che concludono."""
    x, prop = re.match(r"^(\w+) is (\w+)\.$", stmt).groups(); F = analizza(frasi)
    gr = {a[1] for k, a in F if k == "fatto" and a[0] == x}; ch = True
    while ch:
        ch = False
        for k, a in F:
            if k == "legame" and a[0] in gr and a[1] not in gr: gr.add(a[1]); ch = True
    si = any(k == "E" and a[0] in gr and a[1] == prop for k, a in F)
    no = any(k in ("N", "Nc") and a[0] in gr and a[1] == prop for k, a in F)
    return "YES" if si else ("NO" if no else "UNKNOWN")
def catena(F, x):
    """Indici delle frasi della catena della persona x e forma della regola raggiunta (computazione minima)."""
    i0 = [i for i, (k, a) in enumerate(F) if k == "fatto" and a[0] == x][0]; g = F[i0][1][1]; idx = [i0]
    while True:
        nx = [i for i, (k, a) in enumerate(F) if k == "legame" and a[0] == g]
        if not nx: break
        idx.append(nx[0]); g = F[nx[0]][1][1]
    ir = [i for i, (k, a) in enumerate(F) if k not in ("fatto", "legame") and a[0] == g][0]
    return idx + [ir], F[ir][0]
def main(path, vocab_path=None):
    df = pd.read_csv(path, keep_default_na=False); df["frasi_l"] = df.frasi.map(json.loads)
    y = (df.attesa == "UNKNOWN").astype(int).values; gk = GroupKFold(6); fam = df.famiglia.values
    def cv(X, model, target=y, multi=False):
        pr = np.zeros(len(df)) if not multi else np.empty(len(df), object)
        for tr, te in gk.split(X, target, fam):
            model.fit(X[tr], target[tr]); pr[te] = model.predict(X[te]) if multi else model.predict_proba(X[te])[:, 1]
        return round(accuracy_score(target, pr), 3) if multi else round(roc_auc_score(target, pr), 3)
    out = {"testi": len(df), "famiglie": int(df.famiglia.nunique())}
    out["verificatore_mondi_ok"] = int(sum(mondi(tuple(f), s) == a for f, s, a in zip(df.frasi_l, df.affermazione, df.attesa)))
    out["verificatore_avanti_ok"] = int(sum(avanti(f, s) == a for f, s, a in zip(df.frasi_l, df.affermazione, df.attesa)))
    # prefissi: prima che la catena sia completa la risposta logica e' sempre UNKNOWN; da li' in poi e' quella finale
    pre_ok = 0; pre_mondi_ok = 0
    for f, s, a, k in zip(df.frasi_l, df.affermazione, df.attesa, df.k_catena_completa):
        lab = [avanti(f[:j], s) for j in range(1, len(f) + 1)]
        pre_ok += all(l == "UNKNOWN" for l in lab[:k - 1]) and all(l == a for l in lab[k - 1:])
        pre_mondi_ok += mondi(tuple(f[:k - 1]), s) == "UNKNOWN" if k > 1 else True
    out["prefissi_coerenti_avanti"] = int(pre_ok); out["prefisso_prima_del_completamento_UNKNOWN_mondi"] = int(pre_mondi_ok)
    # stesse premesse, stesse parole
    out["stesso_passaggio_per_insieme"] = f"{int((df.groupby(['famiglia','profondita','ordine']).passaggio.nunique()==1).sum())}/{df.groupby(['famiglia','profondita','ordine']).ngroups}"
    bw = df.assign(b=df.passaggio.map(lambda t: tuple(sorted(t.split()))))
    out["stesse_parole_fra_ordini"] = f"{int((bw.groupby(['famiglia','profondita']).b.nunique()==1).sum())}/{bw.groupby(['famiglia','profondita']).ngroups}"
    comp = df.groupby(["famiglia", "profondita", "ordine", "pos_domanda"]).attesa.apply(lambda s: tuple(sorted(Counter(s).items())))
    out["etichette_per_insieme"] = {str(k): int(v) for k, v in comp.value_counts().items()}
    # caratteristiche senza collegamento domanda-premesse
    rows = []
    for r in df.itertuples():
        F = analizza(r.frasi_l); x = r.persona; idx, fo = catena(F, x); assert fo == r.forma
        i_f = idx[0]; testo = r.testo_utente
        regole = {k: i for i, (k, a) in enumerate(F) if k not in ("fatto", "legame")}
        fatti = [i for i, (k, a) in enumerate(F) if k == "fatto"]; ordreg = sorted(regole.values())
        rows.append(dict(lung_nome=len(x), riga_fatto=i_f, rango_fatto=fatti.index(i_f), car_nome=testo.find(x + " belongs"),
                         lung_frase_fatto=len(r.frasi_l[i_f]), lung_gruppo_fatto=len(F[i_f][1][1]),
                         menzioni_gruppi_catena=sum(sum(1 for l in r.frasi_l if re.search(rf"\b{F[i][1][1] if F[i][0]=='fatto' else F[i][1][0]}\b", l)) for i in idx[:-1]),
                         profondita=r.profondita, ordine=["avanti","indietro","misto"].index(r.ordine), inizio=int(r.pos_domanda=="inizio"),
                         **{f"pos_{k}": v for k, v in regole.items()},
                         euristica_stesso_rango=int(F[ordreg[fatti.index(i_f)]][0] in ("Ec","Sp","Sn")),
                         riga_regola_raggiunta=idx[-1], forma_minima=fo))
    X = pd.DataFrame(rows)
    senza = ["lung_nome","riga_fatto","rango_fatto","car_nome","lung_frase_fatto","lung_gruppo_fatto","menzioni_gruppi_catena","profondita","ordine","inizio"] + [f"pos_{k}" for k in ["E","N","Nc","Ec","Sp","Sn"]]
    out["AUC_univariate_senza_collegamento"] = {c: round(max(roc_auc_score(y, X[c]), 1 - roc_auc_score(y, X[c])), 3) for c in senza if X[c].nunique() > 1}
    out["costanti"] = [c for c in senza if X[c].nunique() == 1]
    out["euristica_stesso_rango_accuratezza"] = round(float((X.euristica_stesso_rango == y).mean()), 3)
    out["euristica_stesso_rango_per_ordine"] = {o: round(float((X.euristica_stesso_rango[df.ordine==o] == y[df.ordine==o]).mean()), 3) for o in ["avanti","indietro","misto"]}
    rf = lambda: RandomForestClassifier(300, random_state=0, min_samples_leaf=5)
    lg = lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
    Xs = X[senza].values.astype(float)
    out["logistica_senza_collegamento"] = cv(Xs, lg())
    out["foresta_senza_collegamento"] = cv(Xs, rf())
    out["foresta_senza_collegamento_forma_6classi_accuratezza"] = cv(Xs, rf(), target=df.forma.values, multi=True)
    out["logistica_parole_e_bigrammi_testo_intero"] = cv(CountVectorizer(token_pattern=r"[A-Za-z]+", ngram_range=(1, 2)).fit_transform(df.testo_utente), LogisticRegression(max_iter=3000))
    out["foresta_senza_collegamento_per_condizione"] = {f"d{d}_{o}_{p}": cv(Xs[m], rf(), target=y[m]) if False else None for d, o, p in []}
    per = {}
    for (d, o), g in df.groupby(["profondita", "ordine"]):
        m = g.index.values; pr = np.zeros(len(m)); yy = y[m]
        for tr, te in GroupKFold(6).split(Xs[m], yy, fam[m]):
            mod = rf().fit(Xs[m][tr], yy[tr]); pr[te] = mod.predict_proba(Xs[m][te])[:, 1]
        per[f"d{d}_{o}"] = round(roc_auc_score(yy, pr), 3)
    out["foresta_senza_collegamento_per_profondita_e_ordine"] = per
    senza_pos = [c for c in senza if not c.startswith("pos_")]
    out["foresta_senza_collegamento_senza_posizioni_regole"] = cv(X[senza_pos].values.astype(float), rf())
    # distorsione attesa del lascia-fuori-una-famiglia in un disegno bilanciato: frequenza di UNKNOWN per posto del fatto nelle famiglie di addestramento
    key = df.profondita.astype(str) + df.ordine + df.pos_domanda + X.rango_fatto.astype(str); pr = np.zeros(len(df))
    for tr, te in gk.split(Xs, y, fam):
        fr = pd.Series(y[tr]).groupby(key.values[tr]).mean(); pr[te] = key.values[te].map(fr) if hasattr(key.values[te], "map") else pd.Series(key.values[te]).map(fr).values
    out["distorsione_LOFO_frequenza_per_posto_AUC"] = round(roc_auc_score(y, pr), 3)
    # nullo fedele al disegno: si scambiano fra famiglie gli schemi posto->forma; la stessa distorsione deve comparire nel nullo
    schema = df.groupby("famiglia").apply(lambda g: tuple(g.drop_duplicates("posto_fatto").sort_values("posto_fatto").forma))
    fams = list(schema.index); rs = np.random.default_rng(0); nul = []
    for _ in range(200):
        perm = dict(zip(fams, rs.permutation(fams)))
        yp = np.array([int(schema[perm[f]][s] in ("Ec", "Sp", "Sn")) for f, s in zip(df.famiglia, df.posto_fatto)])
        prp = np.zeros(len(df))
        for tr, te in gk.split(Xs, yp, fam):
            fr = pd.Series(yp[tr]).groupby(key.values[tr]).mean(); prp[te] = pd.Series(key.values[te]).map(fr).values
        nul.append(roc_auc_score(yp, prp))
    out["distorsione_LOFO_nel_nullo_fedele_media_e_intervallo"] = [round(float(np.mean(nul)), 3), round(float(np.percentile(nul, 2.5)), 3), round(float(np.percentile(nul, 97.5)), 3)]
    dif = np.stack([X[f"pos_{k}"].values - X.riga_regola_raggiunta.values for k in ["E","N","Nc","Ec","Sp","Sn"]], 1) == 0
    out["foresta_con_collegamento_regola_raggiunta"] = cv(np.hstack([Xs, dif.astype(float)]), rf())
    out["computazione_minima_accuratezza"] = float((X.forma_minima.map(lambda f: f in ("Ec","Sp","Sn")).astype(int) == y).mean())
    out["persone_in_piu_famiglie"] = int((df.groupby("persona").famiglia.nunique() > 1).sum())
    ug = df[(df.profondita == 3) & (df.ordine == "avanti") & (df.pos_domanda == "fine")]
    cnt = Counter()
    for r in ug.itertuples():
        F = analizza(r.frasi_l); idx, fo = catena(F, r.persona)
        gruppi = [F[idx[0]][1][1], F[idx[1]][1][1], F[idx[2]][1][1]]     # iniziale, intermedio, finale
        for ruolo, g in zip(("iniziale", "intermedio", "finale"), gruppi): cnt[(g, ruolo, r.attesa == "UNKNOWN")] += 1
    out["gruppi_bilanciati_per_ruolo_e_risposta"] = bool(set(cnt.values()) == {2}) and len(cnt) == 54 * 3 * 2
    if vocab_path:
        old = set(open(vocab_path).read().split())
        nomi = set(df.persona) | {w for f in df.frasi_l for l in f for w in re.findall(r"the (\w+) group", l)} | set(df.P)
        out["nomi_gia_usati_in_versioni_precedenti"] = sorted(w for w in nomi if w.lower() in old)
    return out
if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else "piano_testi_v15B.csv", sys.argv[2] if len(sys.argv) > 2 else None), ensure_ascii=False, indent=1))

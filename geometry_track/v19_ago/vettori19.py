# vettori19.py - parte ESPLORATIVA di v19: che cosa fanno i vettori interi, strato per strato. Non entra nelle decisioni H1-H4.
# Tutti i prodotti scalari usano solo coppie di famiglie DIVERSE: il rumore di un testo non puo' correlare con se stesso.
import numpy as np
from decisioni19 import _medie
BOOT_V, SEME_V = 2000, 1919
def _celle(X, m, st):
    fam = np.array(sorted(set(m["famiglia"]))); g = lambda pol, p: _medie(X, m, fam, struttura=st, compito="verifica", polarita=pol, premessa=p).astype(np.float32)
    return {(pol, p): g(pol, p) for pol in ("pos", "neg") for p in ("T", "F", "Ue", "Un")}
def vettori(X, m, st="S1"):
    """Ritorna {misura: (strati, 3)} con stima e intervallo 95% per famiglia (nessuna correzione per confronti multipli)."""
    c = _celle(X, m, st); dd = lambda pol: (c[pol, "T"]-c[pol, "F"]) - (c[pol, "Ue"]-c[pol, "Un"])
    V = {"A": dd("pos"), "N": -dd("neg")}                         # ago affermativo e ago negato, entrambi da NO verso YES
    V["M"] = -V["N"] - V["A"]                                     # effetto del 'not' che dipende dallo stato (vero/falso)
    V["C"] = sum(c["neg", p]-c["pos", p] for p in ("T", "F", "Ue", "Un"))/4      # effetto del 'not' comune a tutti gli stati
    V["Ua"] = c["pos", "Un"]-c["pos", "F"]; V["Un"] = c["neg", "Ue"]-c["neg", "T"]   # dal NO all'ignoto, a parita' di domanda e di parola della regola
    n, L = V["A"].shape[:2]; W = np.ones((BOOT_V+1, n)); r = np.random.default_rng(SEME_V)
    W[1:] = r.multinomial(n, np.ones(n)/n, BOOT_V)
    out = {}
    def metti(k, l, v):
        b = v[1:][np.isfinite(v[1:])]
        out.setdefault(k, np.full((L, 3), np.nan))[l] = (v[0], *np.percentile(b, [2.5, 97.5])) if len(b) >= .95*BOOT_V else (v[0], np.nan, np.nan)
    for l in range(L):
        def p(a, b):
            G = V[a][:, l] @ V[b][:, l].T; G = (G+G.T)/2; np.fill_diagonal(G, 0)
            return np.einsum("bi,ij,bj->b", W, G, W)/(W.sum(1)**2 - (W**2).sum(1))
        def cos(a, b):
            q = p(a, a)*p(b, b)
            with np.errstate(all="ignore"): return np.where((p(a, a) > 0) & (p(b, b) > 0), p(a, b)/np.sqrt(np.abs(q)), np.nan)
        aa, nn = p("A", "A"), p("N", "N"); scala = aa[0] if aa[0] > 0 else np.nan
        metti("stabilita_ago_affermativo", l, aa/scala); metti("stabilita_ago_negato", l, nn/scala)     # > 0: direzione che si ripete su famiglie diverse
        metti("coseno_fra_i_due_aghi", l, cos("A", "N"))
        metti("not_stato_ampiezza", l, p("M", "M")/scala); metti("not_stato_quota_sull_ago", l, cos("M", "A")**2)
        metti("not_comune_ampiezza", l, p("C", "C")/scala); metti("not_comune_quota_sull_ago", l, cos("C", "A")**2)
        with np.errstate(all="ignore"):
            metti("ignoto_posizione_affermativa", l, p("Ua", "A")/aa); metti("ignoto_posizione_negata", l, np.where(nn > 0, p("Un", "N")/nn, np.nan))
        metti("ignoto_distanza_dal_NO_affermativa", l, p("Ua", "Ua")/scala); metti("ignoto_distanza_dal_NO_negata", l, p("Un", "Un")/scala)
        metti("ignoto_direzione_propria_coseno_fra_i_versi", l, cos("Ua", "Un"))
    return out
def leggi(o):
    """Una parola per strato, secondo la tabella del protocollo (par. 7)."""
    r = []
    for l in range(len(o["coseno_fra_i_due_aghi"])):
        c = o["coseno_fra_i_due_aghi"][l]
        if not (o["stabilita_ago_affermativo"][l, 1] > 0 and o["stabilita_ago_negato"][l, 1] > 0): r.append("instabile")
        elif np.isnan(c[1]): r.append("inconcludente")
        elif c[1] > .5: r.append("stesso verso")
        elif c[2] < -.5: r.append("verso opposto")
        elif c[1] > -.5 and c[2] < .5: r.append("perpendicolari")
        else: r.append("inconcludente")
    return r

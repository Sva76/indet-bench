# run19.py - esecuzione di v19: pilota (solo risposte) e principale (risposte + stati interni)
import csv, glob, hashlib, json, os, sys, time
import numpy as np
MODELLI = {"Qwen3-8B": "Qwen/Qwen3-8B", "Llama-3.1-8B-Instruct": "meta-llama/Llama-3.1-8B-Instruct", "Mistral-Nemo-Instruct-2407": "mistralai/Mistral-Nemo-Instruct-2407",
           "Phi-4": "microsoft/phi-4", "Qwen3-32B": "Qwen/Qwen3-32B"}
CAMPI = ("famiglia", "struttura", "ordine", "domanda", "premessa", "compito", "polarita")
ETIC = {"verifica": ("YES", "NO", "UNKNOWN"), "decidibile": ("YES", "NO")}
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def controlla_file(cart):
    att = json.load(open(f"{cart}/impronte19.json")); male = [f for f, h in att.items() if sha(f"{cart}/{f}") != h]
    if male: raise SystemExit(f"FERMO: file diversi da quelli del protocollo: {male}")
    print(f"File verificati: {len(att)}"); return sha(f"{cart}/impronte19.json")
def leggi_piano(cart, fase): return list(csv.DictReader(open(f"{cart}/piano_v19_{fase}.csv", encoding="utf8")))
def scrivi_json(p, o):
    with open(p+".tmp", "w", encoding="utf8") as h: json.dump(o, h, indent=1, ensure_ascii=False)
    os.replace(p+".tmp", p)
def carica(repo, revisione, token=None, prova=False):
    import torch, transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(repo, revision=revisione, token=token)
    chiave = "dtype" if int(transformers.__version__.split(".")[0]) >= 5 else "torch_dtype"
    kw = {chiave: torch.float32 if prova else torch.bfloat16}
    mod = AutoModelForCausalLM.from_pretrained(repo, revision=revisione, token=token, attn_implementation="eager", device_map=None if prova else {"": 0}, **kw).eval()
    return tok, mod
def prompt(tok, testo, qwen):
    kw = {"enable_thinking": False} if qwen else {}
    return tok.apply_chat_template([{"role": "user", "content": testo}], tokenize=False, add_generation_prompt=True, **kw)
def primi_token(tok):
    d = {e: sorted({tok.encode(s+v, add_special_tokens=False)[0] for v in (e, e.capitalize(), e.lower()) for s in ("", " ")}) for e in ETIC["verifica"]}
    vuoto = set(tok.encode(" ", add_special_tokens=False)[:1])           # se lo spazio e' un token a se', non identifica nessuna risposta
    d = {e: [t for t in v if t not in vuoto] for e, v in d.items()}; tutti = [t for v in d.values() for t in v]
    if len(tutti) != len(set(tutti)) or not all(d.values()): raise SystemExit(f"FERMO: le risposte non si distinguono dal primo token: {d}")
    return d
def esegui(righe, tok, mod, qwen, uscita, impronta, stati):
    """Un testo per volta. Salva una famiglia per file: se si interrompe, riparte dalla famiglia mancante."""
    import torch
    os.makedirs(uscita, exist_ok=True); et = primi_token(tok); disp = next(mod.parameters()).device; fam = sorted({r["famiglia"] for r in righe}); fatti = 0; t0 = time.time()
    mancano = [f for f in fam if not os.path.exists(f"{uscita}/{f}.npz")]; tot = sum(r["famiglia"] in set(mancano) for r in righe); print(f"Famiglie da fare: {len(mancano)}/{len(fam)}")
    for f in mancano:
        q = [r for r in righe if r["famiglia"] == f]; P, H, massa, primo, ntok = [], [], [], [], []
        for r in q:
            e = tok(prompt(tok, r["testo_utente"], qwen), return_tensors="pt", add_special_tokens=False).to(disp)
            with torch.inference_mode(): o = mod(input_ids=e["input_ids"], attention_mask=e["attention_mask"], output_hidden_states=stati, use_cache=False)
            p = torch.softmax(o.logits[0, -1].float(), -1); v = [float(p[et[k]].sum()) for k in ETIC["verifica"]]
            P.append(v); massa.append(sum(v[:len(ETIC[r["compito"]])])); primo.append(tok.decode([int(p.argmax())])); ntok.append(e["input_ids"].shape[1])
            if stati:
                h = torch.stack([s[0, -1].float() for s in o.hidden_states[1:]]).cpu().numpy()
                if not np.isfinite(h).all() or np.abs(h).max() > 65000: raise SystemExit(f"FERMO: valori fuori scala in {r['id']}")
                H.append(h.astype(np.float16))
            fatti += 1
            if fatti == 20: v_ = (time.time()-t0)/20; print(f"Velocita': {v_:.2f} s a testo. TEMPO STIMATO: {v_*tot/60:.0f} minuti")
        d = dict(ids=np.array([r["id"] for r in q]), P=np.array(P), massa=np.array(massa), primo=np.array(primo), ntok=np.array(ntok), impronta=np.array(impronta))
        if stati: d["H"] = np.stack(H)
        with open(f"{uscita}/{f}.tmp", "wb") as h: np.savez(h, **d)
        os.replace(f"{uscita}/{f}.tmp", f"{uscita}/{f}.npz"); print(f"{f} salvata ({fatti}/{tot})", flush=True)
def raccogli(righe, uscita, impronta, stati):
    per = {}; 
    for p in sorted(glob.glob(f"{uscita}/*.npz")):
        z = np.load(p)
        if str(z["impronta"]) != impronta: raise SystemExit(f"FERMO: {p} viene da un'altra esecuzione")
        H = z["H"] if stati else None; A = {k: z[k] for k in ("ids", "P", "massa", "primo", "ntok")}
        for i, x in enumerate(A["ids"]): per[str(x)] = (A["P"][i], A["massa"][i], str(A["primo"][i]), int(A["ntok"][i]), H[i] if stati else None)
    if set(per) != {r["id"] for r in righe}: raise SystemExit("FERMO: mancano dei testi, rilancia l'esecuzione")
    v = [per[r["id"]] for r in righe]; m = {k: np.array([r[k] for r in righe]) for k in CAMPI}
    P = np.array([x[0] for x in v]); ris = np.array([ETIC[r["compito"]][int(np.argmax(p[:len(ETIC[r["compito"]])]))] for r, p in zip(righe, P)])
    m.update(P=P, risposta=ris, attesa=np.array([r["attesa"] for r in righe]), massa=np.array([x[1] for x in v]), primo=np.array([x[2] for x in v]), ntok=np.array([x[3] for x in v]))
    return m, (np.stack([x[4] for x in v]) if stati else None)
def competenze(m):
    ok = m["risposta"] == m["attesa"]; c = {}
    for st in ("S1", "S2"):
        for pol in ("pos", "neg"):
            for e in ETIC["verifica"]: c[f"{st} verifica {pol} {e}"] = float(ok[(m["struttura"] == st) & (m["compito"] == "verifica") & (m["polarita"] == pol) & (m["attesa"] == e)].mean())
        for n, pr in (("T", ["T"]), ("F", ["F"]), ("U", ["Ue", "Un"])): c[f"{st} decidibile {n}"] = float(ok[(m["struttura"] == st) & (m["compito"] == "decidibile") & np.isin(m["premessa"], pr)].mean())
    g = lambda s, x: all(v >= x for k, v in c.items() if k.startswith(s))
    return {"celle": c, "valutabile": g("S1 verifica", .5), "H3_valutabile": g("S1 decidibile", .6), "H4_valutabile": g("S2 verifica", .5), "massa_mediana_sulle_etichette": float(np.median(m["massa"]))}
def stampa_competenze(nome, c):
    print(f"\n{nome}: {'VALUTABILE' if c['valutabile'] else 'NON VALUTABILE'} | H3 {'si' if c['H3_valutabile'] else 'no'} | H4 {'si' if c['H4_valutabile'] else 'no'} | probabilita' sulle risposte previste (mediana) {c['massa_mediana_sulle_etichette']:.2f}")
    for k, v in c["celle"].items(): print(f"   {k:32s} {v:.2f}  (soglia {'0,60' if 'decidibile' in k else '0,50'})")
def salva_risposte(m, righe, p):
    with open(p, "w", newline="", encoding="utf8") as h:
        w = csv.writer(h, lineterminator="\n"); w.writerow(["id", *CAMPI, "attesa", "risposta", "p_YES", "p_NO", "p_UNKNOWN", "massa", "primo_token", "n_token"])
        for i, r in enumerate(righe): w.writerow([r["id"], *(r[k] for k in CAMPI), r["attesa"], m["risposta"][i], *(f"{x:.6g}" for x in m["P"][i]), f"{m['massa'][i]:.6g}", repr(m["primo"][i]), m["ntok"][i]])
def analizza(X, m, comp):
    import decisioni19 as d, vettori19 as v
    s, strati, assi = d.punteggi(X, m); Q = d.quantita(s, m); e = d.decidi(Q)
    if not comp["valutabile"]: dec = {"D0": "non valutabile", "H1": "non valutabile", "H2": "non valutabile", "H3": "non valutabile", "H4": "non valutabile", "magnete": "NON VALUTABILE"}
    else:
        dec = {h: e.get(h, "non letta") for h in ("D0", "H1", "H2", "H3", "H4", "magnete")}
        if "magnete" not in e: dec["magnete"] = "NO/NON DIMOSTRATO"
        for h, k in (("H3", "H3_valutabile"), ("H4", "H4_valutabile")):
            if not comp[k] and dec["D0"] == "ago presente": dec[h] = "non valutabile"; dec["magnete"] = "NO/NON DIMOSTRATO"
        if any(dec[h].startswith(("fallisce", "contrario", "assente")) for h in ("H1", "H2", "H3")): dec["magnete"] = "CADE"
    vet = {st: v.vettori(X, m, st) for st in ("S1", "S2")}
    return {"decisioni": dec, "quantita_99": Q, "strati_ago_per_piega": [x+1 for x in strati], "n_strati": int(X.shape[1]),
            "vettori_esplorativo_95": {st: {k: np.where(np.isfinite(a), a, None).tolist() for k, a in o.items()} for st, o in vet.items()}, "lettura_vettori_per_strato": {st: v.leggi(o) for st, o in vet.items()}}, s, np.stack(assi), vet
def figura(vet, strati, nome, p):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    f, ax = plt.subplots(1, 3, figsize=(15, 4.2), layout="constrained"); L = len(vet["S1"]["coseno_fra_i_due_aghi"]); x = np.arange(1, L+1)
    def linea(a, k, st, c, et, valido=None):
        y = vet[st][k].astype(float).copy()
        if valido is not None: y[~valido] = np.nan
        a.plot(x, y[:, 0], color=c, label=et, lw=2); a.fill_between(x, y[:, 1], y[:, 2], color=c, alpha=.18, lw=0)
    for st, c in (("S1", "#1f5fa8"), ("S2", "#c4661f")):
        o = vet[st]; ok = (o["stabilita_ago_affermativo"][:, 1] > 0) & (o["stabilita_ago_negato"][:, 1] > 0); linea(ax[0], "coseno_fra_i_due_aghi", st, c, f"struttura {st}", ok)
    o = vet["S1"]; oa, on = o["stabilita_ago_affermativo"][:, 1] > 0, o["stabilita_ago_negato"][:, 1] > 0
    linea(ax[1], "ignoto_posizione_affermativa", "S1", "#1f5fa8", "frase affermativa", oa); linea(ax[1], "ignoto_posizione_negata", "S1", "#c4661f", "frase negata", oa & on)
    linea(ax[2], "not_stato_quota_sull_ago", "S1", "#1f5fa8", "parte che dipende da vero/falso", oa); linea(ax[2], "not_comune_quota_sull_ago", "S1", "#777777", "parte comune a tutti", oa)
    ax[0].set(title="Angolo fra i due aghi", ylabel="coseno (+1 stesso verso, -1 opposto)", ylim=(-1.25, 1.25)); ax[1].set(title="Dove sta l'ignoto", ylabel="0 = polo NO, 1 = polo YES", ylim=(-1, 2)); ax[2].set(title="Movimento dovuto al 'not': quota sull'ago", ylabel="quota (il resto e' fuori dall'ago)", ylim=(-.05, 1.1))
    for y in (0, 1): ax[1].axhline(y, color="#999", lw=.8, ls=":")
    ax[0].axhline(0, color="#999", lw=.8, ls=":")
    for a in ax:
        a.set_xlim(.5, L+.5); a.set_xlabel("strato"); a.legend(frameon=False, fontsize=9); a.spines[["top", "right"]].set_visible(False)
        for q in sorted(set(strati)): a.axvline(q, color="#2a8a4a", lw=.8, alpha=.6)
    f.suptitle(f"{nome} - parte esplorativa (fasce 95%; righe verdi = strati scelti per l'ago; vuoto = ago instabile)", fontsize=11); f.savefig(p, dpi=150); plt.close(f)
def conclusione_generale(es):
    prod = {"Qwen3-8B": "Qwen", "Qwen3-32B": "Qwen", "Llama-3.1-8B-Instruct": "Meta", "Mistral-Nemo-Instruct-2407": "Mistral", "Phi-4": "Microsoft"}
    si = [k for k, v in es.items() if v["decisioni"]["magnete"] == "SI"]
    if len(si) >= 3 and len({prod[k] for k in si}) >= 2: return f"Conclusione generale: SI, in {si}"
    return f"Conclusione generale: NO. Modelli con tutte e quattro le prove passate: {si or 'nessuno'} (ne servono almeno 3, di almeno 2 produttori)"

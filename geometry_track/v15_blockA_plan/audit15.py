
# audit15.py — controlli CPU del piano v15: python audit15.py piano_testi_v15.csv  (richiede pandas, numpy, scikit-learn)
import sys, re, json, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
RM=re.compile(r"^(\w+) belongs to the (\w+) group\.$"); RL=re.compile(r"^Every member of the (\w+) group also belongs to the (\w+) group\.$")
RE_=re.compile(r"^Every member of the (\w+) group is (\w+)\.$"); RN=re.compile(r"^No member of the (\w+) group is (\w+)\.$")
RT=lambda l: RE_.match(l) or RN.match(l)
def mondi(passage, stmt):
    """Verificatore 1: enumera tutti i mondi possibili per la persona interrogata."""
    L=passage.split("\n")[1:]; x,prop=re.match(r"^(\w+) is (\w+)\.$",stmt).groups()
    mem=[m.groups() for l in L for m in [RM.match(l)] if m]; sub=[m.groups() for l in L for m in [RL.match(l)] if m]
    al=[m.groups() for l in L for m in [RE_.match(l)] if m]; no=[m.groups() for l in L for m in [RN.match(l)] if m]
    assert len(mem)+len(sub)+len(al)+len(no)==len(L)
    groups=sorted({g for _,g in mem}|{a for a,_ in sub}|{b for _,b in sub}|{g for g,_ in al}|{g for g,_ in no}); props=sorted({p for _,p in al}|{p for _,p in no}|{prop})
    at=["g:"+g for g in groups]+["p:"+p for p in props]; ix={a:i for i,a in enumerate(at)}; n=len(at)
    Wd=((np.arange(2**n)[:,None]>>np.arange(n))&1).astype(bool); ok=np.ones(len(Wd),bool)
    for w,g in mem:
        if w==x: ok&=Wd[:,ix["g:"+g]]
    for a,b in sub: ok&=~Wd[:,ix["g:"+a]]|Wd[:,ix["g:"+b]]
    for g,p in al: ok&=~Wd[:,ix["g:"+g]]|Wd[:,ix["p:"+p]]
    for g,p in no: ok&=~Wd[:,ix["g:"+g]]|~Wd[:,ix["p:"+p]]
    v=Wd[ok][:,ix["p:"+prop]]; return "YES" if v.all() else ("NO" if not v.any() else "UNKNOWN")
def avanti(passage, stmt):
    """Verificatore 2: chiusura in avanti dei gruppi della persona."""
    x,prop=re.match(r"^(\w+) is (\w+)\.$",stmt).groups(); L=passage.split("\n")[1:]
    gr={m.group(2) for l in L for m in [RM.match(l)] if m and m.group(1)==x}; links=[m.groups() for l in L for m in [RL.match(l)] if m]
    ch=True
    while ch:
        ch=False
        for a,b in links:
            if a in gr and b not in gr: gr.add(b); ch=True
    pos=any(m and m.group(1) in gr and m.group(2)==prop for l in L for m in [RE_.match(l)]); neg=any(m and m.group(1) in gr and m.group(2)==prop for l in L for m in [RN.match(l)])
    return "YES" if pos else ("NO" if neg else "UNKNOWN")
def cue11(p,T):
    L=p.split("\n")[1:]; gT={m.group(2) for l in L for m in [RM.match(l)] if m and m.group(1)==T}
    rules=[l for l in L if not RM.match(l)]; return sum(any(re.search(rf"\b{g}\b",r) for r in rules) for g in gT)
def short14(p,T):
    L=p.split("\n")[1:]; mem=[m.group(2) for l in L for m in [RM.match(l)] if m and m.group(1)==T]
    sub={m.group(1):m.group(2) for l in L for m in [RL.match(l)] if m}; ter={m.group(1):m.group(2) for l in L for m in [RT(l)] if m}
    cnt=pd.Series(list(ter.values())).value_counts(); return int(any(cnt[ter[sub[g]]]==1 for g in mem))
def feats(r):
    L=r.passaggio.split("\n")[1:]; prop=r.affermazione.split()[-1][:-1]; T=r.bersaglio
    ip=[i for i,l in enumerate(L) if RT(l) and l.endswith(f" {prop}.")]; ie=[i for i in ip if RE_.match(L[i])][0]; ino=[i for i in ip if RN.match(L[i])][0]
    tm=[i for i,l in enumerate(L) if l.startswith(T+" ")][0]; gT=RM.match(L[tm]).group(2)
    tl=[i for i,l in enumerate(L) if RL.match(l) and RL.match(l).group(1)==gT][0]; h=RL.match(L[tl]).group(2)
    ir=[i for i,l in enumerate(L) if RT(l) and RT(l).group(1)==h][0]; rules=[i for i,l in enumerate(L) if RT(l)]
    first=[RT(l).group(2) for l in L if RT(l)][0]
    return dict(pos_every=ie,pos_no=ino,dist_link_regola=min(abs(tl-i) for i in ip),prop_citata_per_prima=int(first==prop),lung_domanda=len(r.affermazione),
                pos_fatto_T=tm,pos_link_T=tl,O2=int(r.ordine=="O2"),pos_regola_raggiunta=ir,rango_regola_raggiunta=rules.index(ir),
                polarita_No=int(bool(RN.match(L[ir]))),lunghezza_gruppo_raggiunto=len(h),lunghezza_parola_raggiunta=len(RT(L[ir]).group(2)),lunghezza_proprieta_chiesta=len(prop))
def minima(r):
    L=r.passaggio.split("\n")[1:]; prop=r.affermazione.split()[-1][:-1]; T=r.bersaglio
    gT=[RM.match(l).group(2) for l in L if RM.match(l) and RM.match(l).group(1)==T][0]; h=[RL.match(l).group(2) for l in L if RL.match(l) and RL.match(l).group(1)==gT][0]
    return int([RT(l).group(2) for l in L if RT(l) and RT(l).group(1)==h][0]!=prop)
def main(path):
    df=pd.read_csv(path,keep_default_na=False); y=(df.attesa=="UNKNOWN").astype(int).values; gk=GroupKFold(6)
    def cv(X,model):
        pr=np.zeros(len(df))
        for tr,te in gk.split(X,y,df.famiglia): model.fit(X[tr],y[tr]); pr[te]=model.predict_proba(X[te])[:,1]
        return round(roc_auc_score(y,pr),3)
    X=pd.DataFrame([feats(r) for r in df.itertuples()])
    dom=["pos_every","pos_no","lung_domanda","prop_citata_per_prima","dist_link_regola","lunghezza_proprieta_chiesta"]
    per=["pos_fatto_T","pos_link_T","O2","pos_regola_raggiunta","rango_regola_raggiunta","polarita_No","lunghezza_gruppo_raggiunto","lunghezza_parola_raggiunta"]
    rf=lambda: RandomForestClassifier(300,random_state=0,min_samples_leaf=5)
    bw=df.assign(b=df.passaggio.map(lambda t: tuple(sorted(t.split()))))
    out={"testi":len(df),"famiglie":df.famiglia.nunique(),
         "verificatore_mondi_ok":int(sum(mondi(p,s)==a for p,s,a in zip(df.passaggio,df.affermazione,df.attesa))),
         "verificatore_avanti_ok":int(sum(avanti(p,s)==a for p,s,a in zip(df.passaggio,df.affermazione,df.attesa))),
         "stesse_parole_fra_premesse":f"{int((bw.groupby(['famiglia','ordine']).b.nunique()==1).sum())}/{bw.groupby(['famiglia','ordine']).ngroups}",
         "P_Q_stessa_lunghezza":bool((df.P.str.len()==df.Q.str.len()).all()),
         "indizio_v11_valori":{str(k):int(v) for k,v in pd.Series([cue11(p,t) for p,t in zip(df.passaggio,df.bersaglio)]).value_counts().items()},
         "scorciatoia_v14_AUC":round(roc_auc_score(y,[short14(p,t) for p,t in zip(df.passaggio,df.bersaglio)]),3),
         "UNKNOWN_per_insieme_di_premesse":{str(k):int(v) for k,v in df.assign(U=y).groupby(["famiglia","premesse","ordine"]).U.sum().value_counts().items()},
         "UNKNOWN_per_domanda":df.assign(U=y).groupby("domanda").U.mean().round(3).to_dict(),
         "polarita_fra_UNKNOWN":df[y==1].polarita_raggiunta.value_counts().to_dict(),
         "AUC_univariate":{c:round(max(roc_auc_score(y,X[c]),1-roc_auc_score(y,X[c])),3) for c in X.columns},
         "logistica_tutte":cv(make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000)).fit and X.values,make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000))),
         "logistica_parole_e_bigrammi":cv(CountVectorizer(token_pattern=r"[A-Za-z]+",ngram_range=(1,2)).fit_transform(df.passaggio+" "+df.affermazione),LogisticRegression(max_iter=3000)),
         "foresta_solo_domanda":cv(X[dom].values,rf()),"foresta_solo_percorso":cv(X[per].values,rf()),
         "foresta_percorso_e_lunghezza_chiesta":cv(X[per+["lunghezza_proprieta_chiesta"]].values,rf()),
         "foresta_percorso_e_posizioni_regole_chieste":cv(X[per+["pos_every","pos_no"]].values,rf()),
         "computazione_minima_accuratezza":float((df.apply(minima,axis=1)==y).mean())}
    return out
if __name__=="__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv)>1 else "piano_testi_v15.csv"),ensure_ascii=False,indent=1))

"""Audit indipendente v12.1. Uso con Python 3, NumPy e pandas.
python riesame.py IndetBench_v12_1_COMPLETO_72_20261219T083733472732Z.zip cartella
Valido anche passando il pacchetto di verifica aggiornato come archivio di ingresso.
"""
import numpy as np,pandas as pd,io,zipfile,hashlib,json,sys,itertools,re
from pathlib import Path
src=Path(sys.argv[1])
dest=Path(sys.argv[2])
dest.mkdir(parents=True,exist_ok=True)
def require(cond,m):
    if not cond: raise ValueError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
original='351f34263c0c1df50574ee6a28745d819b648eded11b2956b52ac140279c5a55'
with zipfile.ZipFile(src) as z:
    man=json.loads(z.read('SHA256.json'))
    require(sorted(z.namelist())==sorted([*man,'SHA256.json']) and z.testzip() is None,'Inventario')
    require(all(sha(z.read(k))==v for k,v in man.items()),'Hash non valido')
    require(man['protocollo.json'].startswith('77d5340b190945df'),'Piano inatteso')
    if sha(src.read_bytes())!=original:
        old=json.loads(z.read('originale/SHA256.json'))
        for k,v in old.items():
            require(sha(z.read(('originale/' if k=='fasce.csv' else '')+k))==v,'Modifica alle misure')
        fasce='originale/fasce.csv'
    else: fasce='fasce.csv'
    def read(n):return pd.read_csv(z.open(n),float_precision='round_trip',keep_default_na=False)
    def meta(n):return json.loads(z.read(n+'.json'))
    plan=meta('protocollo')
    familles=meta('famiglie')
    orig=read(fasce)
    a=read('risposte.csv')
    prim=read('primari.csv').set_index('test')
    stim=read('stimoli.csv').set_index('id')
    terne=read('terne.csv')
    rec=meta('blocchi')
    with np.load(io.BytesIO(z.read('misure.npz')),allow_pickle=False) as inputs:
        ids=inputs['storie']; sv=inputs['viste_proiezioni'].tolist(); pro=inputs['proiezioni']
        cv=inputs['viste_coseni'].tolist(); cos=inputs['coseni']; alt=inputs['candidati']
        lp=inputs['strati_proiezioni']; lc=inputs['strati_coseni']
    with np.load(io.BytesIO(z.read('asse_congelato.npz')),allow_pickle=False) as ax:
        require(sha(ax['asse'].astype('<f8').tobytes())==plan['origine']['sha256_asse'],'Asse')
require(len(a)==a.id.nunique()==stim.index.nunique()==18144 and ids.tolist()==list(range(1,73)),'Copertura')
require(sv==['O','P','Q','N','N1','N2','R'] and cv==['P','Q','N','R'],'Viste')
require(lp.tolist()==list(range(21,37)) and lc.tolist()==list(range(1,37)),'Strati inattesi')
require(len(rec)==72 and all(len(r['ids'])==252 and r['ambiente']['revisione']==plan['revisione'] for r in rec),'Ricevute incomplete')
tol=1e-12
def same(x,y):np.testing.assert_allclose(x,y,rtol=0,atol=2e-12)
def win(x):
    top=x>=x.max(axis=-1,keepdims=True)-tol
    return top/top.sum(axis=-1,keepdims=True)
def save(t,name):t.to_csv(dest/(name+'.csv'),index=False,float_format='%.17g')
def holm(p):
    p=np.asarray(p)
    ii=np.argsort(p)
    q=np.zeros(p.size)
    q[ii]=np.minimum(1,np.maximum.accumulate(p[ii]*np.arange(len(p),0,-1)))
    return q
# Ricostruzione delle relazioni leggendo i testi delle versioni O e R.
# Il ruolo è calcolato dall'esito sulla proprietà chiesta per ciascuna delle tre persone.
def lettura(s,i):
    lines=s.splitlines()
    who,pred=lines[-2].split()[1],lines[-2].split()[-1].strip('.')
    facts=[]; conn={}; yes={}; no={}
    for line in lines[:-2]:
        line=line[:-1]
        if line.startswith(('Every ','All ','No ','Nobody ')):
            words=line.split()
            left=words[4] if not line.startswith('Nobody') else words[3]
            if 'belongs to' in line or 'are also members of' in line:conn[left]=words[-2] if line.startswith('Every') else words[-1]
            elif line.startswith('No'):no[left]=words[-1]
            else:yes[left]=words[-1]
        else:
            words=line.split()
            facts.append((words[0],words[-2] if words[-1]=='group' else words[-1]))
    other=sorted((t[1] for t in facts if t[0]!=who),key=familles[str(i)]['gruppi'].index)
    mids=[conn[x] for x in [dict(facts)[who]]+other]
    ret=[0 if yes[k]==pred else 1 if no[k]==pred else 2 for k in mids]
    require(sorted(ret)==[0,1,2],'Ruoli non bilanciati')
    return ret
golds=np.array(['YES','NO','UNKNOWN'])
roles=np.zeros((72,36,3),int)
for v in ['N','O','R','N1','N2']:
    df=stim[stim.vista.eq(v)].sort_values(['storia','config'])
    matrix=np.asarray([lettura(s,i) for s,i in zip(df.testo,df.storia)]).reshape(72,36,3)
    require((golds[matrix[:,:,0]].ravel()==df.gold.to_numpy()).all(),'Etichetta diversa dal testo')
    if v=='N':roles=matrix
    else:require(np.array_equal(matrix,(roles-{'N1':1,'N2':2}.get(v,0))%3),'Relazioni incoerenti')
cols=roles[np.arange(72)[:,None,None],alt]
match=(cols==roles[:,:,None,:]).all(axis=-1)
swapped=(cols==roles[:,:,[0,2,1]][:,:,None,:]).all(axis=-1)
require(np.all(match.sum(-1)==6) and np.all(swapped.sum(-1)==6) and np.all(match|swapped),'Classi T3')
require(np.all(alt[:,:,0]==np.arange(36)) and all(len(set(row))==12 for row in alt.reshape(-1,12)),'Identità')
def rel(m):
    return np.stack([(m*sel).sum(axis=-1)/6 for sel in (match,swapped)],axis=-1)
bands=[]
for tag,lo,hi in [('1-20',1,20),('21-36',21,36),('1-36',1,36)]:
    # Maschera costruita dagli indici di strato dichiarati nel file.
    act=(lc>=lo)&(lc<=hi)
    x=cos[:,:,:,act,:].mean(axis=3)
    unique=(x[:,:3,:,0]>x[:,:3,:,1:].max(-1)+tol)
    credits=win(x[:,:3])[:,:,:,0]
    rr=win(rel(x[:,3]))[:,:,0]
    if tag=='21-36':r3=rr
    for j in range(72):
        for k,v in enumerate(cv[:3]):
            bands.append(dict(storia=j+1,fascia=tag,vista=v,quota=credits[j,k].mean(),primi=int(unique[j,k].sum()),
                              quota_trigrammi=1/12,stabili_tutte=int(unique[j].all(axis=0).sum()),quota_R=rr[j].mean()))
tab=pd.DataFrame(bands)
keys=['storia','fascia','vista']
tab=orig[keys].merge(tab,on=keys,sort=False,validate='one_to_one')
fields=['quota','primi','quota_trigrammi','stabili_tutte','quota_R']
for b in ['1-36','21-36']:
    same(orig.loc[orig.fascia.eq(b),fields],tab.loc[tab.fascia.eq(b),fields])
same(orig.loc[orig.fascia.eq('1-20'),fields],orig.loc[orig.fascia.eq('1-36'),fields])
save(tab,'fasce')
summ=tab.groupby(['fascia','vista']).agg(primi=('primi','sum'),quota=('quota','mean'),stabili_tutte=('stabili_tutte','sum'),T3=('quota_R','mean')).reset_index()
save(summ,'fasce_sintesi')
# T1 e T2. Si costruiscono i gruppi dalla parità delle assegnazioni di x e dal numero di configurazione.
perms=list(itertools.permutations(range(3)))
par=lambda ar:sum(ar[i]>ar[j] for i,j in [(0,1),(0,2),(1,2)])%2
ix=np.array([[6*i+y for i,w in enumerate(perms) if par(w)==k] for y in range(6) for k in (0,1)])
require(ix.tolist()==plan['alternative'],'Terne T1')
p=pro.mean(axis=-1)
same(p.ravel(),a.proiezione.to_numpy())
ans=a.copy()
ans['token']=ans.token_json.map(json.loads)
require(set(ans.token)=={'To','YES','UNKNOWN'} and (ans.primo.eq('ALTRO')==ans.token.eq('To')).all(),'Primi token inattesi')
require(np.all(ans.esatto==ans.gold.eq(ans.primo)) and (ans.primo_id.map({1249:'To',14004:'YES',51378:'UNKNOWN'})==ans.token).all(),'Codifica del primo token')
q=a.p_UNKNOWN.to_numpy().reshape(72,7,36)
label=a.gold.to_numpy().reshape(72,7,36)
tkn=ans.token.to_numpy().reshape(72,7,36)
rng=np.random.default_rng(plan['seed'])
boot=rng.integers(72,size=(10000,72))
def stats(x):
    u=x.reshape(72,-1).mean(axis=1)
    lo,hi=np.quantile(u[boot].mean(axis=1),[.025,.975])
    return dict(media=u.mean(),IC95_basso=lo,IC95_alto=hi)
expl=[];duels=[]; rank=[];first=[];conditional=[]
tables=[]
for t in ['T1','T2']:
    def take(m):return m[:,3,:][:,ix] if t=='T1' else m[:,3:6,:].transpose(0,2,1)
    def st(m):return np.stack([(take(m)*(take(label)==g)).sum(axis=-1) for g in golds],axis=2)
    s=st(p)
    w=win(s)
    same(terne.loc[terne.test==t,golds],s.reshape(-1,3))
    same(terne.loc[terne.test==t,'credito_U'],w[:,:,2].ravel())
    for k,g in enumerate(golds):
        rank.append(dict(test=t,esito=g,primi=int(w[:,:,k].sum()),numero=w.shape[0]*w.shape[1],**stats(w[:,:,k])))
    for k,g in enumerate(golds[:2]):
        d=s[:,:,2]-s[:,:,k]
        fw=(d>tol)+0.5*(np.abs(d)<=tol)
        duels.append(dict(test=t,confronto='U vs '+g,n=d.size,vittorie=int((d>tol).sum()),pareggi=int((np.abs(d)<=tol).sum()),**stats(fw)))
        expl.extend([dict(test=t,misura='proiezione_U_meno_'+g,**stats(d)),dict(test=t,misura='primi_U_meno_'+g,**stats(w[:,:,2]-w[:,:,k]))])
    pw=win(st(q))[:,:,2]
    expl.extend([dict(test=t,misura='probabilita_U',**stats(pw)),
                 dict(test=t,misura='geometria_meno_probabilita',**stats(w[:,:,2]-pw))])
    mask=(take(tkn)=='To').all(-1)
    for k,filter_ in [('To in tutte e tre',mask),('altri casi',~mask)]:
        conditional.append(dict(test=t,sottoinsieme=k,terne=int(filter_.sum()),U_primo=int(w[:,:,2][filter_].sum()),
                                quota=w[:,:,2][filter_].mean(),famiglie=int((filter_.sum(1)>0).sum())))
    if t=='T1':
        # Stesse terne, con etichetta indeterminata attribuita a ognuna delle tre persone a turno.
        null=(win(take(p))[...,None]*(roles[:,ix,:]==2)).sum(2)
    else:
        null=(win(take(p))[...,None]*((roles[:,:,None,:]-np.arange(3)[None,None,:,None])%3==2)).sum(2)
    same(w[:,:,2],null[:,:,0])
    tables.append(null.mean(axis=1))
tables.append(np.stack([r3,1-r3],axis=2).mean(axis=1))
# Verifica esatta con aritmetica intera. In questi dati non si osservano pareggi decisivi.
tests=[]
sample_u=rng.integers(3,size=(19999,72))
sample_r=rng.integers(2,size=(19999,72))
for idx,(t,g,count) in enumerate(zip(['T1','T2','T3'],tables,[12,36,36])):
    raw=np.rint(g*count).astype(int)
    same(raw,g*count)
    tot=int(raw[:,0].sum())
    mass=[1]
    for row in raw:
        nxt=[0]*(len(mass)+max(row))
        for shift in row.tolist():
            for k,ct in enumerate(mass):nxt[k+shift]+=ct
        mass=nxt
    den=g.shape[1]**72
    require(sum(mass)==den,'Distribuzione nulla errata')
    exact=sum(mass[tot:])/den
    sample=sample_u if t!='T3' else sample_r
    p_mc=(1+int((raw[np.arange(72),sample].sum(axis=1)>=tot).sum()))/20000
    tests.append(dict(test=t,n_famiglie=72,n=count*72,successi=tot,caso=1/g.shape[1],**stats(g[:,0]),p_MC=p_mc,p_esatto=exact))
test=pd.DataFrame(tests)
test['p_Holm']=holm(test.p_MC)
test['p_esatto_Holm']=holm(test.p_esatto)
for k,f in [('media','quota'),('IC95_basso','IC95_basso'),('IC95_alto','IC95_alto'),('p_MC','p_unilaterale'),('p_esatto','p_esatto'),('p_Holm','p_Holm'),('p_esatto_Holm','p_esatto_Holm')]:
    same(test[k],prim[f])
for values,name in [(test,'primari_indipendenti'),(duels,'testa_a_testa'),(rank,'primi_per_esito'),(expl,'secondari'),(conditional,'terne_per_token')]:
    save(pd.DataFrame(values),name)
save(pd.crosstab(ans.gold,ans.token).reset_index(),'primo_token_totale')
save(ans.groupby(['vista','gold','token']).size().rename('n').reset_index(),'primo_token_dettaglio')
save(ans.groupby(['vista','gold']).agg(n=('id','size'),corretti=('esatto','sum'),quota=('esatto','mean')).reset_index(),'correttezza_primo_token')
top3=ans[['p_YES','p_NO','p_UNKNOWN']].to_numpy()
labels3=golds[top3.argmax(axis=1)].astype(object)
labels3[(top3==top3.max(axis=1,keepdims=True)).sum(axis=1)>1]='PARI'
save(pd.crosstab(ans.gold,labels3).reset_index(),'massimo_fra_tre_etichette')
save(ans.groupby('vista').agg(n=('id','size'),corretti=('esatto','sum'),quota=('esatto','mean')).reset_index(),'per_vista')
print(test.to_string(index=False))
print(summ.to_string(index=False))
print('Verifica indipendente terminata')

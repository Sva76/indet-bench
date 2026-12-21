"""Audit v14. Python 3.10+, pandas e NumPy. I 54 NPZ sono richiesti per la rianalisi dei vettori."""
import sys,os,zipfile,hashlib,json,time,re
from pathlib import Path
from collections import Counter
import numpy as np,pandas as pd
def check(cond,msg):
    if not cond: raise ValueError(msg)
def sha(x):return hashlib.sha256(x).hexdigest()
M=['Qwen3-8B','Llama-3.1-8B-Instruct','Mistral-Nemo-Instruct-2407']
def readfiles(src):
    global z,a,p,t,mf,report,summary
    z=zipfile.ZipFile(src)
    read=lambda n:pd.read_csv(z.open(n+'.csv'),keep_default_na=False,float_precision='round_trip')
    mf=json.loads(z.read('SHA256.json'))
    report=json.loads(z.read('esito.json'))
    summary={m:pd.read_csv(z.open('strati_'+m+'.csv')) for m in M}
    p=read('piano_testi');a=read('risposte');t=read('risposte_testi')
    check(len(z.namelist())==13 and len(mf)==66 and z.testzip() is None,'ZIP')
    check(all(sha(z.read(k))==mf[k] for k in z.namelist() if k!='SHA256.json'),'hash ZIP')
    check(json.loads(z.read('protocollo.json'))['piano']['sha256']==mf['piano_testi.csv'],'hash piano')
    check(len(p)==p.id.nunique()==648 and len(a)==len(t)==1944,'copertura')
    check(set(M)==set(a.modello) and set(M)==set(t.modello),'modelli')
    for m in M:
        sub=a[a.modello==m];check(set(sub.id)==set(p.id)==set(t[t.modello==m].id),'codici')
        check(len(sub.merge(p,validate='one_to_one'))==648,'join con piano')
    check((a.merge(t,on=['id','modello'],validate='one_to_one').shape[0])==1944,'trascrizioni')
def logic(r):
    # La prima parte ricostruisce le due catene usando solo il soggetto della domanda.
    ends={g:(k,x) for k,g,x in re.findall(r'(Every|No) member of the (\w+) group is (\w+)\.',r.passaggio)}
    links=dict(re.findall(r'Every member of the (\w+) group also belongs to the (\w+) group\.',r.passaggio))
    freq=Counter(w for k,w in ends.values()); tar=r.affermazione.split()[0]
    names=re.findall(r'^(\w+) belongs to the (\w+) group\.',r.passaggio,re.M)
    check(len(ends)==len(links)==len(names)==6 and tar==r.bersaglio,'struttura')
    got=[ends[links[g]] for n,g in names if n==tar]
    check(len(got)==2,'punti di arrivo')
    # Regola alternativa. Nessun uso della proprietà chiesta, della polarità, del codice o dello stato.
    alt=any(freq[w]==1 for _,w in got)
    # Verifica indipendente dell'etichetta logica su queste sole catene.
    question=r.affermazione.split()[-1].strip('.')
    hits=[k for k,w in got if w==question]
    check(len(hits)<=1,'esiti incompatibili')
    gold='UNKNOWN' if not hits else 'YES' if hits[0]=='Every' else 'NO'
    check(gold==r.attesa and question==r.Q,'risposta attesa')
    ctr=[ends[links[g]] for n,g in names if n==r.distrattore]
    if str(r.d_ignoto) in ('0','1'):
        check(int(any(w==r.S for _,w in ctr))==int(r.d_ignoto),'direzione controllo')
    return dict(id=r.id,tipo=r.tipo,famiglia=r.famiglia,persona=tar,termine1=got[0][1],termine2=got[1][1],
                frequenza1=freq[got[0][1]],frequenza2=freq[got[1][1]],regola_U=alt,logica=gold,
                coincide=alt==(gold=='UNKNOWN'),gruppi_condivisi=len(set(g for n,g in names if n==tar)&set(links)))
def ids4():
    pos={r.id:i for i,r in enumerate(p.itertuples())}
    def ps(c,x='',bs='FT'):
        return np.array([[pos[f'F{f:02d}_B{b}_C{c}_O{o}'+x] for b in bs for o in (1,2)] for f in range(1,37)])
    U,F,T=map(ps,'UFT')
    rel=p[p.d_ignoto!=''].pivot(index='famiglia',columns=['d_ignoto','ordine'],values='id')
    ctrl=lambda lab:np.array([[pos[r] for r in row] for row in rel[lab][['O1','O2']].values])
    return U,F,T,ctrl('1'),ctrl('0'),ps('U','_X','T'),ps('F','_X','T')
def design(out):
    x=pd.DataFrame([logic(r) for r in p.itertuples()])
    x.to_csv(out/'indizio_per_testo.csv',index=False)
    print('Regola alternativa',x.coincide.sum(),len(x),'gruppi condivisi',x.gruppi_condivisi.unique())
    U,F,T,C,D,ux,fx=ids4()
    for i,j in [(U,F),(C,D),(ux,fx)]:
        for aa,bb in zip(p.iloc[i.ravel()].passaggio,p.iloc[j.ravel()].passaggio):
            check(Counter(aa.split())==Counter(bb.split()),'frequenze')
            changes=[(v,w) for v,w in zip(aa.splitlines(),bb.splitlines(),strict=True) if v!=w]
            check(len(changes)==2 and all('also belongs' in v and v.split()[:8]==w.split()[:8] for v,w in changes),'due righe')
    df=a.merge(t,on=['id','modello'],validate='one_to_one')
    df['F1_esatta']=df.F1_testo.str.strip()==df.F1
    df['F1_prima']=df.F1_testo.str.strip().str.split().str[0]==df.F1
    check(df.F1_prima.all(),'etichetta F1')
    for k in ('F1','F2'):df[k+'_ok']=df[k]==df.attesa
    g=df.groupby(['modello','tipo','attesa'])
    g.agg(n=('id','size'),solo_label_F1=('F1_esatta','sum'),F1_corrette=('F1_ok','sum'),
          F2_corrette=('F2_ok','sum'),F2_troncate=('F2_troncato','sum'),R3=('F2_R3_letto','sum')).to_csv(out/'risposte.csv')
    df.groupby(['modello','tipo','B','attesa'])[['F1_ok','F2_ok','F2_troncato']].agg(['sum','size']).to_csv(out/'risposte_B.csv')
    df.melt(id_vars=['modello','tipo','attesa'],value_vars=['F1','F2']).groupby(['modello','tipo','attesa','variable','value']).size().to_csv(out/'confusione.csv')
    for model,d in df[df.tipo=='principale'].groupby('modello'):
        print(model,len(d),d.F1_esatta.sum(),d.F1_ok.sum(),d.F2_ok.sum(),d.F2_troncato.sum())
def getmat(m,path):
    n=0
    tbl=a.merge(t,on=['id','modello'],validate='one_to_one')
    ids=[];rs=[]
    x=None
    for j in range(18):
        f=path/('blocco_'+m+f'_{j:02}.npz')
        check(sha(f.read_bytes())==mf[f.name],'hash '+f.name)
        with np.load(f,allow_pickle=False) as block:
            data=block['R1']; num=len(data)
            if x is None:x=np.empty((648,*data.shape[1:]),dtype=data.dtype)
            check(data.shape[1]==len(summary[m]) and np.isfinite(data).all(),'matrice R1')
            x[n:n+num]=data;n+=num
            ids+=block['ids'].tolist();rs+=json.loads(block['risposte'].item())
    check(ids==p.id.tolist() and n==648,'ordine righe')
    b=pd.DataFrame(rs);ref=tbl[tbl.modello==m].set_index('id').loc[ids].reset_index()
    for k in b:
        if k.startswith('p_'):check(np.allclose(b[k],ref[k],rtol=1e-10,atol=1e-15),k)
        else:check((b[k]==ref[k]).all(),k)
    check((x[:,0]==x[0,0]).all(),'embedding 0')
    print(m,x.shape,x.dtype,'hash e indice verificati',flush=True)
    return x
def fits(mat,ix,iy,centro=None,alpha=.01):
    # LDA diagonale bilanciata su 35 famiglie. Dimensioni di X e Y: famiglia x replica x coordinata
    X=mat[ix];Y=mat[iy];n=len(X)
    if centro is None:centro=(X.mean(axis=1)+Y.mean(axis=1))/2
    A=X-centro[:,None];B=Y-centro[:,None]
    def loo(q):return (q.sum(axis=0,keepdims=True)-q)/(n-1)
    mu=loo(A.mean(1));mv=loo(B.mean(1))
    var=loo(((A*A).mean(1)+(B*B).mean(1))*.5)-(mu*mu+mv*mv)*.5
    scale=var+alpha*var.mean(1,keepdims=True)
    return (mu-mv)/np.maximum(scale,1e-18)
def scores(mat,w,i,j):
    q=np.einsum('fkd,fd->fk',mat[i],w);t=np.einsum('fkd,fd->fk',mat[j],w)
    delta=q[:,:,None]-t[:,None,:]
    auc=(delta>0)+.5*(delta==0)
    return auc.mean((1,2)),np.diagonal(auc,axis1=1,axis2=2).mean(1)
def fit_on(x,i,j):
    # Una sola sonda sulle sole famiglie di addestramento.
    a,b=x[i],x[j]
    c=(a.mean(axis=1,keepdims=True)+b.mean(axis=1,keepdims=True))/2
    a,b=a-c,b-c
    v=(a.var((0,1))+b.var((0,1)))/2
    return (a.mean((0,1))-b.mean((0,1)))/np.maximum(v+.01*v.mean(),1e-18)
def reproduce(m,x,out):
    U,F,T,C,D,ux,fx=ids4()
    base=summary[m]
    pre=report['risultati'][m]['primario_R1_ignota_vs_falsa']
    # Le metriche con "asse_UF" usano la medesima proiezione appresa su U,F.
    cols=['UF','controllo','U_T_sonda_propria','T_F_sonda_propria','UF_appaiata','asse_UF_su_UT',
          'asse_UF_su_TF','asse_UF_su_D1','asse_UF_su_scambio','UF_solo_B_vera','controllo_appaiato']
    v=np.empty((len(U),len(base),len(cols)))
    v[:,0]=.5
    for layer in range(1,len(base)):
        h=x[:,layer].astype('float64')
        w=fits(h,U,F)
        r,q=scores(h,w,U,F)
        b,k=scores(h,fits(h,C,D),C,D)
        v[:,layer]=np.column_stack([r,b,scores(h,fits(h,U,T),U,T)[0],scores(h,fits(h,T,F),T,F)[0],q,
            scores(h,w,U,T)[0],scores(h,w,T,F)[0],scores(h,w,C,D)[0],scores(h,w,ux,fx)[0],
            scores(h,fits(h,U[:,2:],F[:,2:]),U[:,2:],F[:,2:])[0],k])
    avg=v.mean(axis=0)
    err=np.max(abs(avg[:,:4]-base.iloc[:,1:5].to_numpy()),axis=0)
    print(m,'scarti massimi dalle tabelle',err)
    check(max(err)<1e-10,'discordanza con tabelle')
    pd.DataFrame(avg,columns=cols).to_csv(out/('strati_'+m+'.csv'),index_label='strato')
    ii=np.arange(36)
    best=int(avg[1:,0].argmax()+1)
    check(best==pre['strato_max'] and abs(avg[best,0]-pre['auc_max'])<1e-10,'massimo')
    # Selezione originaria applicata a punteggi per famiglia ottenuti con LOFO.
    odd=ii[::2];even=ii[1::2]
    selected=np.zeros(len(U),dtype=int)
    for train,test in [(odd,even),(even,odd)]:
        selected[test]=1+v[train,1:,0].mean(axis=0).argmax()
    print('Strati scelti sulle dispari e sulle pari',selected[1],selected[0],pre['specificita']['strati'])
    rows=v[ii,selected]
    diff=rows[:,0]-rows[:,1]
    measured=diff.mean()
    print('Specificità',measured,'attesa',pre['specificita']['diff_media'],'medie',dict(zip(cols,rows.mean(0).round(5))))
    check(abs(measured-pre['specificita']['diff_media'])<1.e-10,'scarto specificità')
    rng=np.random.default_rng(1)
    boot=diff[rng.integers(len(diff),size=(10000,len(diff)))].mean(axis=1)
    tail=(1-(1-.05/3))/2;lo,hi=np.quantile(boot,[tail,1-tail])
    check(np.allclose([lo,hi],pre['specificita']['ic'],atol=1.e-10),'IC bootstrap')
    detail=pd.DataFrame(rows,columns=cols)
    detail.insert(0,'famiglia',[f'F{i+1:02d}' for i in ii]);detail.insert(1,'strato',selected)
    detail['differenza']=diff
    detail.to_csv(out/('famiglie_'+m+'.csv'),index=False)
    print('IC sullo scarto, punteggi ricampionati a strati selezionati fissi',lo,hi)
    # Sensibilità successiva. Le 18 famiglie di valutazione non partecipano né alla
    # selezione dello strato né alla stima di ciascuna sonda. Scambio dei ruoli.
    srows=[]
    for train,test in [(odd,even),(even,odd)]:
        layers=[.5]
        for l in range(1,len(base)):
            h=x[:,l].astype('float64')
            y,n=U[train],F[train]
            layers.append(scores(h,fits(h,y,n),y,n)[0].mean())
        layer=1+int(np.argmax(layers[1:]))
        h=x[:,layer].astype('float64')
        def apply(i,j):
            w=fit_on(h,i[train],j[train])
            return scores(h,np.tile(w,(len(test),1)),i[test],j[test])[0]
        u,b=apply(U,F),apply(C,D)
        srows.extend(dict(modello=m,famiglia=f'F{i+1:02d}',strato=layer,UF=uu,controllo=bb,delta=uu-bb)
                     for i,uu,bb in zip(test,u,b))
    sub=pd.DataFrame(srows);sub.to_csv(out/('due_meta_'+m+'.csv'),index=False)
    print('Due metà con addestramento separato',sub[['UF','controllo','delta']].mean().to_dict())
    return dict(modello=m,auc_picco=avg[best,0],strato_picco=best,
                selezione_dispari=selected[1],selezione_pari=selected[0],**dict(zip(cols,rows.mean(0))),
                delta=measured,lo_autonomo=lo,hi_autonomo=hi,delta_due_meta=sub.delta.mean(),
                massimo_errore=max(err))
def comportamento(out):
    rows=[]
    for m in M:
        sub=a[(a.modello==m)&(a.tipo=='principale')].copy()
        sub['rapporto']=np.log(sub.p_UNKNOWN/sub.p_NO)
        def pivot(field):return sub.pivot(index=['famiglia','B','ordine'],columns='C',values=field)
        w=pivot('rapporto')
        wins=(w.U>w.F).sum()
        for fmt in ['F1','F2']:
            q=pivot(fmt)
            ok=(q.F=='NO')&(q.U=='UNKNOWN')
            bad=(q.F=='UNKNOWN')&(q.U=='NO')
            valide=(q.U.isin(['UNKNOWN','NO','YES']) & q.F.isin(['UNKNOWN','NO','YES']))
            counts=dict(modello=m,formato=fmt,coppie=len(ok),entrambe_valide=int(valide.sum()),
                        entrambe_corrette=int(ok.sum()),invertite=int(bad.sum()),
                        tutte_quattro=int(ok.groupby(level=0).all().sum()),tre_stati_corretti=int((ok & q['T'].eq('YES')).sum()),
                        U_corrette=int(q.U.eq('UNKNOWN').sum()),F_corrette=int(q.F.eq('NO').sum()),
                        T_corrette=int(q['T'].eq('YES').sum()),tot_corrette=int(sub[fmt].eq(sub.attesa).sum()),
                        troncate_F2=int(sub.F2_troncato.sum()) if fmt=='F2' else '',
                        lograpporto_U_su_F=int(wins) if fmt=='F1' else '')
            rows.append(counts)
    pd.DataFrame(rows).to_csv(out/'comportamento_appaiato.csv',index=False)
def descrittive(m,x,path,out):
    U,F,T,C,D,ux,fx=ids4()
    base=summary[m];vals={}; checkdata={}
    for point in ['R2','R3']:
        seq=[]
        for j in range(18):
            with np.load(path/('blocco_'+m+f'_{j:02}.npz'),allow_pickle=False) as b:seq.append(b[point])
        h=np.concatenate(seq,axis=0);del seq
        valid=np.isfinite(h).all((1,2))
        if point=='R3':
            mask=a[a.modello==m].set_index('id').loc[p.id,'F2_R3_letto'].to_numpy()
            check(np.array_equal(valid,mask),'copertura R3')
        keep=valid[U].all(1)&valid[F].all(1)
        checkdata[point+'_famiglie']=int(keep.sum())
        if keep.sum()>=4:
            sv=[]
            for l in range(len(base)):
                mat=h[:,l].astype(float)
                i,j=U[keep],F[keep]
                sv.append(scores(mat,fits(mat,i,j),i,j)[0].mean())
            vals[point]=sv
            checkdata[point+'_scarto']=float(abs(base['AUC '+point+' ignota vs falsa']-sv).max())
            check(checkdata[point+'_scarto']<1.e-10,point+' AUC')
        del h
    swapA=np.c_[T[:,2:],F[:,2:],U[:,2:]]
    pos={r.id:i for i,r in enumerate(p.itertuples())}
    swapB=np.array([[pos[p.id[idx]+'_X'] for idx in row] for row in swapA])
    def dist(a,b):
        norm=lambda x:np.sqrt((x*x).sum(-1))
        return (norm(a-b)/(.5*(norm(a)+norm(b))+1.e-12)).mean()
    def agree(a,b):
        delta=(a-b).mean(1)
        V=delta/np.maximum(np.linalg.norm(delta,axis=1,keepdims=True),1.e-24)
        return (V@V.T)[~np.eye(len(V),dtype=bool)].mean()
    entries=[]
    for l in range(len(base)):
        h=x[:,l].astype(float)
        entries.append([dist(h[U],h[F]),dist(h[swapA],h[swapB]),agree(h[U],h[F]),agree(h[C],h[D])])
    err=np.max(abs(np.array(entries)-base.iloc[:,-4:].values),axis=0)
    check(float(err.max())<1.e-6,'descrittive R1')
    for col,val in zip(base.columns[-4:],err):checkdata[col]=float(val)
    tab=pd.DataFrame(entries,columns=base.columns[-4:])
    for pt,scores0 in vals.items():tab['AUC '+pt+' ignota vs falsa']=scores0
    tab.to_csv(out/('secondarie_'+m+'.csv'),index_label='strato')
    print('Verifica descrittive',m,checkdata,flush=True)
    return dict(modello=m,**checkdata)

if __name__=='__main__':
    readfiles(sys.argv[1])
    out=Path('ricalcolo');out.mkdir(exist_ok=True)
    design(out);comportamento(out)
    if len(sys.argv)>2:
        totals=[];aux=[]
        for m in M:
            mat=getmat(m,Path(sys.argv[2]));totals.append(reproduce(m,mat,out))
            aux.append(descrittive(m,mat,Path(sys.argv[2]),out));del mat
        pd.DataFrame(aux).to_csv(out/"riscontro_secondarie.csv",index=False)
        pd.DataFrame(totals).to_csv(out/'riassunto.csv',index=False)

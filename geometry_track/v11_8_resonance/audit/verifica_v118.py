"""Verifica indipendente delle tabelle v11.8. Non carica il modello e non richiede Drive."""
import sys, argparse, io, hashlib, json, zipfile, ast, base64
from pathlib import Path
import numpy as np
import pandas as pd

TEST = ['pendenza_ID', 'media_ID', 'ID20_meno_ID2', 'pendenza_IM', 'pendenza_I', 'interazione_UP', 'pendenza_p1_NO_ID']
LIV = [2, 5, 10, 20]
def sha(b):
    return hashlib.sha256(b).hexdigest()

def controlla(ok, testo):
    if not ok:
        raise ValueError(testo)

def carica(path, originale=False):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        controlla(len(names)==len(set(names)) and z.testzip() is None, 'Errore ZIP')
        data={name:z.read(name) for name in names}
    man=json.loads(data['SHA256.json'])
    controlla(set(man)==set(names)-{'SHA256.json'},'Copertura hash')
    controlla(all(sha(data[k])==v for k,v in man.items()),'Hash diversi')
    if originale:
        controlla(sha(data['protocollo.json'])[:16]=='65228108de6e6d42','Piano inatteso')
    return data

def csv(d,f):
    return pd.read_csv(io.BytesIO(d[f+'.csv']),float_precision='round_trip')

def test(mat,seed,boot,nmc):
    # Le colonne si riferiscono agli esiti. La stessa riga contiene tutti gli esiti di una storia.
    v=mat.to_numpy(dtype=float)
    n=len(v)
    g=np.random.default_rng(seed)
    idx=g.integers(n,size=(boot,n))
    interv=np.percentile(np.mean(v[idx],axis=1),[2.5,97.5],axis=0)
    # Test a due code. La permutazione agisce su intere storie.
    segni=2*g.integers(2,size=(nmc,n))-1
    rep=np.abs(segni@v/n)
    medie=v.mean(0)
    p=(1+(rep >= np.abs(medie)-1e-14).sum(0))/(nmc+1.)
    # Holm fra i sei secondari, escluso il primario.
    adjusted=p.copy()
    last=0.
    for j,k in enumerate(sorted(range(1,len(p)),key=lambda i:p[i])):
        last=min(1.,max(last,(len(p)-1-j)*p[k]))
        adjusted[k]=last
    return pd.DataFrame({'n':n,'media':medie,'mediana':np.median(v,axis=0),
                         'IC95_inf':interv[0],'IC95_sup':interv[1],'p_due_code':p,'p_decisione':adjusted},
                         index=pd.Index(mat.columns,name='test'))

def linee(q,col='S',ordine=None,verso=None):
    if ordine is not None:q=q[q.ordine==ordine]
    if verso is not None:q=q[q.verso==verso]
    g=q[q.k.isin(LIV)].groupby(['storia','k','braccio'])[col].mean()
    return [g.unstack('braccio')[k].unstack('k')[LIV] for k in ('ignota','determinata','mescolata')]

def slope(df):
    # Regressione con intercetta, una storia per colonna nel sistema lineare.
    x=np.log2(LIV)
    beta=np.linalg.lstsq(np.c_[np.ones(4),x],df.to_numpy().T,rcond=None)[0]
    return pd.Series(beta[1],index=df.index)

def ricostruisci(s,y):
    # Il calcolo parte da C, CTRL e dalle probabilità individuali, senza usare i riepiloghi.
    t=s[s.strato.between(21,36)]
    I,D,M=linee(t)
    gap=I-D
    u,du,_=linee(t,ordine='U')
    p,dp,_=linee(t,ordine='P')
    prob_i,prob_d,_=linee(y,col='p1_NO')
    l=pd.concat([slope(gap),gap.mean(axis=1),gap[20]-gap[2],slope(I-M),slope(I),
                 slope((u-du)-(p-dp)),slope(prob_i-prob_d)],axis=1)
    l.columns=TEST
    for et,seq in [('D',D),('M',M),('ID_U',u-du),('ID_P',p-dp)]:
        l['pendenza_'+et]=slope(seq)
    for var in ['C','CTRL']:
        a,b,_=linee(t,col=var)
        l['pendenza_'+var+'_ID']=slope(a-b)
    return l.sort_index()

def run(args):
    d=carica(args.file,True)
    audit={'zip_sha256':sha(args.file.read_bytes()),'voci_verificate':len(d)-1,
           'numpy':np.__version__,'pandas':pd.__version__,'python':sys.version.split()[0]}
    pr=json.loads(d['protocollo.json'])
    es=json.loads(d['esito.json'])
    plan=sha(d['protocollo.json'])[:16]
    ids=pr['storie']
    pil=pr['pilota']
    controlla(es['stato']=='COMPLETO_66' and es['piano']==plan and es['incluse']==sorted(ids),'Coorte non completa')
    controlla(len(set(ids))==len(ids)==66 and not set(ids)&set(pr['train_B']),'Separazione campioni')
    b=np.load(io.BytesIO(d['asse_B.npy']),allow_pickle=False)
    audit['sha256_asse_B']=sha(b.astype('<f8').tobytes())
    controlla(b.shape==(36,4096) and audit['sha256_asse_B']==pr['fonti']['asse_B'],'Asse diverso')
    np.testing.assert_allclose(np.linalg.norm(b,axis=1),1.,atol=1e-12,rtol=0.)
    s=csv(d,'strati')
    y=csv(d,'primo_token')
    r=csv(d,'riferimento').set_index('storia').sort_index()
    blocchi=json.loads(d['blocchi.json'])
    # 23 contesti per storia. 6 varianti per contesto. 2 contrasti per ciascuno dei 36 strati.
    base=['storia','k','braccio','verso','ordine']
    ch={ (i,k,a,v,o) for i in ids for k,v,a in pr['condizioni'] for o in ('U','P') }
    attesi={(*key,var) for key in ch for var in pr['ordine_target'][key[-1]]}
    controlla(len(y)==9108 and set(y[base+['variante']].itertuples(index=False,name=None))==attesi,'Richieste')
    controlla(y.sha_token.nunique()==len(y) and y.groupby(['storia','k']).n_token.nunique().eq(1).all(),'Token o lunghezze')
    controlla(y[['p1_NO','p1_UNKNOWN','p1_YES','p1_max']].apply(lambda x:x.between(0,1).all()).all(),'Probabilità')
    controlla(y[y.k==0].primo.eq('NO').all(),'Primi token di riferimento')
    for tok,cod in [('NO',8996),('YES',14004),('UNKNOWN',51378)]:
        controlla(((y.primo_id==cod)==(y.primo==tok)).all(),'ID del primo token')
    controlla(len(s)==109296 and not s.duplicated(base+['strato']).any() and set(s[base].itertuples(index=False,name=None))==ch
              and set(s.strato)==set(range(1,37)),'Matrice degli strati incompleta')
    controlla(np.isfinite(s[['C','CTRL','S']]).all().all(),'Misure mancanti')
    audit['max_errore_S']=float((s.C-s.CTRL-s.S).abs().max())
    controlla(audit['max_errore_S']<1e-12,'S diverso da C meno CTRL')
    s['S']=s.C-s.CTRL
    nrich=y.groupby(['storia','k']).size().to_dict()
    controlla(len(blocchi)==len(nrich)==396 and {(x['storia'],x['k']):x['richieste'] for x in blocchi}==nrich,'Ricevute incomplete')
    controlla(len({x['sha256'] for x in blocchi})==396 and all(x['piano']==plan and x['ambiente']['revisione']==pr['revisione'] for x in blocchi),'Ricevute anomale')
    audit.update(storie=len(ids),righe_strato=len(s),richieste=len(y),ricevute=len(blocchi),piano=plan,
                 ambienti=len({json.dumps(x['ambiente'],sort_keys=True) for x in blocchi}),
                 limite='Controllate le tabelle e le ricevute. Stati e sequenze integrali su Drive non riletti.')
    t=s[s.strato.between(21,36)]
    orig=t[t.k==0].groupby(['storia','ordine']).S.mean().unstack()
    audit['max_errore_riferimento']=max(float((orig[o]-r['rif_'+o]).abs().max()) for o in ('U','P'))
    controlla(audit['max_errore_riferimento']<pr['tol_verifica_rif'],'Riferimento')
    if args.notebook:
        # Legge il solo letterale base64. Nessuna esecuzione delle celle del notebook.
        nb=json.loads(args.notebook.read_bytes())
        cella=next(''.join(i['source']) for i in nb['cells'] if i['cell_type']=='code' and 'PACK=base64.b64decode(' in ''.join(i['source']))
        node=next(i for i in ast.parse(cella).body if isinstance(i,ast.Assign) and getattr(i.targets[0],'id',None)=='PACK')
        raw=base64.b64decode(ast.literal_eval(node.value.args[0]),validate=True)
        controlla(sha(raw)==pr['hash_dati'],'Archivio incorporato diverso')
        with np.load(io.BytesIO(raw),allow_pickle=False) as npz:
            dataset=json.loads(npz['protocollo'].tobytes())
            controlla(np.array_equal(npz['B'],b),'Asse del notebook diverso')
        for row in y[y.k==0].itertuples():
            tokens=dataset['storie'][str(row.storia)]['target'][row.variante]['ids']
            controlla(sha(json.dumps(tokens,separators=(',',':')).encode())==row.sha_token,'Prompt storico diverso')
        audit['hash_input_di_riferimento_verificati']=int((y.k==0).sum())
    if args.piano:
        pl=carica(args.piano)
        controlla(pl['protocollo.json']==d['protocollo.json'],'Piano cambiato')
        camp=csv(pl,'campione').set_index('storia').sort_index()
        pd.testing.assert_frame_equal(camp,r[camp.columns],check_exact=True)
        audit['piano_CPU_identico']=True
    if args.pilota:
        pilota=carica(args.pilota,True)
        controlla(json.loads(pilota['blocchi.json'])==[x for x in blocchi if x['storia'] in pil],'Ricevute pilota cambiate')
        for f,keys in [('strati',base+['strato']),('primo_token',base+['variante'])]:
            a=csv(d,f)
            pd.testing.assert_frame_equal(a[a.storia.isin(pil)].set_index(keys).sort_index(),
                                          csv(pilota,f).set_index(keys).sort_index(),check_exact=True)
        audit['pilota_invariato']=True
    if args.v1171:
        controlla(sha(args.v1171.read_bytes())==pr['fonti']['v1171'],'Archivio v11.7.1 diverso')
        v=carica(args.v1171)
        with np.load(io.BytesIO(v['assi.npz']),allow_pickle=False) as x:
            controlla(np.array_equal(x['B'],b),'Asse v11.7.1 diverso')
        storico=csv(v,'storie').set_index('storia').sort_index()
        controlla(list(storico.index)==ids,'Storie storiche diverse')
        for o in ['U','P']:np.testing.assert_allclose(storico['B_'+o],r['rif_'+o],rtol=0.,atol=1e-12)
        controlla((storico.anomalia==r.anomalia).all(),'Casi sensibili diversi')
        audit['asse_e_riferimenti_v1171_verificati']=True
    l=ricostruisci(s,y)
    pre=csv(d,'pendenze').set_index('storia').sort_index()
    audit['max_errore_pendenze']=float((l-pre[l.columns]).abs().max().max())
    controlla(audit['max_errore_pendenze']<1.e-12,'Pendenze diverse')
    param=[pr['seed'],pr['bootstrap'],pr['segni']]
    ric=test(l[TEST],*param)
    exp=csv(d,'test').set_index('test')
    np.testing.assert_allclose(ric.to_numpy(),exp.loc[TEST,ric.columns].to_numpy(),rtol=0,atol=1e-12)
    audit['test_riprodotti']=len(ric)
    audit['max_errore_p']=float((ric.p_decisione-exp.p_decisione).abs().max())
    # Esplorativo. Questi controlli non cambiano la famiglia di test del protocollo.
    sens=[]
    for tag,a in [('coorte_primaria',l.pendenza_ID),('senza_pilota',l.drop(index=pil).pendenza_ID)]:
        tmp=test(a.to_frame('pendenza_ID'),*param)
        tmp.index=[tag]
        sens.append(tmp)
    extra=pd.concat(sens)
    extra.index.name='analisi'
    I,D,M=linee(t)
    audit['corr_pendenze_I_D']=float(l.pendenza_I.corr(l.pendenza_D))
    audit['corr_pendenze_I_M']=float(l.pendenza_I.corr(l.pendenza_M))
    audit['corr_pendenze_D_M']=float(l.pendenza_D.corr(l.pendenza_M))
    audit['stesso_segno_I_D']=int((l.pendenza_I*l.pendenza_D>0).sum())
    audit['positive_ID']=int((l.pendenza_ID>0).sum())
    audit['negative_ID']=int((l.pendenza_ID<0).sum())
    # I confronti descrittivi a singolo livello mantengono le coppie per storia.
    q=I-D
    bs=np.random.default_rng(pr['seed']).integers(0,len(ids),size=(pr['bootstrap'],len(ids)))
    lo,hi=np.percentile(q.to_numpy()[bs].mean(axis=1),[2.5,97.5],axis=0)
    prof=pd.DataFrame({'I':I.mean(),'D':D.mean(),'M':M.mean(),'I_meno_D':q.mean(),
                       'IC95_puntuale_inf':lo,'IC95_puntuale_sup':hi,'I_positivo':(I>0).sum(),'D_positivo':(D>0).sum()})
    prof.index.name='k'
    sola=t[t.k==1].groupby('storia').S.mean()
    audit['S_sola']=float(sola.mean())
    audit['S_storico']=float(orig.mean().mean())
    audit['sole_positive']=int((sola>0).sum())
    audit['pendenza_I']=float(l.pendenza_I.mean())
    audit['pendenza_D']=float(l.pendenza_D.mean())
    audit['pendenza_M']=float(l.pendenza_M.mean())
    audit['I20_inferiore_sola']=int((I[20]<sola).sum())
    prof['I_meno_sola']=I.mean()-sola.mean()
    prof['D_meno_sola']=D.mean()-sola.mean()
    by=y.groupby(['k','braccio','primo']).size().unstack(fill_value=0)
    by['totale']=by.sum(axis=1)
    by['frazione_NO']=by.NO/by.totale
    paired=y[y.k>1].pivot(index=['storia','k','verso','ordine','variante'],columns='braccio',values='primo_id')
    eq=paired.determinata==paired.ignota
    audit['coppie_token']=len(eq)
    audit['stesso_primo_token']=int(eq.sum())
    audit['quota_stesso_primo_token']=float(eq.mean())
    l=l.join(r[['forma','anomalia','NO_fisso','gruppo_D','ordine_domanda']])
    l['pilota']=l.index.isin(pil)
    l['sola']=sola
    for lab,tab in [('I',I),('D',D),('M',M),('ID',q)]:
        for k in LIV:l[f'{lab}_{k}']=tab[k]
    args.out.mkdir(exist_ok=True,parents=True)
    for name,tab in [('test_ricostruiti',ric),('sensibilita_pilota',extra),('profilo_21_36',prof),('storie_66',l),('primi_token',by)]:
        tab.to_csv(args.out/(name+'.csv'),lineterminator='\n')
    (args.out/'audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    for item in (audit,ric,extra,prof):print(item)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('file',type=Path,help='ZIP COMPLETO_66 della v11.8')
    a.add_argument('--pilota',type=Path,help='ZIP PILOTA_4')
    a.add_argument('--notebook',type=Path,help='Notebook originale v11.8. Verifica gli input storici senza eseguire le celle')
    a.add_argument('--piano',type=Path,help='ZIP Piano_CPU')
    a.add_argument('--v1171',type=Path,help='ZIP v11.7.1 con assi.npz')
    a.add_argument('--out',type=Path,default=Path('ricalcolo'))
    run(a.parse_args())

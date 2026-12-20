"""Verifica indipendente dei dati esportati da IndetBench 11.9. Servono numpy e pandas.
Uso    python verifica.py percorso.zip destinazione
"""
from pathlib import Path
from itertools import permutations, combinations
import hashlib, io, json, math, sys, zipfile
import numpy as np
import pandas as pd
def sha(x): return hashlib.sha256(x).hexdigest()
def canon(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def check(ok,note):
    if not ok: raise ValueError(note)
def same(a,b,tol=1.e-10):
    a,b=np.asarray(a,dtype='float64'),np.asarray(b,dtype='float64')
    np.testing.assert_allclose(a,b,rtol=tol,atol=tol,equal_nan=True)
    return float(np.nanmax(abs(a-b)))
def checkpairs(t,seq):
    actual=set(map(tuple,t[['primo','secondo']].values))
    check(len(t)==len(actual) and actual==set(combinations(seq,2)),'Combinazioni mancanti o duplicate')
def audit(path,dest):
    dest.mkdir(exist_ok=True,parents=True)
    def save(x,name):x.to_csv(dest/(name+'.csv'),index=False,float_format='%.12g')
    H=sha(path.read_bytes())
    check(H=='1788d42f0e39fe5cf8e293cc2fe13bde70b39625e2ec802df69eb4346963d8bf','Occorre il file della sessione 18 dicembre 2026')
    z=zipfile.ZipFile(path)
    def meta(n):return json.loads(z.read(n+'.json'))
    def read(n):return pd.read_csv(z.open(n+'.csv'),dtype={'maschera':str},float_precision='round_trip')
    hashes=meta('SHA256')
    check(len(hashes)==23 and len(z.namelist())==24 and set(z.namelist())==set(hashes)|{'SHA256.json'},'Manifesto incompleto')
    check(z.testzip() is None and all(sha(z.read(k))==v for k,v in hashes.items()),'Verifica CRC o SHA-256 fallita')
    e,protocol,blocks,token,stims=map(meta,['esito','protocollo','blocchi','token','stimoli'])
    seq=[''.join(t) for k in range(1,6) for t in permutations('ABCDE',k)]
    chosen=[''.join(t) for k in range(1,6) for t in combinations('ABCDE',k)]
    check(e['completo'] and not e['mancanti'] and protocol['ordini']==seq and e['piano']==hashes['protocollo.json'][:16]=='5ce559dd662b70d3','Piano non allineato')
    B=np.load(io.BytesIO(z.read('asse_B.npy')),allow_pickle=False)
    check(B.shape==(36,4096) and sha(B.astype('<f8').tobytes())==e['sha256_asse']==protocol['asse']==stims['hash_asse'],'Asse B diverso')
    same(np.linalg.norm(B,axis=1),np.ones(36))
    s,d,s5,answers,da,g5,inv,g,st,dets,a,b=map(read,['strati','ordini','cinquina','risposte','diadi','angoli_120','inversioni','confronti_insiemi','insiemi','ordini_dettaglio','fasce','insiemi_dettaglio'])
    # Ricostruzione delle sequenze di token salvate, senza usare il modello.
    check(len(blocks)==100 and len({i['id'] for i in blocks})==100 and len(answers)==answers.sha256.nunique()==25320,'Richieste incomplete')
    ix=0
    check(sorted(w for rec in blocks for w in rec['ordini'])==sorted(seq),'Ordini nella ricevuta')
    for rec in blocks:
        ck=[(w,q,i) for w in rec['ordini'] for q in ['TU','TP','LU','LP'] for i in range(2**len(w))]
        check(sha(canon(ck))==rec['chiavi'] and rec['n']==len(ck) and rec['piano']==e['piano'] and rec['token_sha256']==hashes['token.json'],'Identità dei blocchi')
        for j,((w,q,i),row) in enumerate(zip(ck,answers.iloc[ix:ix+len(ck)].itertuples())):
            mask=format(i,'0%db'%len(w))[::-1]
            check((row.blocco,row.riga,row.ordine,row.domanda+row.fatti,row.m,row.maschera)==(rec['id'],j,w,q,i,mask),'Maschera o ordine diverso')
            ids=token['inizio']+[t for name,bit in zip(w,mask) for t in token['pezzi'][name+q+bit]]+token['fine']
            check(row.n_token==len(ids) and sha(np.array(ids,dtype='<i4').tobytes())==row.sha256,'Differenza negli ID dei token')
        ix+=len(ck)
    check(ix==25320,'Numero di prompt')
    check(len(d)==len(set(d.ordine))==325 and set(d.ordine)==set(seq) and len(st)==31 and st.completo.all(),'Copertura')
    checkpairs(da,seq[5:25]);checkpairs(g5,seq[-120:])
    check(len(inv)==160 and (inv.secondo==inv.primo.str[::-1]).all() and set(inv.primo)|set(inv.secondo)==set(seq[5:]),'Inversioni')
    for df in (d,s):
        check(df.ordine.str.len().eq(df.k).all() and df.ordine.apply(lambda x:''.join(sorted(x))).eq(df.insieme).all(),'Etichetta delle sequenze')
    check(len(s)==46800 and not s.duplicated(['ordine','domanda','fatti','strato']).any() and set(s.ordine)==set(seq) and set(s.strato)==set(range(1,37)) and set(s.domanda)==set('TL') and set(s.fatti)==set('UP'),'Strati')
    numeri=s.columns[6:].tolist()
    for c in numeri:
        missing=(s.k==1) if c in ['norma_pura','B_pura'] else np.zeros(len(s),bool)
        check(np.array_equal(~np.isfinite(s[c]),missing),'Dati mancanti in '+c)
    err={}
    for m in ['pos','somma']:
        err['scarto_'+m]=same(s['rel_'+m],s['residuo_'+m]/(s.norma_F+s['norma_'+m]))
        n1,n2=s.norma_F,s['norma_'+m]
        same(np.cos(np.deg2rad(s['angolo_'+m])),(n1*n1+n2*n2-s['residuo_'+m]**2)/(2*n1*n2))
    same(s.proiezione_B-s.B_pos,s.B_residuo)
    same(s.proiezione_B/s.norma_F,s.coseno_B)
    same(s.loc[s.k==2,'norma_pura'],s.loc[s.k==2,'residuo_pos'])
    same(s.loc[s.k==2,'B_pura'],s.loc[s.k==2,'B_residuo'])
    # Ricostruzione di tutte le medie scalari da strati.csv
    def confronto(df,tab,keys,cols):
        x=df.set_index(keys)[cols].sort_index()
        y=tab.set_index(keys)[cols].sort_index()
        check(x.index.equals(y.index) and not x.index.duplicated().any(),'Indici differenti')
        return same(x,y)
    for fascia,lo,hi in [('1-20',1,20),('21-36',21,36),('1-36',1,36)]:
        v=s[s.strato.between(lo,hi)]
        for table,keys in [(a,['ordine','domanda','fatti']),(dets,['ordine','domanda']),(b,['insieme','domanda'])]:
            tab=table[table.fascia==fascia]
            err[fascia+'_'+'_'.join(keys)]=confronto(v.groupby(keys,as_index=False)[numeri].mean(),tab,keys,numeri)
    last=s[s.strato>=21]
    by=last.groupby(['ordine','domanda'])[numeri].mean().unstack()
    by.columns=[i+'_'+j for i,j in by.columns]
    for c in d.columns:
        if c.startswith('delta_'): by[c]=by[c[6:]+'_T']-by[c[6:]+'_L']
    err['ordini']=confronto(by.reset_index(),d,['ordine'],by.columns)
    err['cinquina']=confronto(d[d.k==5],s5,['ordine'],by.columns)
    err['insiemi']=confronto(d.groupby('insieme',as_index=False)[list(st.columns[2:-3])].mean(),st,['insieme'],list(st.columns[2:-3]))
    for row in st.itertuples():
        check(row.ordini==row.totale==math.factorial(row.k),'Copertura per insieme')
    for table,k in [(da,2),(g5,5)]:
        cols=['angolo_F_T','angolo_F_L','angolo_R_T','angolo_R_L']
        confronto(inv[inv.k==k],table[table.primo==table.secondo.str[::-1]],['primo','secondo'],cols)
    # Vettori medi disponibili per T. Controllo delle proiezioni e delle geometrie tra insiemi.
    with np.load(io.BytesIO(z.read('firme_medie.npz')),allow_pickle=False) as npz:
        check(npz['insiemi'].tolist()==chosen and npz['fatti'].tolist()==['U','P'] and npz['quantita'].tolist()==['F','R'] and npz['strati'].tolist()==list(range(21,37)),'Etichette delle firme')
        V=npz['vettori'].astype(float)
    check(V.shape==(31,2,2,16,4096) and np.isfinite(V).all(),'Dimensioni o valori delle firme')
    voi={w:V[i] for i,w in enumerate(chosen)}
    def norm(x):return np.linalg.norm(x,axis=-1)
    def scalar(x,y):return np.einsum('...i,...i->...',x,y)
    ratios=[]
    errors=[]
    for name in chosen:
        mat=voi[name]
        vv=last[(last.insieme==name)&(last.domanda=='T')].copy()
        vv['F2']=vv.norma_F**2
        vv['R2']=vv.residuo_pos**2
        avg=vv.groupby(['fatti','strato']).mean(numeric_only=True)
        def arr(col):return avg[col].unstack().loc[['U','P']].to_numpy()
        errors.append(same(scalar(mat[:,0],B[20:]),arr('proiezione_B'),1.e-6))
        errors.append(same(scalar(mat[:,1],B[20:]),arr('B_residuo'),1.e-6))
        summ=sum(voi[letter][:,0] for letter in name)
        errors.append(same(scalar(summ,B[20:]),arr('B_somma'),1.e-6))
        same(norm(summ),arr('norma_somma'),1.e-6)
        for j,field in enumerate(['F2','R2']):
            if len(name)==1 and j==1:continue
            base=arr(field)
            frac=norm(mat[:,j])**2/base
            check(np.all((frac>=0)&(frac<1+1.e-6)),'Rapporto delle norme fuori dominio')
            ratios.append(dict(insieme=name,k=len(name),ordini=math.factorial(len(name)),misura='FR'[j],
                            media_quote=frac.mean(),U=frac[0].mean(),P=frac[1].mean(),senza_36=frac[:,:15].mean(),
                            quota_aggregata=(norm(mat[:,j])**2).sum()/base.sum()))
    err['proiezioni_da_medie_float32']=max(errors)
    check(set(zip(g.primo,g.secondo))=={(i,j) for i,j in combinations(chosen,2) if len(i)==len(j)} and len(g)==110,'Confronti tra insiemi')
    a1=[]
    for row in g.itertuples():
        for j,lab in enumerate('FR'):
            if j and row.k==1:continue
            x,y=voi[row.primo][:,j],voi[row.secondo][:,j]
            angle=np.rad2deg(np.arccos(np.clip(scalar(x,y)/norm(x)/norm(y),-1,1))).mean()
            a1.append(same(angle,getattr(row,'angolo_'+lab+'_T'),1.e-6))
            same((norm(x-y)/(norm(x)+norm(y))).mean(),getattr(row,'dist_'+lab+'_T'),1.e-6)
    err['angoli_da_medie_float32']=max(a1)
    save(pd.DataFrame(ratios),'quota_media_vettoriale')
    measures=['rel_somma_T','rel_somma_L','rel_pos_T','rel_pos_L','delta_rel_pos','fuori_span_T','fuori_span_L','norma_pura_T','norma_pura_L','angolo_somma_T','angolo_pos_T','proiezione_B_T','proiezione_B_L','coseno_B_T','coseno_B_L']
    out=d.groupby('k')[measures].mean()
    out.insert(0,'n_ordini',d.groupby('k').size())
    for arm in 'TL':out['norma_pura_scalata_'+arm]=out['norma_pura_'+arm]/np.sqrt(2.**out.index)
    save(out.reset_index(),'progressione')
    sel=d.set_index('ordine').loc[seq[:25]+['ABC','ABCD','ABCDE','EDCBA']]
    save(sel.reset_index(),'singole_diadi_esempi')
    save(da,'angoli_diadi')
    split=last.groupby(['ordine','domanda','fatti'])[numeri].mean().unstack(['domanda','fatti'])
    split.columns=['_'.join(q) for q in split.columns]
    split.insert(0,'k',split.index.str.len())
    for m in ['rel_pos','proiezione_B','coseno_B','norma_pura']:
        for f in 'UP':split['delta_'+m+'_'+f]=split[m+'_T_'+f]-split[m+'_L_'+f]
    save(split.reset_index(),'ordini_U_P')
    save(split.groupby('k').mean().reset_index(),'medie_U_P')
    # Ogni prefisso è acquisito in una conversazione autonoma, poi allineato per ordine.
    tab=d.set_index('ordine')
    paths=pd.DataFrame({'ordine':seq[-120:]})
    for key in ['rel_pos_T','rel_pos_L','rel_somma_T','rel_somma_L','proiezione_B_T','B_somma_T']:
        vals=np.array([[tab.at[w[:j],key] for j in range(1,6)] for w in paths.ordine])
        for j in range(5):paths[key+'_'+str(j+1)]=vals[:,j]
        paths['crescente_'+key]=(np.diff(vals,axis=1)>0).all(axis=1)
    save(paths,'percorsi_120')
    g5['posizioni_uguali']=[sum(i==j for i,j in zip(x,y)) for x,y in zip(g5.primo,g5.secondo)]
    g5['inversioni_Kendall']=[sum(x.index(i)>x.index(j) for h,i in enumerate(y) for j in y[h+1:]) for x,y in zip(g5.primo,g5.secondo)]
    for key in ['posizioni_uguali','inversioni_Kendall']:
        gg=g5.groupby(key)
        means=gg[['angolo_F_T','angolo_F_L','angolo_R_T','angolo_R_L']].mean()
        means.insert(0,'confronti',gg.size())
        save(means.reset_index(),'angoli_per_'+key)
    perlayer=s.groupby(['k','strato','domanda'])[['rel_pos','rel_somma','angolo_pos','proiezione_B','coseno_B','norma_pura']].mean()
    save(perlayer.reset_index(),'profilo_strati')
    check((answers.primo_id==stims['labels']['NO'][0]).eq(answers.primo=='NO').all(),'Token NO')
    save(answers.groupby([answers.ordine.str.len().rename('k'),'domanda','primo','primo_id']).size().rename('n').reset_index(),'primo_token')
    audit=dict(file=path.name,sha256=H,hash_verificati=len(hashes),escluso='SHA256.json',CRC='ok',
        piano=e['piano'],ordini=len(seq),insiemi=len(chosen),blocchi=len(blocks),input_verificati=ix,
        token_input=int(answers.n_token.sum()),righe_strati=len(s),angoli_diadi=len(da),angoli_cinquina=len(g5),
        ambienti=list({sha(canon(q['ambiente'])):q['ambiente'] for q in blocks}.values()),
        secondi_nei_blocchi=sum(q['secondi'] for q in blocks),inizio_ricevute=blocks[0]['utc'],fine_ricevute=blocks[-1]['utc'],
        proiezioni_per_insieme=31*2*16,confronti_insiemi_T=len(g),errori_assoluti_massimi=err,
        percorsi_crescenti={k:int(paths[k].sum()) for k in paths if k.startswith('crescente')},
        limiti='Mancano i 100 blocchi di stati individuali. Sono verificati dati presenti, coerenza interna e hash. Nessuna nuova inferenza o ricostruzione integrale dalle attivazioni.')
    (dest/'verifica.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Audit completato',audit['piano'],len(seq),'sequenze',ix,'input')
if __name__=='__main__':
    check(len(sys.argv)==3,'Uso    python verifica.py archivio.zip cartella_di_destinazione')
    audit(Path(sys.argv[1]),Path(sys.argv[2]))

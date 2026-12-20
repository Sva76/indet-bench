"""Verifica v12.0. Avviare con Python e numpy, pandas. Il file di input resta in sola lettura."""
from pathlib import Path
import numpy as np,pandas as pd,zipfile,hashlib,json,gzip,io,re,sys
from itertools import permutations
from collections import Counter
ROOT_HASH='0bc9e966bb243536d5ed7ad4e971d7d60a277b143818f90f4fd1e6b3d298473d'
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
def check(c,msg):
    if not c:raise ValueError(msg)
def same(a,b,t=2e-12):
    a,b=np.asarray(a,float),np.asarray(b,float)
    np.testing.assert_allclose(a,b,rtol=0,atol=t,equal_nan=False)
    return float(abs(a-b).max())
def comp(x,y,keys,fields):
    a=x.set_index(keys)[fields].sort_index()
    b=y.set_index(keys)[fields].sort_index()
    check(a.index.equals(b.index) and a.index.is_unique,'Indici non allineati')
    return same(a,b)
def surface(text):
    # Nessuna etichetta, maschera, asse, probabilità o parola di polarità in ingresso.
    lines=text.splitlines()
    subj=lines[-2].split()[1]
    facts=[];rules=[]
    for line in lines[:-2]:
        match=re.fullmatch(r'(\w+) (?:belongs|does not belong) to the (\w+) group\.',line) or re.fullmatch(r'(\w+) is (?:not )?a member of group (\w+)\.',line)
        if match:
            if match[1]==subj:facts.append(match[2])
        else:rules.append(line)
    check(facts,'Manca un fatto sul soggetto')
    names=set(re.findall(r'\w+',' '.join(rules)))
    return sorted(set(facts)),sorted(set(facts)&names)
def exact(t):
    # Distribuzione esatta di una somma di conteggi su scelte equiprobabili indipendenti per famiglia.
    q=np.array([1.])
    integers=np.rint(t).astype(int)
    same(t,integers)
    for r in integers:q=np.convolve(q,np.bincount(r)/r.size)
    same(q.sum(),1.)
    return float(q[integers[:,0].sum():].sum())
def holm(p):
    ii=np.argsort(p)
    ans=np.zeros(2)
    ans[ii]=np.minimum(1,np.maximum.accumulate(np.array(p)[ii]*[2,1]))
    return ans
def main(src,out):
    out.mkdir(exist_ok=True,parents=True)
    check(sha(src.read_bytes())==ROOT_HASH,'Serve lo ZIP originale IndetBench v12.0 da 66 famiglie del 18 dicembre 2026')
    z=zipfile.ZipFile(src)
    j=lambda key:json.loads(z.read(key+'.json'))
    data=lambda key:pd.read_csv(z.open(key+'.csv'),float_precision='round_trip')
    array=lambda key:np.load(io.BytesIO(z.read(key+'.npz')),allow_pickle=False)
    def save(df,name):df.to_csv(out/(name+'.csv'),index=False,float_format='%.14g')
    man=j('SHA256');e=j('esito');P=j('protocollo');blocks=j('blocchi')
    check(len(z.namelist())==27 and set(z.namelist())==set(man)|{'SHA256.json'} and z.testzip() is None,'Inventario')
    check(all(sha(z.read(k))==v for k,v in man.items()),'Impronta interna')
    check(man['protocollo.json'][:16]==e['piano']=='3625515e280a88e4' and man['dati.gz']==P['dati_sha256'],'Protocollo')
    check(e['completo'] and not e['mancanti'] and P['storie']==e['famiglie'],'Esecuzione parziale')
    prog=json.loads(gzip.decompress(z.read('dati.gz')))
    tx,rr=data('stimoli'),data('risposte')
    check(tx.to_dict('records')==prog['stimoli'] and sha(canon(tx.testo.tolist()))==P['input_sha256'],'Messaggi incoerenti')
    check(len(tx)==len(rr)==tx.id.nunique()==rr.id.nunique()==7920 and set(rr.id)==set(tx.id),'Copertura')
    check(tx.testo.nunique()==rr.sha_input.nunique()==7917,'Testi ripetuti')
    tok=j('token')
    check(len(blocks)==len({b['storia'] for b in blocks})==66 and set(tok)==set(rr.id),'Blocchi e token')
    for b in blocks:
        sub=rr[rr.storia==b['storia']].sort_values('riga')
        check(b['piano']==e['piano'] and b['n']==len(sub)==120 and b['ids']==sub.id.tolist(),'Registro')
        check(sha(canon([tok[k] for k in b['ids']]))==b['input'],'Hash aggregato dei token')
    for r in rr.itertuples():
        check(len(tok[r.id])==r.n_token and sha(np.array(tok[r.id],dtype='<i4').tobytes())==r.sha_input,'Hash token')
    check(rr.primo.eq(rr.gold).eq(rr.esatto).all(),'Risposta')
    check((tx.set_index('id').sort_index().drop(columns='testo')==rr.set_index('id').sort_index()[list(tx.columns.drop(['id','testo']))]).all().all(),'Etichette')
    for _,df in rr[rr.pannello=='R'].groupby(['storia','vista']):
        check(len(df)==24 and len({tuple(sorted(tok[k])) for k in df.id})==1,'Inventario lessicale diverso')
    errs={}
    # Ricalcolo integrale delle scelte da matrici R. Valori entro 1e-12 dividono il credito.
    with array('R_coseni') as f:
        x=f['coseni'];ids=f['storie'].tolist();g=f['gold'].tolist();views=f['viste'].tolist()
        check(ids==P['storie'] and g==['YES','NO','UNKNOWN'] and views==['P','Q','N'] and f['strati'].tolist()==list(range(1,37)),'Assi matrici')
        check(x.shape==(66,3,3,36,8,8) and np.isfinite(x).all() and np.abs(x).max()<=1,'Coseni non validi')
    det=data('R_dettaglio')
    eps=1.e-12
    def wins(s):
        ties=s>=s.max(axis=-1,keepdims=True)-eps
        return ties/ties.sum(axis=-1,keepdims=True)
    def compare(s):
        eye=np.arange(8);diag=s[...,eye,eye]
        cf=np.stack([s[...,eye,eye^(2**j)] for j in range(3)],axis=-1)
        w=np.where(abs(diag[...,None]-cf)<=eps,.5,diag[...,None]>cf)
        rel=np.stack([w[:,j,...,j] for j in range(3)],axis=1)
        oth=(w.sum(axis=-1)-rel)/2
        top=wins(s)[...,eye,eye]
        return top,rel,oth
    idx=pd.MultiIndex.from_product([ids,g,views,range(8)],names=['storia','gold','vista','maschera'])
    panels=[]
    for band,start,stop in [('1-20',0,20),('21-36',20,36),('1-36',0,36)]:
        s=x[:,:,:,start:stop].mean(axis=3)
        top,rel,oth=compare(s)
        a=pd.DataFrame({'top1_8':top.ravel(),'soggetto':rel.ravel(),'terzi':oth.ravel(),'vantaggio':(rel-oth).ravel()},index=idx).reset_index()
        errs[band]=comp(a,det[det.fascia==band],list(idx.names),['top1_8','soggetto','terzi','vantaggio'])
        panels.append(a.groupby('vista')[['top1_8','soggetto','terzi','vantaggio']].mean().reset_index().assign(fascia=band))
        if band==P['fascia_primaria']:primary=a.copy();mainmat=s.copy()
    save(pd.concat(panels),'riconoscimento_per_fascia')
    ix=pd.MultiIndex.from_product([ids,g,views,range(1,37)],names=['storia','gold','vista','strato'])
    lay=pd.DataFrame({k:ar.mean(axis=-1).ravel() for k,ar in zip(['top1_8','soggetto','terzi'],compare(x))},index=ix).reset_index()
    errs['strati']=comp(lay,data('R_strati'),list(ix.names),['top1_8','soggetto','terzi'])
    save(lay.groupby(['vista','strato'],as_index=False)[['top1_8','soggetto','terzi']].mean(),'profilo_strati')
    fam=primary.groupby(['storia','vista','gold'],as_index=False)[['top1_8','soggetto','terzi','vantaggio']].mean()
    errs['famiglie']=comp(fam,data('R_famiglia'),['storia','vista','gold'],['top1_8','soggetto','terzi','vantaggio'])
    # G1. Tutti gli 8 riallineamenti per famiglia, la prima colonna è quello osservato.
    ii=np.arange(8)
    q=wins(mainmat[:,:,1])
    counts1=np.stack([q[:,:,ii,ii^i].sum(axis=(1,2)) for i in ii],axis=-1)
    # G2. Scambio in blocco delle due alternative in una famiglia.
    val=fam[fam.vista=='N'].groupby('storia').soggetto.mean().loc[ids].to_numpy()*24
    counts2=np.column_stack([val,24-val])
    rng=np.random.default_rng(P['seed'])
    nboot=P['n_boot'];ns=P['n_perm']
    boot=rng.integers(66,size=(nboot,66))
    raw=[]
    for name,y in zip(['G1','G2'],[counts1,counts2]):
        observed=y[:,0]/24
        low,high=np.quantile(observed[boot].mean(axis=1),[.025,.975])
        perm=rng.integers(y.shape[1],size=(ns,66))
        null=y[np.arange(66),perm].sum(axis=1)
        hits=np.sum(null>=y[:,0].sum()-1.e-9)
        raw.append(dict(test=name,successi=y[:,0].sum(),richieste=1584,media=observed.mean(),caso=y.mean()/24,IC95_basso=low,IC95_alto=high,
                    p_unilaterale=(1+hits)/(ns+1),p_esatto=exact(y),estremi=hits))
    stats=pd.DataFrame(raw)
    stats['p_Holm']=holm(stats.p_unilaterale);stats['p_esatto_Holm']=holm(stats.p_esatto)
    errs['primari']=comp(stats,data('primari'),['test'],['media','caso','IC95_basso','IC95_alto','p_unilaterale','p_Holm'])
    save(stats,'test_primari')
    diag=[]
    for v in views:
        for c in ['top1_8','soggetto','terzi','vantaggio']:
            tmp=fam[fam.vista==v].pivot(index='storia',columns='gold',values=c).loc[ids]
            for label,arr in {**{gg:tmp[gg] for gg in g},'tutti':tmp.mean(axis=1),'UNKNOWN_meno_determinati':tmp.UNKNOWN-(tmp.YES+tmp.NO)/2}.items():
                lo,hi=np.quantile(arr.to_numpy()[boot].mean(axis=1),[.025,.975])
                diag.append(dict(vista=v,misura=c,sottoinsieme=label,media=arr.mean(),IC95_basso=lo,IC95_alto=hi))
    diag=pd.DataFrame(diag)
    errs['diagnostica']=comp(diag,data('R_diagnostica'),['vista','misura','sottoinsieme'],['media','IC95_basso','IC95_alto'])
    save(diag,'diagnostica_R')
    # M. I coseni di P, Q, N non sono fra i vettori individuali esportati.
    m=data('M_H_dettaglio')
    check(len(m)==198*7*3 and m.unico.eq(m.margine>eps).all(),'Margini M')
    same(m.margine,m.sim_stesso-m.sim_miglior_altro)
    one=m[m.prova=='M'].groupby(['identita','gold','forma','fascia','vista']).unico.min().unstack()
    one['primo_in_tutte']=one.min(axis=1)
    one=one.reset_index()
    same(one.groupby('fascia').size(),[197]*3)
    comp(one[one.fascia=='21-36'],data('M_stabilita'),['identita','forma','gold'],['P','Q','N','primo_in_tutte'])
    save(one,'stabilita_minimi');save(one.groupby('fascia')[['P','Q','N','primo_in_tutte']].sum().reset_index(),'stabilita_per_fascia')
    save(one[(one.fascia=='21-36')&(one.primo_in_tutte==1)],'stabili_21_36')
    h=m[m.fascia=='21-36'].groupby(['prova','vista','identita','gold']).agg(top1=('top1','mean'),unici=('unico','min'),parole=('top1_parole','mean'),caso=('caso','mean')).reset_index()
    hs=h.groupby(['prova','vista'],as_index=False).agg(top1=('top1','mean'),unici=('unici','sum'),parole=('parole','mean'),caso=('caso','mean'))
    errs['sintesi_M_H']=comp(hs,data('M_H_sintesi'),['prova','vista'],['top1','unici','parole','caso'])
    save(hs,'sintesi_M_H')
    # Incrocio esplorativo sulla stessa unità. S054 e S190 condividono la sola identità NO.
    mo=rr.loc[rr.pannello=='M',['storia','gold','vista','forma','esatto']].copy()
    mo.loc[(mo.storia==190)&(mo.gold=='NO'),'storia']=54
    mo=mo.rename(columns={'storia':'identita'}).groupby(['identita','gold','forma','vista']).esatto.min().unstack()
    mo['corretto_4']=mo.min(axis=1).astype(int)
    mo=mo.reset_index().rename(columns={v:'esatto_'+v for v in 'OPQN'})
    cr=one[one.fascia=='21-36'].merge(mo,on=['identita','gold','forma'],validate='one_to_one')
    check(len(cr)==197,'Incrocio identità e risposte')
    save(cr,'identita_e_risposte')
    save(cr.groupby(['primo_in_tutte','corretto_4']).size().rename('n').reset_index(),'incrocio_identita_risposte')
    # Solo esempi da valutare in futuro. Non vengono aggiunti ai risultati.
    demo=[]
    targets={'Oak':'YES','Pine':'NO','Cedar':'UNKNOWN'}
    for n,perm in enumerate(permutations(list(targets)),1):
        links=[f'Every member of the {a} group belongs to the {b} group.' for a,b in zip(['Amber','Pearl','Navy'],perm)]
        final=['Every member of the Oak group is trained.', 'No member of the Pine group is trained.', 'Every member of the Cedar group is insured.']
        facts=['Sam belongs to the Amber group.', 'Rita belongs to the Pearl group.', 'Leo belongs to the Navy group.']
        msg='\n'.join(links+final+facts+['Statement: Sam is trained.', 'Answer:'])
        demo.append(dict(esempio=n,fase='proposta_non_eseguita',atteso=targets[perm[0]],testo=msg))
    check(len({tuple(sorted(v['testo'].split())) for v in demo})==1 and all(surface(v['testo'])[1]==['Amber'] for v in demo),'Esempio non bilanciato')
    save(pd.DataFrame(demo),'esempi_futuri_non_eseguiti')
    # Controllo di superficie. Cerca solo se i nomi dei gruppi del soggetto ricorrono nelle regole.
    pairs=[surface(t) for t in tx.testo]
    text=tx[['id','pannello','storia','forma','gold','maschera','vista']].copy()
    text['gruppi_soggetto']=['|'.join(t) for t,_ in pairs]
    text['ricorrono_nelle_regole']=['|'.join(t) for _,t in pairs]
    text['pred_UNKNOWN']=text.ricorrono_nelle_regole==''
    text['corretto_binario']=text.pred_UNKNOWN.eq(text.gold=='UNKNOWN')
    save(text,'controllo_gruppi')
    save(text.groupby(['pannello','gold','pred_UNKNOWN']).size().rename('n').reset_index(),'controllo_gruppi_sintesi')
    # Nuova analisi esplorativa su M originale, una proiezione per messaggio.
    with array('M_firme_O') as f:
        x0=f['stati_bf16'];id0=f['id'].tolist()
        check(x0.dtype==np.uint16 and x0.shape==(198,36,4096),'Formato BF16')
        h=(x0.astype(np.uint32)<<16).view(np.float32).astype(np.float64)
    with array('R_assi_trasferimento') as f:
        axes=f['assi'];forms=f['forme_escluse'].tolist()
        check(f['strati'].tolist()==list(range(21,37)) and axes.shape==(4,16,4096),'Assi R')
    same(np.linalg.norm(axes,axis=2),np.ones((4,16)))
    h/=np.linalg.norm(h,axis=-1,keepdims=True)
    tab=rr.set_index('id').loc[id0].copy()
    check((tab.pannello=='M').all() and (tab.vista=='O').all() and len(set(id0))==198,'Nomi dei vettori')
    for form,axis in zip(forms,axes):
        sel=tab.forma==form
        tab.loc[sel,'proiezione']=np.einsum('ild,ld->il',h[sel,20:],axis).mean(axis=1)
    projected=tab.pivot(index=['forma','storia'],columns='gold',values='proiezione').reset_index()
    projected['margine_M']=projected.UNKNOWN-projected[['YES','NO']].max(axis=1)
    projected['primo_M']=projected.margine_M>eps
    save(projected,'assi_R_sui_minimi_O')
    # Duplicato S054/S190.
    rep=rr[(rr.storia.isin([54,190]))&(rr.gold=='NO')&(rr.pannello=='M')&(rr.vista!='N')].copy()
    check(rep.groupby('vista').sha_input.nunique().eq(1).all(),'Duplicato non valido')
    dup=h[(tab.storia.isin([54,190]))&(tab.gold=='NO')]
    sim=(dup[0]*dup[1]).sum(axis=1)
    same(sim.min(),next(r['coseno_minimo'] for r in e['ripetizioni'] if r['vista']=='O'))
    save(rep,'ripetizioni');save(pd.DataFrame(dict(strato=range(1,37),coseno=sim)),'duplicato_originale')
    # Su R controlliamo la graduatoria esportata, le proiezioni grezze non sono nello ZIP.
    rat=data('R_trasferimento')
    same(rat.score_UNKNOWN-rat[['score_NO','score_YES']].max(axis=1),rat.margine)
    check((rat.margine>eps).all() and rat.credito_UNKNOWN.eq(1).all(),'Graduatoria trasferimento R')
    rn=rr[(rr.vista=='N')&(rr.pannello=='R')]
    probs=rn.pivot_table(index=['storia','forma'],columns='gold',values='p_UNKNOWN',aggfunc='mean').reset_index()
    probs['margine_p']=probs.UNKNOWN-probs[['NO','YES']].max(axis=1)
    tabproj=rat.merge(probs,left_on=['storia','forma_esclusa'],right_on=['storia','forma'],validate='one_to_one')
    check(len(tabproj)==66 and (tabproj.groupby('forma').storia.transform('size')==tabproj.n_verifica).all() and (tabproj.n_costruzione+tabproj.n_verifica==66).all(),'Suddivisione per forma')
    save(tabproj,'confronto_R_probabilita')
    votes=rn.pivot(index=['storia','maschera'],columns='gold',values='p_UNKNOWN')
    output=rr.groupby(['pannello','vista','forma','gold','primo']).size().rename('n').reset_index()
    save(output,'primo_token')
    save(rr.groupby(['pannello','vista','gold']).agg(n=('id','size'),esatti=('esatto','sum'),media_p_UNKNOWN=('p_UNKNOWN','mean')).reset_index(),'risposte_sintesi')
    summary=dict(archivio=src.name,sha256=ROOT_HASH,piano=e['piano'],file_verificati=len(man),file_escluso='SHA256.json',CRC='ok',
        famiglie=len(ids),ricevute=len(blocks),input_verificati=len(tx),testi_distinti=tx.testo.nunique(),token=int(rr.n_token.sum()),
        stesso_inventario_R=264,secondi_acquisizione_blocchi=sum(b['secondi'] for b in blocks),
        architettura=blocks[0]['ambiente'],ambienti_distinti=len({sha(canon(b['ambiente'])) for b in blocks}),
        M_risposta_esatta_4=int(cr.corretto_4.sum()),M_entrambi=int((cr.corretto_4*cr.primo_in_tutte).sum()),
        recupero_completo_M=int(one[one.fascia=='21-36'].primo_in_tutte.sum()),coseno_duplicato_O_min=float(sim.min()),coseno_duplicato_O_21_36=float(sim[20:].mean()),
        trasferimento_R_registrato=int((rat.margine>eps).sum()),trasferimento_M_ricalcolato=int(projected.primo_M.sum()),
        confronto_probabilita_N_famiglie=int((probs.margine_p>eps).sum()),confronto_probabilita_N_separate=int((votes.UNKNOWN>votes[['NO','YES']].max(axis=1)).sum()),
        euristica_binaria_esatti=int(text.corretto_binario.sum()),errori_massimi=errs,
        limiti='Dallo ZIP si ricalcolano G1 e G2 dai coseni e l’applicazione degli assi R agli stati M originali. Stati R e viste M trasformate non sono inclusi. Il controllo testuale è esplorativo.')
    (out/'verifica.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(stats.to_string(index=False))
    print('Verifica terminata',summary['piano'])
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))

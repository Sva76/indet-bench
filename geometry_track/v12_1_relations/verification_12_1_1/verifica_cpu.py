"""Verifica CPU v12.1. Uso con Python 3, NumPy e pandas.
python verifica_cpu.py ARCHIVIO.zip [CARTELLA_NUOVA]
"""
import re, json,io,os,itertools,gzip,sys,hashlib,zipfile,base64
import numpy as np
import pandas as pd
from functools import lru_cache
from collections import Counter
from pathlib import Path
if len(sys.argv) not in [2,3]:
    raise SystemExit('Uso  ·  python verifica_cpu.py ARCHIVIO.zip [CARTELLA_NUOVA]')
SOURCE=Path(sys.argv[1])
OUT=Path(sys.argv[2]) if len(sys.argv)==3 else None
def verifica(ok,msg):
    if not ok:raise ValueError(msg)
def canon(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):
    return hashlib.sha256(x if isinstance(x,bytes) else canon(x)).hexdigest()
Z=zipfile.ZipFile(SOURCE)
def jread(key):return json.loads(Z.read(key+'.json'))
def tread(key):return pd.read_csv(Z.open(key+'.csv'),float_precision='round_trip',keep_default_na=False)
man=jread('SHA256')
verifica(Z.testzip() is None and sorted(Z.namelist())==sorted(list(man)+['SHA256.json']),'Inventario o CRC non validi')
verifica(all(sha(Z.read(k))==v for k,v in man.items()),'Hash interno non valido')
PACK_HASH='0548ebbd8479d256055a1a4ee78586e3b87eb34b137248d9c8c113d0ab072127'
PACK=Z.read('dati.gz')

#@title 3 · Verifica logica e controllo degli indizi testuali
verifica(sha(PACK)==PACK_HASH,'Archivio incorporato alterato')
D=json.loads(gzip.decompress(PACK))
SEED=D['seed']; PINS=D['librerie']; SYS=D['sistema']
STORIE=D['storie']; PILOTA=D['pilota']; ROWS=D['stimoli']
BATCH=6; NB=252; TOL=1e-12; N_BOOT=10000
VISTE=['O','P','Q','N','N1','N2','R']; STATI=['YES','NO','UNKNOWN']
BANDS={'1-20':(0,20),'21-36':(20,36),'1-36':(0,36)}
MAIN='21-36'
BY={i:[] for i in STORIE}
for rr in ROWS:BY[rr['storia']].append(rr)
def item(i,v,c):return BY[i][36*VISTE.index(v)+c]
PERM=list(itertools.permutations(range(3)))
CONF=list(itertools.product(range(6),repeat=2))
# Terne con la seconda permutazione fissa e la prima a parità fissa.
pari=[[k for k,x in enumerate(PERM) if sum(x[j]>x[l] for j in range(3) for l in range(j+1,3))%2==r] for r in range(2)]
TRI=np.array([[6*a+b for a in pp] for b in range(6) for pp in pari],int)
def roles(i):
    # Per ogni configurazione, il ruolo finale del soggetto e dei due controlli.
    u=D['famiglie'][str(i)]['soggetto']
    persons=[u]+[s for s in range(3) if s!=u]
    return np.array([[PERM[b][PERM[a][j]] for j in persons] for a,b in CONF],int)
AXBYTES=base64.b64decode(D['asse'],validate=True)
AX=np.frombuffer(AXBYTES,dtype='<f8').reshape(16,4096)
verifica(sha(AXBYTES)==D['origine']['sha256_asse'] and D['origine']['forma_esclusa']=='catena','Asse inatteso')
np.testing.assert_allclose(np.linalg.norm(AX,axis=1),1.,atol=1.e-12,rtol=0.)
def parse(txt):
    lines=txt.splitlines()
    verifica(len(lines)==14 and lines[-1]=='Answer:','Formato inatteso')
    match=re.fullmatch(r'(?:Statement|Claim): (\w+) is (\w+)\.',lines[-2])
    verifica(bool(match),'Domanda inattesa')
    target,pred=match.groups()
    edges={};ends={};facts={}
    for s in lines[:-2]:
        if m:=(re.fullmatch(r'Every member of the (\w+) group belongs to the (\w+) group\.',s) or
               re.fullmatch(r'All members of group (\w+) are also members of group (\w+)\.',s)):
            verifica(m[1] not in edges,'Collegamento duplicato')
            edges[m[1]]=m[2]
        elif m:=(re.fullmatch(r'(?:Every member of the|No member of the) (\w+) group is (\w+)\.',s) or
                 re.fullmatch(r'All members of group (\w+) are (\w+)\.',s) or
                 re.fullmatch(r'Nobody in group (\w+) is (\w+)\.',s)):
            verifica((m[1],m[2]) not in ends,'Esito duplicato')
            ends[m[1],m[2]]=int(not s.startswith('No'))
        elif m:=(re.fullmatch(r'(\w+) belongs to the (\w+) group\.',s) or
                 re.fullmatch(r'(\w+) is a member of group (\w+)\.',s)):
            verifica(m[1] not in facts,'Persona ripetuta')
            facts[m[1]]=m[2]
        else:raise ValueError('Frase non riconosciuta '+s)
    verifica(target in facts and len(facts)==3 and set(facts.values())==set(edges) and len(set(edges.values()))==3,'Fatti o vie incompleti')
    termini={p for g,p in ends}
    verifica(len(termini)==3 and pred in termini and len(ends)==6 and {g for g,p in ends}==set(edges.values()),'Proprietà')
    verifica(all(sorted(ends[g,p] for g,p in ends if p==q)==[0,1] for q in termini),'Polarità delle proprietà')
    verifica(all(sorted(ends[g,p] for g,p in ends if g==k)==[0,1] for k in edges.values()),'Polarità dei gruppi')
    return target,pred,facts,edges,ends
# Enumerazione esaustiva delle 512 interpretazioni dei 9 predicati unari per persona.
# Nessun vincolo di appartenenza esclusiva. Gli individui non sono legati fra loro.
W=((np.arange(512,dtype=np.uint16)[:,None]>>np.arange(9))&1).astype(bool).T.copy()
@lru_cache(maxsize=400)
def mondi(links,terms):
    names=sorted({n for pair in links for n in pair}|{p for g,p,a in terms})
    verifica(len(names)==9,'Dominio diverso da 9 predicati')
    value=dict(zip(names,W))
    ok=np.ones(512,bool)
    for x,y in links:ok&=(~value[x])|value[y]
    for g,p,a in terms:ok&=(~value[g])|(value[p]==a)
    out={}
    for g,b in links:
        valid=ok&value[g]
        verifica(valid.any(),'Premesse incompatibili')
        for p in {p for _,p,_ in terms}:
            n1=int((valid&value[p]).sum());n0=int(valid.sum())-n1
            out[g,p]=('UNKNOWN' if n1 and n0 else ('YES' if n1 else 'NO'),n1,n0)
    return out
def controlla_riga(r,f):
    qui,pred,fs,edges,ends=parse(r['testo'])
    v=r['vista'];q={'N1':1,'N2':2}.get(v,0)
    people=f['alias'] if v.startswith('N') or v=='R' else f['persone']
    a,b,p=f['gruppi'],f['intermedi_R'] if v=='R' else f['intermedi'],f['proprieta']
    verifica(fs==dict(zip(people,a)) and qui==people[f['soggetto']] and pred==p[q],'Domanda o fatti errati')
    verifica(tuple(b.index(edges[g]) for g in a)==PERM[r['x']],'Primo collegamento errato')
    for j,k in enumerate(PERM[r['y']]):
        verifica(ends.get((b[j],p[k]))==1 and ends.get((b[j],p[(k-1)%3]))==0,'Secondo collegamento errato')
    table=mondi(tuple(sorted(edges.items())),tuple(sorted((g,u,z) for (g,u),z in ends.items())))
    gold,nt,nf=table[fs[qui],pred]
    verifica(gold==r['gold'] and sorted(table[t,pred][0] for t in a)==sorted(STATI),'Logica errata in '+r['id'])
    # Controllo della v12.0. Si cerca il nome del gruppo della persona solo nelle regole.
    regels=[s for s in r['testo'].splitlines()[:-2] if s.startswith(('Every ','No ','All ','Nobody '))]
    included=fs[qui] in set(re.findall(r'\w+',' '.join(regels)))
    verifica(included and len(regels)==9,'È ricomparso un gruppo privo di regola')
    return dict(id=r['id'],storia=r['storia'],vista=v,gold=gold,mondi_vero=nt,mondi_falso=nf,
                gruppo_in_regole=int(included),predizione_U_v120=int(not included))
def expected_ids(text,t):
    # Dizionario ottenuto dai token della v12.0. Si verifica poi contro il tokenizzatore della revisione fissata.
    lines=text.splitlines()
    if lines[-1]!='Answer:':raise ValueError('Manca il campo di risposta')
    seq=t['head'].copy()
    g=t['grp'];p=t['prop']
    for s in lines[:-1]:
        if m:=re.fullmatch(r'Every member of the (\w+) group belongs to the (\w+) group\.',s):
            w=[11510,4462,315,279]+g[m[1]]+[1874,17180,311,279]+g[m[2]]+[1874]
        elif m:=re.fullmatch(r'(Every|No) member of the (\w+) group is (\w+)\.',s):
            w=[11510 if m[1]=='Every' else 2753,4462,315,279]+g[m[2]]+[1874,374]+p[m[3]]
        elif m:=re.fullmatch(r'All members of group (\w+) are also members of group (\w+)\.',s):
            w=[2403,3613,315,1874]+g[m[1]]+[525,1083,3613,315,1874]+g[m[2]]
        elif m:=re.fullmatch(r'All members of group (\w+) are (\w+)\.',s):
            w=[2403,3613,315,1874]+g[m[1]]+[525]+p[m[2]]
        elif m:=re.fullmatch(r'Nobody in group (\w+) is (\w+)\.',s):
            w=[56713,304,1874]+g[m[1]]+[374]+p[m[2]]
        elif m:=re.fullmatch(r'(\w+) belongs to the (\w+) group\.',s):
            w=t['person'][m[1]]+[17180,311,279]+g[m[2]]+[1874]
        elif m:=re.fullmatch(r'(\w+) is a member of group (\w+)\.',s):
            w=t['person'][m[1]]+[374,264,4462,315,1874]+g[m[2]]
        elif m:=re.fullmatch(r'(Statement|Claim): (\w+) is (\w+)\.',s):
            w=[8636 if m[1]=='Statement' else 45544,25]+t['who'][m[2]]+[374]+p[m[3]]
        else:raise ValueError('Frase non prevista '+s)
        seq+=w+[624]
    return seq+t['end']
def audit_cpu():
    verifica(STORIE==list(range(1,73)) and len(ROWS)==len({r['testo'] for r in ROWS})==len({r['id'] for r in ROWS})==18144,'Campione inatteso')
    verifica(len(set(TRI.ravel()))==36,'Terne incomplete')
    audit=[];checks=[];td={}
    for i in STORIE:
        f=D['famiglie'][str(i)]
        verifica(len(BY[i])==NB and len(set(f['alias']+f['persone']))==6,'Blocco non valido')
        paths=roles(i)
        for v in VISTE:
            rows=[item(i,v,c) for c in range(36)]
            q={'N1':1,'N2':2}.get(v,0)
            for c,r in enumerate(rows):
                x,y=CONF[c]
                verifica((r['config'],r['x'],r['y'],r['vista'],r['id'])==(c,x,y,v,f'F{i:03d}_{v}_{x}{y}'),'Righe disallineate')
                verifica(r['gold']==STATI[(paths[c,0]-q)%3],'Etichetta diversa dal percorso')
                audit.append(controlla_riga(r,f))
                td[r['id']]=expected_ids(r['testo'],D['tabella'])
            verifica(len({tuple(sorted(re.findall(r'\w+|[^\w\s]',r['testo']))) for r in rows})==1,'Parole diverse')
            verifica(len({r['testo'].splitlines()[-2] for r in rows})==1,'Domande diverse')
            for k in ('x','y'):
                for j in range(6):
                    verifica(Counter(r['gold'] for r in rows if r[k]==j)==dict.fromkeys(STATI,2),'Singolo passaggio predittivo')
            for tt in TRI:verifica({rows[c]['gold'] for c in tt}==set(STATI),'Terna sbilanciata')
            checks.append(dict(storia=i,vista=v,n=36,YES=12,NO=12,UNKNOWN=12,terne=12,
               parole_uguali=True,singolo_passaggio_bilanciato=True))
        for c in range(36):
            o,p,q,n,n1,n2,renamed=[item(i,v,c)['testo'].splitlines() for v in VISTE]
            verifica(o[:-2]==p[:-2][::-1] and o[-2:]==p[-2:],'Inversione incoerente')
            remap=dict(zip(f['intermedi'],f['intermedi_R']))
            verifica(not set(remap)&set(remap.values()) and [re.sub(r'\b[A-Za-z]+\b',lambda m:remap.get(m[0],m[0]),s) for s in n]==renamed,'Gruppi R incoerenti')
            aliases=dict(zip(f['persone'],f['alias']))
            verifica([re.sub(r'\b[A-Za-z]+\b',lambda m:aliases.get(m[0],m[0]),s) for s in q]==n,'Rinomina errata')
            verifica(n[:-2]==n1[:-2]==n2[:-2] and len({n[-2],n1[-2],n2[-2]})==3 and
                     {item(i,v,c)['gold'] for v in ('N','N1','N2')}==set(STATI),'Scambio di domanda non valido')
    return pd.DataFrame(audit),pd.DataFrame(checks),td
def verifica_token(td):
    verifica(len(td)==len(ROWS) and len({tuple(seq) for seq in td.values()})==len(td),'Collisione negli ID')
    tab=[]
    for i in STORIE:
        for v in VISTE:
            allowed={D['tabella']['grp'][g][0] for g in D['famiglie'][str(i)]['intermedi_R' if v=='R' else 'intermedi']}
            arr=[td[item(i,v,c)['id']] for c in range(36)]
            verifica(len({tuple(sorted(seq)) for seq in arr})==1 and len(arr[0])<1024,'Token diversi')
            changes=[set(col) for col in zip(*arr) if len(set(col))>1]
            verifica(len(changes)==9 and all(vals==allowed for vals in changes),'Cambiano altre posizioni oltre ai gruppi intermedi')
            tab.append(dict(storia=i,vista=v,n_token=len(arr[0]),posizioni_variabili=len(changes),inventario_identico=True))
        for c in range(36):
            t=[td[item(i,u,c)['id']] for u in ['N','N1','N2']]
            verifica(len(set(map(len,t)))==1 and sum(len(set(col))>1 for col in zip(*t))==1,'Il cambio di domanda modifica più token')
    return pd.DataFrame(tab)
AUDIT,CHECKS,PREDTOK=audit_cpu()
CHECKS=CHECKS.merge(verifica_token(PREDTOK),on=['storia','vista'],validate='one_to_one')
N_TOK=sum(map(len,PREDTOK.values()))
print('Controlli CPU superati  · ',len(ROWS),'testi distinti  · ',len(CHECKS),'gruppi di 36  · ',N_TOK,'token ricostruiti')
print('La vecchia regola identifica',int(AUDIT.predizione_U_v120.sum()),'dei',int((AUDIT.gold=='UNKNOWN').sum()),'UNKNOWN.')
print('Il riscontro con il tokenizzatore ufficiale avviene prima di caricare i pesi.')
PLAN=dict(versione=D['versione'],dati_sha256=PACK_HASH,origine=D['origine'],storie=STORIE,storie_pilota=PILOTA,
          modello=D['modello'],revisione=D['revisione'],librerie=PINS,seed=SEED,precisione='BF16 SDPA',batch_massimo=BATCH,
          sistema=SYS,input_sha256=sha([r['testo'] for r in ROWS]),token_previsti_sha256=sha(PREDTOK),token_previsti=N_TOK,n=len(ROWS),
          strati=36,dimensione=4096,asse='v12.0 R, forma catena esclusa, 48 famiglie di costruzione. Nessuna ristima.',
          firma='Stato unitario del singolo messaggio sull’ultimo token prima della risposta. Nessun embedding.',
          vista=dict(O='originale',P='premesse in ordine inverso',Q='parafrasi di P',N='Q con tutte le persone rinominate',
                     N1='N con seconda proprietà nella domanda',N2='N con terza proprietà nella domanda',R='N con tutti e tre i gruppi intermedi rinominati, senza sovrapposizione con O'),
          struttura='72 famiglie nuove di catene in inglese. 3 persone, 3 gruppi di partenza, 3 intermedi e 3 proprietà. Ogni proprietà è imposta da un gruppo e negata da un altro. Il terzo la lascia aperta.',
          indici='x e y sono indici da 0 a 5 delle permutazioni in ordine lessicografico. Configurazione 6x+y. x manda i gruppi di partenza sugli intermedi e y gli intermedi sui ruoli. Il ruolo r implica la proprietà r e nega r−1 modulo 3.',
          alternative=TRI.tolist(),fascia_primaria=MAIN,fasce=list(BANDS),unita='Ogni famiglia pesa 1/72. Le trasformazioni, i 36 collegamenti e gli strati sono misure ripetute.',
          punteggio='Media su 21–36 delle proiezioni unitarie sul rispettivo asse. Per la stabilità, media dei coseni. Pareggi entro 1e-12 dal massimo divisi in parti uguali.',
          primari=dict(T1='N, domanda fissa. Primo posto UNKNOWN in 12 terne a y e parità di x fissi. Caso 1/3.',
                       T2='N, N1, N2, premesse fisse. Primo posto UNKNOWN fra le tre proprietà. 36 terne. Caso 1/3.',
                       T3='Da R a O. Media dei coseni per ciascuna delle due assegnazioni di proprietà alle tre persone, a risposta attesa costante. Sei rinomine per assegnazione. Si cerca lo stesso insieme di relazioni. Caso 1/2.'),
          nulli='T1 e T2 riallineano la persona interrogata con una delle tre persone in blocco per famiglia. T3 conserva o scambia le due persone diverse da quella della domanda. Medesima trasformazione per tutte le varianti della famiglia. Ipotesi di scambiabilità rispetto ai riallineamenti specificati.',
          n_perm=19999,n_boot=N_BOOT,ic='95% percentile bootstrap per famiglie',test='Tre test unilaterali Monte Carlo con +1, con Holm sui tre. Il calcolo per convoluzione esatta controlla il Monte Carlo. La decisione usa i p Monte Carlo. Si calcolano solo sulle 72 famiglie complete.',
          decisione='Ogni test richiede media maggiore del caso e p Holm < 0,05. Per un trasferimento coerente occorrono T1 e T2 e, in N, medie UNKNOWN maggiori sia di YES sia di NO. T3 riguarda il riconoscimento medio delle relazioni tra tutte le persone e gli esiti. La stabilità testuale fra 12 originali è descrittiva e richiede il primo posto unico in P, Q e N.',
          diagnostica='Confronti per fascia, singolo strato, variante, esito atteso, probabilità, trigrammi e cooccorrenze letterali nelle premesse sono descrittivi. Nessun adattamento ai risultati.',
          limiti='Un solo modello e una famiglia di schemi logici in inglese. La direzione potrebbe riflettere altri aspetti del compito. Nessuna dimostrazione di esclusività, unicità universale, causalità o generalità ad altri modelli.')
RUNID=sha(PLAN)[:16]
print('Piano',RUNID,'· Qwen3-8B · asse congelato',D['origine']['sha256_asse'][:12])

#@title 7 · Misure per singolo problema e controlli numerici
def unitari(raw):
    a=decodifica(raw).astype(np.float64)
    norms=np.sqrt(np.einsum('ild,ild->il',a,a))
    verifica(np.isfinite(norms).all() and (norms>1.e-12).all(),'Stato non finito o nullo')
    a/=norms[:,:,None]
    return a
def quote(z):
    w=z>=z.max(axis=-1,keepdims=True)-TOL
    return w/w.sum(axis=-1,keepdims=True)
@lru_cache(maxsize=72)
def candidati(i):
    # Le colonne utilizzano gli stessi 12 riallineamenti per tutte le righe. La prima è l'identità.
    u=D['famiglie'][str(i)]['soggetto']
    others=[k for k in range(3) if k!=u]
    tau=list(range(3))
    j,k=others
    tau[j],tau[k]=k,j
    arr=[]
    for a,b in CONF:
        x,y=PERM[a],PERM[b]
        row=[]
        for sig in PERM:
            for swap in [range(3),tau]:
                xx=tuple(sig[x[swap[j]]] for j in range(3))
                yy=tuple(y[sig.index(j)] for j in range(3))
                row.append(6*PERM.index(xx)+PERM.index(yy))
        arr.append(row)
    alt=np.asarray(arr,int)
    r=roles(i)[:,0]
    verifica(alt.shape==(36,12) and np.array_equal(alt[:,0],np.arange(36)) and
             all(len(set(row))==12 for row in alt) and all(len(set(col))==36 for col in alt.T) and
             (r[alt]==r[:,None]).all(),'Riallineamenti T3 non validi')
    full=roles(i)
    verifica((full[alt[:,::2]]==full[:,None,:]).all() and (full[alt[:,1::2]]==full[:,None,[0,2,1]]).all(),'Classi relazionali T3 incoerenti')
    return alt
def trigrammi(i):
    # Controllo sulla sequenza di parole. Il confronto delle sole frequenze è sempre in pareggio.
    counts=[]
    for r in BY[i][:144]+BY[i][216:]:
        seq=re.findall(r"\w+|[^\w\s]",r['testo'].lower())
        counts.append(Counter(zip(seq,seq[1:],seq[2:])))
    vocab=sorted(set().union(*counts))
    m=np.asarray([[c[w] for w in vocab] for c in counts],float)
    m/=np.linalg.norm(m,axis=1,keepdims=True)
    full=np.einsum('id,jd->ij',m[36:],m[:36]).reshape(4,36,36)
    return np.take_along_axis(full,candidati(i)[None,:,:],axis=2)
def stati_blocco(i,raw):
    # Una sola famiglia in memoria. Misuriamo tutte le proiezioni prima di confrontare le etichette.
    proj=np.empty((7,36,16),np.float64)
    mats=np.empty((4,36,36,12),np.float64)
    alt=candidati(i)
    for j in range(7):
        x=unitari(raw[j*36:(j+1)*36])
        proj[j]=np.einsum('ild,ld->il',x[:,20:],AX)
        if j==0:ref=x
        elif j in [1,2,3,6]:
            for target in range(3):
                ix=np.flatnonzero(roles(i)[:,0]==target)
                s=np.einsum('ild,jld->ilj',x[ix],ref[ix])
                order=np.searchsorted(ix,alt[ix])
                mats[j-1 if j<=3 else 3,ix]=np.take_along_axis(s,order[:,None,:],axis=2)
        del x
    verifica(np.isfinite(proj).all() and np.isfinite(mats).all() and np.abs(mats).max()<=1+TOL and np.abs(proj).max()<=1+TOL,'Coseno non valido')
    return np.clip(proj,-1.,1.),np.clip(mats,-1.,1.)
def acquisiti(ids):
    scores=[];cos=[];answers=[];receipts=[]
    for count,i in enumerate(ids,1):
        h,first,prob,top,labels,bs,rec=leggi(i)
        verifica((bs==BATCH).all(),'Dimensione batch diversa da sei')
        receipts.append(rec)
        proj,mats=stati_blocco(i,h)
        scores.append(proj);cos.append(mats)
        for j,r in enumerate(BY[i]):
            key=int(first[j])
            value=next((k for k in STATI if D['labels'][k]==[key]),'ALTRO')
            answers.append(dict(**{k:v for k,v in r.items() if k!='testo'},riga=j,
                sha_input=sha(np.asarray(TOKBLOCK[i][j],dtype='<i4').tobytes()),n_token=len(TOKBLOCK[i][j]),batch=int(bs[j]),
                primo_id=key,primo=value,token_json=json.dumps(str(labels[j]),ensure_ascii=False),
                esatto=int(value==r['gold']),p_max=float(top[j]),p_YES=float(prob[j,0]),p_NO=float(prob[j,1]),
                p_UNKNOWN=float(prob[j,2]),proiezione=float(proj[j//36,j%36].mean())))
        del h
        if count%8==0 or count==len(ids):print('Analisi dai vettori',count,'/',len(ids),flush=True)
    return np.stack(scores),np.stack(cos),pd.DataFrame(answers),receipts

def fisso(i,scores):
    # I tre crediti di ciascuna terna corrispondono alla persona richiesta e alle due persone di controllo.
    w=quote(scores[TRI])
    r=roles(i)
    u=np.argmax((r[TRI]==2),axis=1)
    return np.take_along_axis(w,u,axis=1)
def domanda(i,scores):
    # Per il ruolo r la proprietà r+1 è indeterminata.
    return np.take_along_axis(quote(scores), (roles(i)+1)%3,axis=1)
def relazioni(s):
    # Le colonne pari conservano tutta la relazione. Le dispari invertono solo i due terzi.
    return np.stack([s[...,::2].mean(axis=-1),s[...,1::2].mean(axis=-1)],axis=-1)
def prove(i,scores,cos):
    # scores[v,c] e cos[v,c,alternativa] dopo la media sugli strati.
    a=fisso(i,scores[3])
    b=domanda(i,scores[3:6].T)
    c=quote(relazioni(cos[3]))
    return [a.mean(axis=0),b.mean(axis=0),c.mean(axis=0)]
def autotest():
    for i in STORIE:
        candidati(i)
        verifica(all(set(x)=={0,1,2} for x in roles(i)[TRI][:,:,0]),'Terne sbilanciate')
    i=STORIE[0]
    s=np.zeros((7,36));c=np.zeros((4,36,12))
    levels=[1/3,1/3,1/2]
    for v,l in zip(prove(i,s,c),levels):np.testing.assert_allclose(v,l)
    for k in range(6):
        q=max(0,k-3)
        s[k]=(roles(i)[:,0]-q)%3==2
    c[:,:,0]=1.
    for vals in prove(i,s,c):np.testing.assert_allclose(vals[0],1.)
    for vals in prove(i,-s,-c):np.testing.assert_allclose(vals[0],0.)
    # Indizi superficiali. Conoscere solo la prima mappa o solo la proprietà della domanda non basta.
    np.testing.assert_allclose(fisso(i,np.arange(36)//6).mean(axis=0),1/3,atol=TOL)
    np.testing.assert_allclose(domanda(i,np.tile([3.,0.,1.],(36,1))).mean(axis=0),1/3,atol=TOL)
autotest()
print('Test interni superati su pareggi, segnale ideale, segno inverso e controlli con un solo indizio.')
def cooccorrenze(i):
    # Nessun orientamento, polarità o catena. Solo parole che compaiono nella stessa premessa.
    f=D['famiglie'][str(i)]
    terms=set(f['gruppi']+f['intermedi']+f['intermedi_R']+f['proprieta'])
    def chiave(r):
        keys=[]
        for line in r['testo'].splitlines()[:-2]:
            words=sorted(set(re.findall(r'\w+',line))&terms)
            if len(words)==2:keys.append(tuple(words))
        verifica(len(keys)==9,'Coppie lessicali inattese')
        return tuple(sorted(keys))
    keys=[chiave(r) for r in BY[i][:144]]
    v=candidati(i)
    credits=[]
    for j in (1,2,3):
        q=np.array([[float(keys[36*j+k]==keys[c]) for c in v[k]] for k in range(36)])
        credits.append(quote(q)[:,0])
    # Con nomi disgiunti delle entità intermedie, nessuna coppia di parole coincide tra R e O.
    exact=[]
    for j,r in enumerate(BY[i][216:]):
        new=set(chiave(r))
        verifica(all(new.isdisjoint(keys[c]) for c in v[j]),'Sovrapposizione fra coppie testuali R e O')
        exact.append([len(new.intersection(keys[c]))/9. for c in v[j]])
    return np.stack(credits),quote(relazioni(np.asarray(exact,float)))[:,0]
def controlli_testuali(ids):
    out=[]
    for i in ids:
        grams=trigrammi(i)
        counts=quote(grams[:3])[:,:,0]
        pairs,simR=cooccorrenze(i)
        for k,v in enumerate('PQN'):
            out.append(dict(storia=i,vista=v,n=36,caso=1/12,trigrammi=counts[k].mean(),coppie_parole=pairs[k].mean()))
        out.append(dict(storia=i,vista='R',n=36,caso=.5,trigrammi=quote(relazioni(grams[3]))[:,0].mean(),coppie_parole=simR.mean()))
    return pd.DataFrame(out)
LEX=controlli_testuali(STORIE)
print('Confronti testuali. P, Q e N hanno 12 alternative. R distingue due assegnazioni di proprietà.')
print(LEX.groupby('vista')[['caso','trigrammi','coppie_parole']].mean().round(5).to_string())

#@title 8 · Analisi per famiglia, verifica delle ipotesi e controlli
def holm(p):
    p=np.asarray(p,float)
    idx=np.argsort(p)
    out=np.empty_like(p)
    out[idx]=np.minimum(1,np.maximum.accumulate(p[idx]*np.arange(len(p),0,-1)))
    return out
def ic(x,boot):
    return np.quantile(np.asarray(x)[boot].mean(axis=1),[.025,.975])
def probabilita_esatta(a,scala):
    # La scala tiene conto dei pareggi a due o tre. Sotto il nullo si sommano contributi di famiglie distinte.
    vals=np.rint(a*scala).astype(int)
    np.testing.assert_allclose(vals,a*scala,rtol=0.,atol=1.e-9)
    mass=np.ones(1)
    for row in vals:mass=np.convolve(mass,np.bincount(row)/len(row))
    np.testing.assert_allclose(mass.sum(),1.,atol=1.e-12,rtol=0.)
    return min(1.,float(mass[vals[:,0].sum():].sum()))
def test_primari(ids,blocks):
    verifica(ids==STORIE and len(blocks)==72,'La decisione è consentita solo sulla coorte completa')
    rng=np.random.default_rng(SEED)
    boot=rng.integers(len(ids),size=(N_BOOT,len(ids)))
    person=rng.integers(3,size=(PLAN['n_perm'],len(ids)))
    corresp=rng.integers(2,size=(PLAN['n_perm'],len(ids)))
    output=[];audit=[]
    for j,(test,pick) in enumerate(zip(['T1','T2','T3'],[person,person,corresp])):
        a=np.stack([r[j] for r in blocks])
        np.testing.assert_allclose(a.sum(axis=1),1.,atol=TOL,rtol=0.)
        obs=float(a[:,0].mean())
        low,high=ic(a[:,0],boot)
        null=a[np.arange(len(ids)),pick].mean(axis=1)
        n_ext=int((null>=obs-TOL).sum())
        p=(n_ext+1)/(len(null)+1)
        output.append(dict(test=test,famiglie=len(ids),confronti=len(ids)*[12,36,36][j],
                           quota=obs,caso=1/a.shape[1],vantaggio=obs-1/a.shape[1],IC95_basso=low,
                           IC95_alto=high,estremi=n_ext,p_unilaterale=p,p_esatto=probabilita_esatta(a,[72,216,72][j])))
        audit.extend(dict(storia=i,test=test,riallineamento=k,quota=float(v)) for i,row in zip(ids,a) for k,v in enumerate(row))
    t=pd.DataFrame(output)
    t['p_Holm']=holm(t.p_unilaterale)
    t['p_esatto_Holm']=holm(t.p_esatto)
    t['supera']=(t.quota>t.caso+TOL)&(t.p_Holm<.05)
    return t,pd.DataFrame(audit)
np.testing.assert_allclose(holm([.03,.001,.02]),[.04,.003,.04])
def analisi(ids,scores,cos,ans):
    n=len(ids)
    verifica(scores.shape==(n,7,36,16) and cos.shape==(n,4,36,36,12),'Dimensioni non valide')
    verifica(np.isfinite(scores).all() and np.isfinite(cos).all() and max(abs(scores).max(),abs(cos).max())<=1+TOL,'Valori non validi')
    verifica(ans.id.tolist()==[r['id'] for i in ids for r in BY[i]] and ans.gold.tolist()==[r['gold'] for i in ids for r in BY[i]],'Ordine risposte diverso')
    np.testing.assert_allclose(scores.mean(axis=-1).ravel(),ans.proiezione.to_numpy(),rtol=0,atol=TOL)
    probs=ans.p_UNKNOWN.to_numpy().reshape(n,7,36)
    fam=[];trip=[];ident=[];bands=[];layers=[];tests=[]
    for j,i in enumerate(ids):
        s=scores[j].mean(axis=-1)
        sim=cos[j,:,:,20:,:].mean(axis=2)
        a,b,c=prove(i,s,sim)
        tests.append([a,b,c])
        roles0=roles(i)[:,0]
        tri=fisso(i,s[3])
        alt=domanda(i,s[3:6].T)
        u1=np.argmax(roles0[TRI]==2,axis=1)
        u2=(roles0+1)%3
        for test,values,credit,loc in [('T1',s[3,TRI],tri[:,0],u1),('T2',s[3:6].T,alt[:,0],u2)]:
            for k,(rr,h,l) in enumerate(zip(values,credit,loc)):
                configs=TRI[k].tolist() if test=='T1' else [k]*3
                views=['N']*3 if test=='T1' else ['N','N1','N2']
                tmp={item(i,v,d)['gold']:float(z) for v,d,z in zip(views,configs,rr)}
                verifica(set(tmp)==set(STATI) and tmp['UNKNOWN']==rr[l],'Riferimento terna errato')
                trip.append(dict(storia=i,test=test,terna=k,id_alternative='|'.join(item(i,v,d)['id'] for v,d in zip(views,configs)),
                         **tmp,margine=tmp['UNKNOWN']-max(tmp['NO'],tmp['YES']),credito_U=h))
        means=np.array([s[3,roles0==r].mean() for r in range(3)])
        lexical=trigrammi(i)
        rec=dict(storia=i,T1=a[0],T2=b[0],T3=c[0],N_esatto=quote(sim[2])[:,0].mean(),T1_pUNKNOWN=fisso(i,probs[j,3])[:,0].mean(),
                 T2_pUNKNOWN=domanda(i,probs[j,3:6].T)[:,0].mean(),N_trigrammi=quote(lexical[2])[:,0].mean(),
                 media_N_YES=means[0],media_N_NO=means[1],media_N_UNKNOWN=means[2],
                 U_meno_YES=means[2]-means[0],U_meno_NO=means[2]-means[1],
                 U_primo_sulle_medie=int(means[2]-max(means[:2])>TOL))
        for k,v in enumerate(VISTE[:4]):rec['collegamenti_'+v]=fisso(i,s[k])[:,0].mean()
        rel=relazioni(sim[3])
        rec.update(margine_R=float(np.mean(rel[:,0]-rel[:,1])),collegamenti_R=fisso(i,s[6])[:,0].mean())
        fam.append(rec)
        cc=candidati(i)
        for band,(lo,hi) in BANDS.items():
            sm=cos[j,:,:,lo:hi,:].mean(axis=2)
            margins=sm[:,:,0]-sm[:,:,1:].max(axis=2)
            right=margins>TOL
            credits=quote(sm)[:,:,0]
            text=quote(lexical)[:,:,0]
            for k,v in enumerate('PQN'):
                bands.append(dict(storia=i,fascia=band,vista=v,quota=credits[k].mean(),primi=int(right[k].sum()),
                    quota_trigrammi=text[k].mean(),stabili_tutte=int(np.all(right[:3],axis=0).sum()),quota_R=quote(relazioni(sm[3]))[:,0].mean()))
            if band==MAIN:
                for k in range(36):
                    r=dict(storia=i,config=k,gold=STATI[roles0[k]],primo_in_tutte=int(right[:3,k].all()),
                        R_stesso=rel[k,0],R_scambio=rel[k,1],R_margine=rel[k,0]-rel[k,1],R_credito=quote(rel)[k,0])
                    for l,v in enumerate('PQN'):
                        other=int(sm[l,k,1:].argmax())+1
                        r.update({v:int(right[l,k]),'credito_'+v:credits[l,k],'trigrammi_'+v:text[l,k],
                                  'margine_'+v:margins[l,k],'concorrente_'+v:int(cc[k,other]),
                                  'rango_'+v:float(1+(sm[l,k]>sm[l,k,0]+TOL).sum()+.5*(np.abs(sm[l,k,1:]-sm[l,k,0])<=TOL).sum())})
                    ident.append(r)
        for ell in range(36):
            line=dict(storia=i,strato=ell+1,recupero_N=quote(cos[j,2,:,ell,:])[:,0].mean(),relazione_R=quote(relazioni(cos[j,3,:,ell,:]))[:,0].mean())
            if ell>=20:
                z=scores[j,:,:,ell-20]
                line.update(collegamenti=fisso(i,z[3])[:,0].mean(),domande=domanda(i,z[3:6].T)[:,0].mean())
            layers.append(line)
    tables={'famiglia':pd.DataFrame(fam),'terne':pd.DataFrame(trip),'identita':pd.DataFrame(ident),
          'fasce':pd.DataFrame(bands),'strati':pd.DataFrame(layers),
          'primo_token':ans.groupby(['vista','gold','primo']).size().rename('n').reset_index(),
          'comportamento':ans.groupby(['vista','gold']).agg(n=('id','size'),corretti=('esatto','sum'),
                       accuratezza=('esatto','mean'),p_U=('p_UNKNOWN','mean'),proiezione=('proiezione','mean')).reset_index()}
    # Verifica indipendente delle fasce tramite espliciti numeri di strato (inclusivi).
    for band_name in BANDS:
        a0,a1=map(int,band_name.split('-'))
        pos=np.flatnonzero((np.arange(1,37)>=a0)&(np.arange(1,37)<=a1))
        m=np.take(cos,pos,axis=3).mean(axis=3)
        ok=m[:,:3,:,0]-m[:,:3,:,1:].max(axis=-1)>TOL
        t=tables['fasce']
        t=t[t.fascia==band_name].set_index(['storia','vista'])
        for k,v in enumerate('PQN'):
            tab=t.xs(v,level='vista').loc[ids]
            np.testing.assert_array_equal(tab.primi.to_numpy(),ok[:,k].sum(axis=1))
            np.testing.assert_array_equal(tab.stabili_tutte.to_numpy(),ok.all(axis=1).sum(axis=1))
            np.testing.assert_allclose(tab.quota_R.to_numpy(),quote(relazioni(m[:,3]))[:,:,0].mean(axis=1),rtol=0,atol=TOL)
    tb=tables['terne'];fam=tables['famiglia'];ident=tables['identita']
    for k in ['T1','T2']:
        np.testing.assert_allclose(tb[tb.test==k].groupby('storia').credito_U.mean().loc[ids],fam[k],atol=TOL)
    np.testing.assert_allclose(ident.groupby('storia').credito_N.mean().loc[ids],fam.N_esatto,atol=TOL)
    np.testing.assert_allclose(ident.groupby('storia').R_credito.mean().loc[ids],fam.T3,atol=TOL)
    if ids==STORIE:
        tables['primari'],tables['riallineamenti']=test_primari(ids,tests)
        keys=['U_meno_YES','U_meno_NO','T1_pUNKNOWN','T2_pUNKNOWN','N_trigrammi','N_esatto','margine_R','collegamenti_R','U_primo_sulle_medie']
        boot=np.random.default_rng(SEED).integers(n,size=(N_BOOT,n))
        secondary=[]
        for k in keys:
            low,high=ic(fam[k],boot)
            secondary.append(dict(misura=k,media=fam[k].mean(),IC95_basso=low,IC95_alto=high))
        tables['diagnostica']=pd.DataFrame(secondary)
    return tables

def decisione(tables):
    t=tables['primari'].set_index('test')
    f=tables['famiglia']
    delta=(f.U_meno_YES.mean()>TOL and f.U_meno_NO.mean()>TOL)
    trasferisce=bool(t.at['T1','supera'] and t.at['T2','supera'] and delta)
    relazione=bool(t.at['T3','supera'])
    msg=('L’asse congelato supera entrambe le prove su UNKNOWN e batte entrambe le alternative in media.' if trasferisce else
         'Il criterio congiunto di trasferimento dell’asse per UNKNOWN non è raggiunto.')
    msg+=(' La configurazione delle tre persone resta riconoscibile in media dopo il cambio dei gruppi.' if relazione else
          ' Il riconoscimento delle tre relazioni dopo il cambio dei gruppi non supera il criterio fissato.')
    if ((t.p_Holm<.05)!=(t.p_esatto_Holm<.05)).any():msg+=' Le due stime di significatività discordano alla soglia del 5%. Serve cautela.'
    return trasferisce,relazione,msg

verifica(RUNID=='77d5340b190945df' and jread('protocollo')==PLAN,'Protocollo incompatibile')
verifica(jread('famiglie')==D['famiglie'],'Famiglie non coerenti')
with np.load(io.BytesIO(Z.read('asse_congelato.npz')),allow_pickle=False) as aa:
    verifica(np.array_equal(aa['asse'],AX) and aa['strati'].tolist()==list(range(21,37)),'Asse alterato')
def confronta(a,b):
    b=b.copy()
    for col in a.columns:
        if col in b and a[col].isna().any():b[col]=pd.to_numeric(b[col].replace('',np.nan))
    pd.testing.assert_frame_equal(a.reset_index(drop=True),b.reset_index(drop=True),check_dtype=False,
                                  check_exact=False,atol=2.e-12,rtol=0.)
controlli={'logica':AUDIT,'bilanciamento':CHECKS,'lessico':LEX,'stimoli':pd.DataFrame(ROWS)}
for k,a in controlli.items():confronta(a,tread(k))
report=dict(piano=RUNID,archivio=SOURCE.name,file_verificati=len(man),verifica_logica=len(ROWS),token_previsti=N_TOK)
if 'misure.npz' in man:
    res=jread('esito')
    ids=res['famiglie']
    verifica(ids==[i for i in STORIE if i in ids] and set(PILOTA)<=set(ids),'Famiglie incomplete')
    verifica(res['piano']==RUNID and res['completo']==(ids==STORIE) and res['richieste']==len(ids)*NB,'Riepilogo')
    verifica(('primari.csv' in man)==(ids==STORIE),'Statistica sul campione incompleto')
    verifica(jread('token')==PREDTOK,'Token differenti da quelli attesi')
    ans=tread('risposte')
    verifica(len(ans)==len(ids)*NB and ans.id.is_unique,'Risposte incomplete')
    for r in ans.itertuples():
        t=PREDTOK[r.id]
        verifica(len(t)==r.n_token and sha(np.array(t,dtype='<i4').tobytes())==r.sha_input,'Hash token errato')
        label=next((k for k in STATI if D['labels'][k]==[int(r.primo_id)]),'ALTRO')
        verifica(label==r.primo and int(label==r.gold)==r.esatto,'Primo token errato')
    rec=jread('blocchi')
    verifica([r['storia'] for r in rec]==ids,'Blocchi incompleti')
    for i,r in zip(ids,rec):
        keys=[a['id'] for a in BY[i]]
        verifica(r['piano']==RUNID and r['ids']==keys and r['input']==sha([PREDTOK[k] for k in keys]),'Ricevuta incoerente')
    with np.load(io.BytesIO(Z.read('misure.npz')),allow_pickle=False) as z:
        verifica(z['storie'].tolist()==ids and z['viste_proiezioni'].tolist()==VISTE and z['viste_coseni'].tolist()==['P','Q','N','R'],'Ordine degli indici')
        verifica(z['strati_coseni'].tolist()==list(range(1,37)) and z['strati_proiezioni'].tolist()==list(range(21,37)),'Strati inattesi')
        verifica(np.array_equal(z['candidati'],np.stack([candidati(i) for i in ids])),'Alternative alterate')
        tables=analisi(ids,z['proiezioni'],z['coseni'],ans)
    for k,t in tables.items():
        tab=tread(k)
        if k=='fasce' and sha(SOURCE.read_bytes())=='351f34263c0c1df50574ee6a28745d819b648eded11b2956b52ac140279c5a55':
            fields=['quota','primi','quota_trigrammi','stabili_tutte','quota_R']
            np.testing.assert_allclose(tab.loc[tab.fascia.eq('1-20'),fields],tab.loc[tab.fascia.eq('1-36'),fields])
            confronta(t[t.fascia!='1-20'],tab[tab.fascia!='1-20'])
            print('Archivio originale. Ricalcolata la fascia 1–20. I suoi dati esportati nella versione precedente duplicavano 1–36.')
        else:confronta(t,tab)
    verifica(int(tables['identita'].primo_in_tutte.sum())==res['primi_in_tutte'],'Conteggio della stabilità errato')
    report.update(famiglie=len(ids),completo=ids==STORIE,risultati_riprodotti=list(tables))
    if ids==STORIE:
        okU,okR,msg=decisione(tables)
        verifica(res['trasferimento_U']==okU and res['relazioni_R']==okR,'Decisione errata')
        print(tables['primari'].to_string(index=False))
        print(msg)
    controlli.update(tables)
else:
    verifica('esito.json' not in man and 'primari.csv' not in man,'ZIP risultati privo di misure')
    print('Verifica del solo disegno completata. Nessuna inferenza GPU in questo ZIP.')
if OUT is not None:
    OUT.mkdir(exist_ok=False,parents=True)
    for k,t in controlli.items():t.to_csv(OUT/(k+'.csv'),index=False)
    (OUT/'controllo.json').write_bytes(canon(report))
print('Verifica conclusa',report)

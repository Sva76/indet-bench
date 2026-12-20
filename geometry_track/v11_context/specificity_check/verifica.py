"""Verifica dell'audit con Python 3.10+ e la sola libreria standard.
python verifica.py
python verifica.py /percorso/IndetBench_v11-20261217T123435Z-1-001.zip
La seconda opzione richiede anche NumPy per rileggere i vettori esterni.
"""
import csv, json, hashlib, io, re, sys, itertools, statistics as st, zipfile
from pathlib import Path
from collections import Counter, defaultdict
base=Path(__file__).resolve().parent
def sha(data):
    return hashlib.sha256(data).hexdigest()
def require(ok, msg):
    if not ok: raise ValueError(msg)
def read(name):
    with (base/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def index(r):return r['storia'],r['forma'],r['versione']
def split(text):
    lines=text.splitlines()
    target=lines[-1].split()[1]
    mentions=set()
    rules=set()
    facts={}
    for i,line in enumerate(lines[1:-1],1):
        m=re.fullmatch(r'(\w+) (?:belongs|does not belong) to the (\w+) group\.',line)
        if m:
            facts[i]=(m[1],m[2])
            if m[1]==target:mentions.add(m[2])
        else:
            rules.update(re.findall(r'\b(\w+) group\b',line))
    return mentions,rules,facts
def prediction(text):
    # La funzione riceve il solo corpo. Ignora quantificatori, ordine, negazioni ed etichette.
    names,rules,_=split(text)
    n=len(names & rules)
    require(n in (1,2),'struttura fuori campione')
    return n==1
def changed(a,b):
    _,r,ff=split(a)
    _,r2,gg=split(b)
    require(r==r2 and ff.keys()==gg.keys(),'regole o fatti non allineati')
    loc=[i for i in ff if ff[i]!=gg[i]]
    require(len(loc)==2 and all(ff[i][1]==gg[i][1] for i in loc),'scambio anomalo')
    return sum(ff[i][1] in r for i in loc)
def terms(t):
    return Counter(re.findall(r'\w+|[^\w\s]',t))
def verify():
    hashes=json.loads((base/'SHA256.json').read_text())
    for file,h in hashes.items():require(sha((base/file).read_bytes())==h,'Integrità '+file)
    cases=read('testi_v11.csv')
    keys={index(r):r for r in cases}
    require(len(cases)==len(keys)==4000,'copertura')
    triples=defaultdict(dict)
    q=Counter()
    for r in cases:
        q[r['fase'],prediction(r['body'])==(r['C']=='UNKNOWN')]+=1
        triples[r['storia'],r['forma']][r['versione']]=r['body']
    print('Stato ignoto di C riconosciuto con la sola sovrapposizione fra gruppi',q)
    require(sum(v for (f,w),v in q.items() if w)==4000,'conteggio indizio')
    results=[]
    for (_,f),group in triples.items():
        a,b,c=[group[k] for k in ('V1','V3','CTRL')]
        require(terms(a)==terms(b)==terms(c),'lessico')
        results.append((changed(a,b),changed(a,c)))
    print('Righe modificate con gruppo richiamato nelle regole, V3 e CTRL',Counter(results))
    require(Counter(results)=={(1,0):800},'rilevanza')
    old=read('testi_v115.csv')
    overlap={index(r) for r in old if r['body']==keys[index(r)]['body'] and keys[index(r)]['fase']=='CONFERMA'}
    print('Corpi coincidenti, storie coinvolte',len(overlap),len({x[0] for x in overlap}))
    require(len(old)==len(overlap)==750 and len({x[0] for x in overlap})==150,'sovrapposizione')
    by=defaultdict(list)
    for r in read('pilota_risposte.csv'):
        if r['versione'] in ['V1','V3','CTRL']:by[r['cella']].append(r)
    valid=set()
    for k,trio in by.items():
        require(len(trio)==3,'trio incompleto')
        if all(r['risposta'].strip()=='NO' and r['arresto_eos']=='True' for r in trio) and len({(r['token_output'],r['n_token'],r['ultimo_token']) for r in trio})==1:
            valid.add(k)
    cells={r['cella']:r for r in read('H2_ricostruito.csv')}
    require(len(by)==len(cells)==200 and valid=={k for k in cells if cells[k]['NO_identico']=='1'},'filtro NO')
    print('H2 con NO identico',len(valid),'su',len(by),sorted(valid))
    print('H2 descrittivo su tutte le forme e storie',st.mean(float(r['H2']) for r in cells.values()))
    diads=read('inversioni.csv')
    d=[float(r['angolo_F_T'])-float(r['angolo_F_L']) for r in diads]
    require(len(d)==len(set(map(abs,d)))==10 and all(d),'verificare i pareggi prima di calcolare i ranghi')
    s=sorted(d,key=abs)
    w=sum(i+1 for i,v in enumerate(s) if v>0)
    null=[sum((j+1)*v for j,v in enumerate(bits)) for bits in itertools.product((0,1),repeat=10)]
    p=sum(abs(v-27.5)>=abs(w-27.5) for v in null)/len(null)
    print('T-L media, mediana, media assoluta, estremi',st.mean(d),st.median(d),st.mean(map(abs,d)),min(d),max(d))
    print('Wilcoxon convenzionale, solo descrittivo',min(w,55-w),p)
    if len(sys.argv)>1:raw_vectors(sys.argv[1],cells)
    print('Verifiche completate.')
def raw_vectors(file,cells):
    import numpy as np
    fn='IndetBench_v11-20261217T123435Z-1-001.zip'
    with open(file,'rb') as f:
        h=hashlib.sha256()
        for b in iter(lambda:f.read(1024**2),b''):h.update(b)
    require(h.hexdigest()==json.loads((base/'fonti.json').read_text())[fn],'archivio pilota diverso')
    def angle(x,y):
        c=np.sum(x*y,axis=1)/np.sqrt((x*x).sum(1)*(y*y).sum(1))
        return np.degrees(np.arccos(c.clip(-1,1)))
    with zipfile.ZipFile(file) as z:
        prefix=next(n[:-len('SHA256.json')] for n in z.namelist() if n.endswith('/esplorazione/SHA256.json'))
        man=json.loads(z.read(prefix+'SHA256.json'))
        rows=defaultdict(list)
        for r in csv.DictReader(io.StringIO(z.read(prefix+'Qwen3-8B/risposte.csv').decode())):
            if r['kind']=='solo' and r['versione'] in ('V1','V3','CTRL'):rows[r['blocco']].append(r)
        by=defaultdict(dict);err=[]
        for k,h in sorted(man.items()):
            raw=z.read(prefix+k)
            require(sha(raw)==h,'SHA-256 '+k)
            if not k.endswith('/stati.npy'):continue
            X=np.load(io.BytesIO(raw),allow_pickle=False)
            for r in rows[k.split('/')[-2]]:
                i=r['cella']
                by[i][r['versione']]=X[int(r['offset']),1:].astype(float)
                if len(by[i])==3:
                    a,b,c=[by[i][j] for j in ('V1','V3','CTRL')]
                    e=(angle(a,b)-angle(a,c)).mean()
                    err.append(abs(float(cells[i]['H2'])-e))
                    del by[i]
        require(not by and len(err)==200 and max(err)<1e-8,'ricalcolo vettoriale')
        print('File verificati, confronti, errore massimo in gradi',len(man),len(err),max(err))
if __name__=='__main__':verify()

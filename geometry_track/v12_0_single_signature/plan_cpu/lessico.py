"""Confronto puramente testuale per il piano v12.0. Richiede Python standard."""
import collections,csv,gzip,math,json,re,sys,pathlib
def run(path,folder):
    rows=json.loads(gzip.decompress(path.read_bytes()))['stimoli']
    index={(r['storia'],r['pannello'],r['gold'],r['maschera'],r['vista']):r for r in rows}
    def bow(r):return collections.Counter(re.findall(r'\w+|[^\w\s]',r['testo'].lower()))
    def cosine(x,y):return sum(val*y[key] for key,val in x.items())/math.sqrt(sum(v*v for v in x.values())*sum(v*v for v in y.values()))
    def slot(r):
        q=r['testo'].splitlines()[-2]
        t=q.split()[1]
        xs=[]
        for s in r['testo'].splitlines()[:-2]:
            if s.startswith(t+' ') and 'whenever' not in s:
                words=s[:-1].split()
                xs.append(words[-2] if words[-1]=='group' else words[-1])
        assert len(xs)==1
        return xs[0]
    scores=[]
    def rank(quant,ix):
        best=max(quant)
        return int(abs(quant[ix]-best)<=1e-12)/sum(abs(x-best)<=1e-12 for x in quant)
    for panel in ['M','H']:
        refs=[r for r in rows if r['pannello']==panel and r['vista']=='O']
        for view in 'PQN':
            by=collections.defaultdict(list)
            for x in refs:
                opts=list(dict.fromkeys(r['testo'] for r in refs if (r['forma'],r['gold'])==(x['forma'],x['gold'])))
                inp=index[x['storia'],panel,x['gold'],-1,view]
                sims=[cosine(bow(inp),bow(dict(testo=t))) for t in opts]
                by[x['testo']].append(rank(sims,opts.index(x['testo'])))
            scores.append([panel,view,'inventario_parole',len(by),sum(sum(v)/len(v) for v in by.values())/len(by)])
    refs=[r for r in rows if r['pannello']=='R' and r['vista']=='O']
    for view in 'PQN':
        base8=[];base2=[];simple=[]
        for x in refs:
            i=x['storia'];g=x['gold'];m=x['maschera'];a=['YES','NO','UNKNOWN'].index(g)
            u=index[i,'R',g,m,view]
            pool=[index[i,'R',g,j,'O'] for j in range(8)]
            sims=[cosine(bow(u),bow(v)) for v in pool]
            base8.append(rank(sims,m));base2.append(rank([sims[m],sims[m^(1<<a)]],0))
            simple.append(rank([int(slot(u)==slot(pool[j])) for j in [m,m^(1<<a)]],0))
        for mode,arr in [('inventario_parole_8',base8),('inventario_parole_2',base2),('gruppo_del_soggetto_2',simple)]:
            scores.append(['R',view,mode,len(arr),sum(arr)/len(arr)])
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'controllo_testuale.csv').open('w',encoding='utf8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(['pannello','vista','metodo','n','top1']);writer.writerows(scores)
    for row in scores:print(*row)
if __name__=='__main__':run(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))

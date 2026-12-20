"""IndetBench A1 | Ricalcolo su estratti storici con Python 3.10+ e pandas. Uso: python verifica.py"""
from pathlib import Path
import hashlib, json
from lettori import parse_output, v10_output
import pandas as pd
ROOT=Path(__file__).resolve().parent
def check(ok):
    if not ok: raise ValueError('Verifica fallita')
def table(n):return pd.read_csv(ROOT/'dati_precedenti'/(n+'.csv'),keep_default_na=False)
if (ROOT/'SHA256.json').is_file():
    for k,h in json.loads((ROOT/'SHA256.json').read_text()).items():
        check(hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==h)
spec=json.loads((ROOT/'dati_precedenti'/'specifiche.json').read_text())
check(len({spec['v10']['revision'],spec['v11']['revisioni']['Qwen/Qwen3-8B'],spec['v112']['revisione'],spec['v113']['revisione']})==1)
a=table('v10')
check(len(a)==256 and a.row_id.is_unique and a.parsed.eq('ALTRO').all())
old=[v10_output(x.generated_long,not x.truncated).replace('TRONCATA','TRONCATO') for x in a.itertuples()]
check(old==a.parsed_long.tolist())
a['ultima']=[parse_output(x.generated_long,not x.truncated)[1] for x in a.itertuples()]
q=a[(a.operator=='AND')&~a.negated&~a.b_truth&(a.c_truth=='UNKNOWN')]
print('v10 · lunga\n',pd.crosstab(a.gold,a.parsed_long),'\nConfronto lettori\n',pd.crosstab(a.parsed_long,a.ultima))
print('AND con B falsa e C ignota\n',q[['row_id','gold','parsed_long','ultima']])
check((len(q),q.parsed_long.eq('NO').sum(),a.truncated.sum(),a.gold.eq(a.parsed_long).sum(),a.gold.eq(a.ultima).sum())==(8,7,35,221,177))
v=table('v11')
ids={'NO':[8996],'YES':[14004],'UNKNOWN':[51378]}
check(len(v)==1000 and v.id.is_unique and v.lunga.all() and v.arresto_eos.all() and v.n_nuovi.eq(1).all())
for r in v.itertuples():
    check(r.risposta==r.label==r.risposta_lunga==r.greedy_breve==v10_output(r.risposta,True))
    check(parse_output(r.risposta,True)==(r.label,r.label) and json.loads(r.token_output)==ids[r.label])
check(v[v.gold=='NO'].label.value_counts().to_dict()==dict(NO=23,UNKNOWN=744,YES=33))
print('v11 · isolate\n',pd.crosstab(v.gold,v.label),'\nPer versione\n',pd.crosstab(v.versione,v.label))
passing=[]
for cell,g in v[v.versione.isin(['V1','V3','CTRL'])].groupby('cella'):
    check(len(g)==g.versione.nunique()==3)
    if g.risposta.eq('NO').all() and all(g[k].nunique()==1 for k in ('n_token','ultimo_token','token_output')):passing.append(cell)
print('v11 · ammesse per la risposta fissa',passing)
check(len(passing)==2 and v.cella.nunique()==200)
c=table('v112');e=table('v113')
for df in [c,e]:
    df['utente']=[json.loads(txt)[-1]['content'] for txt in df.chat]
    df['corpo']=df.utente.map(lambda x:x[x.index('Records from'):])
    df['ok']=df.label.eq(df.attesa)
    df['sistema']=df.chat.map(lambda x:next((z['content'] for z in json.loads(x) if z['role']=='system'),''))
idx=['storia','forma','versione']
check(c.groupby(idx).size().eq(3).all() and c.groupby(idx).corpo.nunique().eq(1).all() and len(c)==216)
check(c.eos.all() and c.label.isin(ids).all())
print('v11.2 · stesso corpo in tutti i formati\n',c.groupby(['formato','attesa']).ok.agg(['sum','size']))
print('Famiglie con tutte le 6 congiunzioni corrette\n',c.groupby(['formato','storia']).ok.all().groupby(level=0).sum())
def sub(d,col,x):return d[d[col]==x].set_index(idx).sort_index()
cb=sub(c,'formato','breve');ec=sub(e,'prova','insieme');er=sub(e,'prova','replica')
check(len(cb)==len(ec)==len(er)==72 and cb.utente.equals(ec.utente) and cb.attesa.equals(ec.attesa))
check((cb.sistema!=ec.sistema).all() and cb.sha_token.equals(er.sha_token) and cb.label.equals(er.label))
print('v11.2 breve e v11.3 insieme · corrette a parità di messaggio utente')
print(pd.DataFrame({'breve':cb.groupby(level='versione').ok.sum(),'insieme':ec.groupby(level='versione').ok.sum()}))
solo=e[(e.prova=='C')&e.versione.isin(['V3','V4'])]
check(solo.attesa.eq('UNKNOWN').all() and solo.sistema.nunique()==1 and len(solo)==24)
for _,group in solo.groupby('storia'):
    one,two=group.utente.apply(str.splitlines)
    changes=[(x,y) for x,y in zip(one,two,strict=True) if x!=y]
    check(len(changes)==2 and all(x.split()[1:]==y.split()[1:] and 'belongs to' in x for x,y in changes))
    check(sorted(x.split()[0] for x,y in changes)==sorted(y.split()[0] for x,y in changes))
p=solo.pivot(index='storia',columns='versione',values='label')
print('v11.3 · C sola con B falsa (righe) e vera (colonne)\n',pd.crosstab(p.V3,p.V4))
check((p.V3.eq('UNKNOWN').sum(),p.V4.eq('UNKNOWN').sum(),(p.V3.eq('UNKNOWN')&p.V4.eq('YES')).sum())==(8,1,7))
print('v11.9 · singole\n',table('v119_singole'))
d=table('v119_diadi');rev=d[d.primo==d.secondo.str[::-1]]
check(len(rev)==10 and len(d)==190)
print('v11.9 · medie su dieci inversioni\n',rev[['angolo_F_T','angolo_F_L']].mean())
print('Scarto assoluto medio',(rev.angolo_F_T-rev.angolo_F_L).abs().mean())
print(d[(d.primo+'-'+d.secondo).isin(['AB-AD','AB-BD','AD-BD','AB-BA'])])
p=table('v119_primo_token')
check(len(p)==25320 and p.primo.eq('NO').sum()==24936)
print('v11.9 · solo primo token\n',p.groupby(['primo','primo_id']).size())
print('Quote già calcolate nell’audit v11.9, medie dei rapporti quadratici\n',table('v119_quote')[['misura','media_quote']])
print('Verifica completata')

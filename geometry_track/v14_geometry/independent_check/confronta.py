"""Confronto statico fra sorgenti, registro e calcolo indipendente. Non avvia il notebook."""
from pathlib import Path
import analisi as A
import re, json,base64,gzip,sys
import pandas as pd,numpy as np
from collections import Counter
folder=Path(sys.argv[1])
A.readfiles(next(folder.glob('IndetBench_v14_Geometria_*zip')))
nb=json.loads((folder/'IndetBench_v14_Geometria_Colab.ipynb').read_bytes())
src=''.join(nb['cells'][3]['source'])
orig=json.loads(src.split('json.loads(r"""')[1].split('"""')[0])
piano=gzip.decompress(base64.b64decode(src.split('base64.b64decode("')[1].split('"')[0]))
assert piano==A.z.read('piano_testi.csv')==(folder/'piano_testi.csv').read_bytes()
assert A.z.read('protocollo.json')==(folder/'protocollo.json').read_bytes()
assert orig==json.loads(A.z.read('protocollo.json'))
assert not any(c.get('outputs') for c in nb['cells'])
for k,col in [('base','base'),('F1','F1_una_parola'),('F2','F2_ragionamento')]:
    assert A.sha(orig['istruzioni'][col].encode())==orig['istruzioni']['sha256'][k]
for c in nb['cells']:
    if c['cell_type']=='code':compile(''.join(c['source']),'notebook','exec')
for _,g in A.p.groupby(['famiglia','ordine']):
    assert len({tuple(sorted(x.split())) for x in g.passaggio})==1
for r in A.a.merge(A.t,on=['id','modello']).itertuples():
    labels=re.findall(r'answer\s*[:：]\s*[*"\x27\x60\[]*\s*(YES|NO|UNKNOWN)\b',r.F2_testo,re.I)
    assert (labels[-1].upper() if labels else ('TRONCATO' if r.F2_troncato else 'ALTRO'))==r.F2
    assert r.F1_testo.split()[0]==r.F1
    assert bool(re.search(r'answer\s*[:：]',r.F2_testo,re.I))==r.F2_R3_letto
out=Path('ricalcolo')
sig=pd.read_csv(out/'permutazioni.csv').query("scambi=='coppie'").set_index('modello')
agg=pd.read_csv(out/'riassunto.csv').set_index('modello')
for m in A.M:
    val=A.report['risultati'][m]['primario_R1_ignota_vs_falsa']
    key=val['specificita']
    assert np.isclose(val['p'],sig.loc[m,'p']) and np.isclose(val['soglia95_nulla'],sig.loc[m,'q95'])
    assert np.allclose([val['auc_max'],val['strato_max'],key['diff_media'],*key['ic']],
                       agg.loc[m,['auc_picco','strato_picco','delta','lo_autonomo','hi_autonomo']].to_numpy(dtype=float))
    assert agg.loc[m,'selezione_dispari']==key['strati']['scelto sulle pari']
    assert agg.loc[m,'selezione_pari']==key['strati']['scelto sulle dispari']
    assert val['esito']=='PRESENTE' and sig.loc[m,'p']<.05/3 and agg.loc[m,'lo_autonomo']>0
print('Protocollo, piano, letture F1 e F2, picchi, p, q95 e IC riprodotti. Gli indici del notebook iniziano da zero.')

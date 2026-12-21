"""Permutazioni R1. Usare da shell OPENBLAS_NUM_THREADS=2 python nullo.py file.zip cartella_vettori"""
from pathlib import Path
import numpy as np,ctypes as ct,subprocess,sys,time,json,tempfile
import analisi as A
import pandas as pd
def calcola(m,mat,run,sig,dest):
    U,F,_,_,_,_,_=A.ids4()
    n=len(U);d=mat.shape[-1]
    obs=A.summary[m].iloc[:,1].values
    counts=(len(sig)-1)//2
    table=np.empty((len(sig),len(obs)-1))
    start=time.monotonic()
    for l in range(1,len(obs)):
        x=mat[:,l].astype(float)
        z=x[np.c_[U,F]];z-=z.mean(1,keepdims=True)
        D=z[:,:4]-z[:,4:]
        var=(z*z).mean(1);var=(var.sum(0)-var)/(n-1)
        tot=sig@D.reshape(n*4,d)
        res=np.empty(len(sig))
        run(n,d,len(sig),6,z,D,var,tot,sig,res)
        table[:,l-1]=res
        A.check(abs(res[0]-obs[l])<1e-10,'Osservata non riprodotta')
        if l==1 or l%10==0 or l==len(obs)-1:
            print(m,l,round(time.monotonic()-start,1),'s',flush=True)
        if l in (1,len(obs)-1,int(np.argmax(obs))):
            for r in [1,counts,counts+1,2*counts]:
                u=np.where(sig[r].reshape(n,4)>0,U,F);v=np.where(u==U,F,U)
                score=A.scores(x,A.fits(x,u,v),u,v)[0].mean()
                A.check(abs(res[r]-score)<1e-10,'Verifica permutazione')
    maxes=table.max(1);res=[]
    pd.DataFrame({'coppie':maxes[1:counts+1],'famiglie':maxes[counts+1:]}).to_csv(dest/('nulli_'+m+'.csv'),index=False)
    for name,q in [('coppie',maxes[1:counts+1]),('famiglie',maxes[counts+1:])]:
        wins=int(np.sum(q>=maxes[0]))
        res.append(dict(modello=m,scambi=name,n=counts,osservata=maxes[0],massimo_nullo=q.max(),
                        q95=float(np.quantile(q,.95)),superamenti=wins,p=(1+wins)/(1+len(q))))
    print(res,flush=True)
    return res
def main():
    A.readfiles(sys.argv[1])
    path=Path(sys.argv[2]);dest=Path('ricalcolo');dest.mkdir(exist_ok=True)
    n=36;counts=1000
    rng=np.random.default_rng(1)
    S=np.ascontiguousarray(np.vstack([np.ones((1,n*4)),np.where(rng.random((counts,n*4))<.5,-1.,1.),
            np.repeat(np.where(np.random.default_rng(20261219).random((counts,n))<.5,-1.,1.),4,axis=1)]))
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        lib=Path(tmp)/'nullo.so'
        subprocess.run(['g++','-O3','-march=native','-fPIC','-shared','-fopenmp',str(Path(__file__).with_name('nullo.cpp')),'-o',str(lib)],check=True)
        fn=ct.CDLL(str(lib)).run
        fn.argtypes=[ct.c_int]*4+[np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')]*6;fn.restype=None
        for m in A.M:
            x=A.getmat(m,path)
            rows.extend(calcola(m,x,fn,S,dest))
            del x
            pd.DataFrame(rows).to_csv(dest/'permutazioni.csv',index=False)
if __name__=='__main__':main()

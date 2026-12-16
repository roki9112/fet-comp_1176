from fit import *
from scipy.optimize import minimize
import time
K=dict(gin=('a',2),Vp=('m',.15),Idss=('m',.3),Vb=('a',.2),Rt=('a',12),sc=('m',.15),dtap=('a',.2),Rrel=('m',.3),Rb=('m',.3),hp0=('m',.5),init=('a',.1))
def app(d,ks,z):
    d=dict(d)
    for k,v in zip(ks,z):
        t,s=K[k];d[k]=d[k]+s*v if t=='a' else d[k]*np.exp(s*v)
    return d
if __name__=='__main__':
    tr=load(TR);te=load(TE)
    with Pool(2) as P:
        def ev(d,S):return solve(P.map(one,[(vec(d),x,b) for x,b in S],chunksize=2))
        d=dict(V01,gin=-11)
        print('v0.1 test ESR %.2f'%(100*ev(d,te)[1]))
        T=time.time()
        for ks,it in((['gin','Rrel','Rb','dtap','sc'],110),(['Vb','Vp','Rt','Idss','gin','dtap'],130),(list(K),230)):
            f=lambda z:100*ev(app(d,ks,z),tr)[1]
            s=np.vstack([np.zeros(len(ks)),np.eye(len(ks))])
            r=minimize(f,np.zeros(len(ks)),method='Nelder-Mead',options=dict(maxfev=it,initial_simplex=s,adaptive=True))
            d=app(d,ks,r.x);w,e,per,sg=ev(d,te);print('train %.3f test %.3f spread %.2f'%(r.fun,100*e,np.std(20*np.log10(sg))),{k:float('%.4g'%d[k]) for k in K},round(time.time()-T),flush=True)
            json.dump(d,open('best.json','w'))

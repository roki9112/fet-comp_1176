from opt import *
from scipy.io import wavfile
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
if __name__=='__main__':
    tr=load(TR);te=load(TE)
    b=dict(V01,Vb=-3.3754,sc=.92,dtap=-float(sys.argv[1]),Rrel=2.4e6,Rb=19e3,hp0=6)
    # lib multiplies the already-updated ALL scg by sc
    with Pool(2) as P:
        def ev(d,S):return solve(P.map(one,[(vec(d),x,y) for x,y in S]))
        g=min(np.arange(-12,-2,.5),key=lambda g:ev(dict(b,gin=g),tr)[1]);d=dict(b,gin=g);w,e,per,s=ev(d,te);print('v0.2 fix parameterek, gin',g,'teszt ESR %.3f%%'%(100*e),'median %.3f'%(100*np.median(per)),'spread',np.std(20*np.log10(s)).round(3))
        al=[f for f in c if f not in TR];lin=solve(P.map(one,[(None,x,y) for x,y in te]))[1];print('linear',100*lin)
        E=solve(P.map(one,[(vec(d),x,y) for x,y in load(al)],chunksize=8));print('mind a',len(al),'nem hasznalt hang: ESR %.3f%%'%(100*E[1]),'90%%-os hang %.2f'%(100*np.percentile(E[2],90)))
    w=solve([one((vec(d),x,y)) for x,y in tr])[0]
    out=[];fig,ax=plt.subplots(2,2,figsize=(13,6.5));sel=[i for i in range(len(TE))][:6]
    for i in sel:
        x,y=te[i];m=feats(sim(vec(d),x)[0])@w;k=slice(20000,64000);gap=np.zeros(13000)
        out+=[np.clip(y[k],-1,1),gap,np.clip(m[k],-1,1),gap,gap]
    for a,i in enumerate(sel[:2]):
        x,y=te[i];m=feats(sim(vec(d),x)[0])@w;t=np.arange(len(x))/44.1;on=np.argmax(abs(x)>.2)
        env=lambda z:np.array([abs(z[j:j+441]).max() for j in range(0,len(z)-441,441)]);te_=np.arange(len(env(x)))*.01
        ax[a,0].plot(te_,env(x),c='.6',label='száraz');ax[a,0].plot(te_,env(y),c='C1',lw=3,label='valódi 1176LN');ax[a,0].plot(te_,env(np.clip(m,-1,1)),'k--',lw=1.2,label='FL-20 modell');ax[a,0].set_xlabel('s');ax[a,0].set_title('Burkológörbe');ax[a,0].legend()
        s=slice(on+2500,on+4000);ax[a,1].plot(t[s],y[s],c='C1',lw=3);ax[a,1].plot(t[s],m[s],'k--',lw=1.2);ax[a,1].set_xlabel('ms');ax[a,1].set_title('Hullámforma')
    plt.tight_layout();plt.savefig('FL-20 osszevetes.png',dpi=90)
    wavfile.write('FL-20 AB.wav',44100,(np.concatenate(out)*.7*32767).astype(np.int16))

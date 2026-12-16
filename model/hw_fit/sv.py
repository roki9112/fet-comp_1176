import os,sys,numpy as np,json
from scipy.io import wavfile
def rd(p):
    fs,a=wavfile.read(p); a=a.astype(float)/(32768 if a.dtype==np.int16 else 2**31 if a.dtype==np.int32 else 1)
    return (a[:,0] if a.ndim>1 else a),fs
if __name__=='__main__':
    d=set(os.listdir('x/dry'));l=set(os.listdir('x/limiter'));c=sorted(d&l)
    print(len(d),len(l),len(c),sorted(d-l)[:5],sorted(l-d)[:5],c[:3],c[-3:])
    R=[]
    for f in c:
        a,fs=rd('x/dry/'+f);b,f2=rd('x/limiter/'+f);n=min(len(a),len(b));A,B=a[:n],b[:n]
        N=1<<19;X=np.fft.irfft(np.fft.rfft(B,N)*np.conj(np.fft.rfft(A,N)));k=int(np.argmax(abs(X)));s=np.sign(X[k]);k=k if k<N//2 else k-N
        R.append((len(a),len(b),fs,f2,abs(a).max(),abs(b).max(),np.sqrt((A**2).mean()),np.sqrt((B**2).mean()),k,s))
    R=np.array(R)
    for i,n in enumerate('lena lenb fsa fsb pka pkb rmsa rmsb lag sign'.split()):print(n,np.percentile(R[:,i],[0,10,50,90,100]).round(5))
    np.save('R.npy',R);json.dump(c,open('c.json','w'))

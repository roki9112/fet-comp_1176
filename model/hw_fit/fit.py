import numpy as np,json,ctypes,sys
from multiprocessing import Pool
from sv import rd
from scipy.signal import lfilter
L=ctypes.CDLL('./lib.so');D=ctypes.POINTER(ctypes.c_double)
NAMES='gin Vp Idss Vb Rt sc dtap Rrel Rb Rp x xx hp0 init'.split()
def sim(p,x):
    p=np.asarray(p,float);y=np.zeros(len(x));g=np.zeros(len(x));x=np.ascontiguousarray(x)
    L.sim(*(a.ctypes.data_as(D) for a in(p,x,y,g)),len(x));return y,g
def lag(a,b):
    N=1<<18;X=np.fft.irfft(np.fft.rfft(b,N)*np.conj(np.fft.rfft(a,N)));return X
c=json.load(open('c.json'));rng=np.random.default_rng(5);perm=rng.permutation(len(c));TR=[c[i] for i in perm[:24]];TE=[c[i] for i in perm[24:72]]
NS=int(1.5*44100)
def load(fs):return [(rd('x/dry/'+f)[0][:NS+400],rd('x/limiter/'+f)[0][:NS+400]) for f in fs]
LG=range(-10,11)
def feats(y):
    cols=[np.roll(y,k) for k in LG]
    for f in(5,20,80):
        a=np.exp(-2*np.pi*f/44100);cols.append(lfilter([1-a],[1,-a],y))
    return np.stack(cols,1)
def mask(b):
    m=abs(b)<.97;m=np.convolve(~m,np.ones(25),'same')<.5;m[:21500]=False;m[NS:]=False;return m
def one(a):
    p,x,b=a;y=sim(p,x)[0] if p is not None else x
    F=feats(y);m=mask(b);F=F[m];t=b[m];return F.T@F,F.T@t,t@t
def solve(R):
    A=sum(r[0] for r in R);v=sum(r[1] for r in R);A=A+np.eye(len(A))*1e-7*np.trace(A)/len(A);w=np.linalg.solve(A,v)
    per=[(r[2]-2*w@r[1]+w@r[0]@w)/r[2] for r in R];s=[(w@r[1])/(w@r[0]@w) for r in R]
    return w,sum(r[2]-2*w@r[1]+w@r[0]@w for r in R)/sum(r[2] for r in R),per,s
V01=dict(gin=10,Vp=-2.2,Idss=4e-3,Vb=-3.38,Rt=174,sc=.92,dtap=-.422,Rrel=2.4e6,Rb=25e3,Rp=1e-3,x=0,xx=0,hp0=6,init=0)
def vec(d):return [d[n] for n in NAMES]

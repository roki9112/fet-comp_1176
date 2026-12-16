// FL-20 reference model: UREI 1176LN rev F values (factory schematic), volts / ohms / farads
#include <math.h>
#include <string.h>
typedef struct {
  // params
  double fs,h,ingain,scg,vtap,vb,Rb,Rp,Rrel,outg; int dout; double q,vp,beta,Rt; int ratio; double diodeIs,nvt,sch;
  // state
  double i,vc,vA,c19,c20,v5,dcx,dcy,u, t1, hs, fl, lp, hx,hy; double lastvd,lastvo;
} M;
static double ovf(double x,double*s){double r=sqrt(x*x+4*0.03*0.03);*s=.5*(1+x/r);return .5*(x+r);}
static void network(M*m){ // bias + threshold ladder, incl. the interaction that all-buttons exploits
  double ladder[5]={470+560+1500,470+560+1500,470+560+1500,470+560+1500,0};
  double Rc=2200+ladder[m->ratio]+150, q=m->q, Rl=2000*q+1e-3,Ru=2000*(1-q)+1e-3;
  double a=1/Rl+1/Ru+1/Rc,b=-1/Ru,c=1/Ru+1/1e4+1/3900., I1=-10/Rc,I2=-10/1e4;
  double det=a*c-b*b; m->vb=(I1*c-b*I2)/det;
  double ic=(m->vb+10)/Rc; double to[5]={150,620,1180,2680,150}; m->vtap=m->vb-ic*to[m->ratio];
  // audio ladder 56k-68k-56k-56k-47k, loaded by the GR amp input
  double lo[5]={47e3,103e3,159e3,227e3,47e3}, tot=(m->ratio==4)?103e3:283e3, Rin=76e3;
  double L=lo[m->ratio],Th=L*(tot-L)/tot; m->scg=L/tot*Rin/(Rin+Th)*9.5;
  if(m->ratio==4){M t=*m;t.ratio=3;network(&t);m->vtap=m->vb+(t.vtap-t.vb);m->scg=t.scg;} // ALL = 20:1 side chain + shifted bias (fitted to 6176 recordings)
}
static void setk(M*m,double att,double rel){ // knobs 1..7
  double p=(att-1)/6; double a=19e3*p; m->Rp=a*470/(a+470)+1e-3; m->Rb=19e3*(1-p);
  double y=1-(rel-1)/6; double lo=5e6*(1-y); m->Rrel=5e6*y+lo*270e3/(lo+270e3)+1; }
static void init(M*m,double fs){memset(m,0,sizeof*m);m->fs=fs;m->h=1/fs;m->ingain=.5;m->vp=-2.2;m->beta=4e-3/4.84;m->Rt=174;m->q=.635;m->outg=1;m->diodeIs=3e-12;m->nvt=.0274;m->sch=.92;}
static double preamp(M*m,double vin,double*N){
  const double Rs=27135; double i=m->i,g=.5*(m->vc+m->v5); if(g>.45)g=.45;
  double dd=-Rs, ds=dd*.5+90, dN=dd+m->Rt*(dd/360-.5), dg=.5*dN, vd=0,I=0;
  for(int k=0;k<2;k++){ vd=vin-Rs*i; I=vd/360-i*.5; double vs=vd*.5+90*i,n=vd+I*m->Rt,vg=g+.5*n,s1,s2;
    double os=ovf(vg-vs-m->vp,&s1),od=ovf(vg-vd-m->vp,&s2);
    double f=m->beta*(os*os-od*od)-i, df=2*m->beta*(os*s1*(dg-ds)-od*s2*(dg-dd))-1; i-=f/df; }
  m->i=i; vd=vin-Rs*i; I=vd/360-i*.5; *N=vd+I*m->Rt; m->lastvd=vd; return vd+I*(m->Rt+6800); }
static double sat(double x,double lp,double ln){double L=x>0?lp:ln,a=fabs(x)/L; a*=a;a*=a; return x/sqrt(sqrt(1+a));}
static void detector(M*m,double vo,double N){
  double h=m->h,y=vo-m->dcx+m->dcy*(1-2*M_PI*1.6*h); m->dcx=vo;m->dcy=y;
  double s=sat(y*m->scg*m->sch,13,13),e1=s-m->c19,e2=-s-m->c20; int one=e1>e2; double e=m->vtap+(one?e1:e2);
  double i5=(m->vc-N-m->v5)/4.4e6, il=(m->vc-m->vb)/m->Rrel+i5, hc=h/.22e-6;
  double k=1/(1+h/(m->Rp*.022e-6)),A=m->vc-hc*il+m->vA*k,B=hc+m->Rb+60+h*k/.022e-6,d=e-A,i=0;
  if(d>0){ double n=m->nvt,u=d/n+log(m->diodeIs); double r0=B*exp(u>0?0:u); // u=ln i
    if(d>.3){ double i0=(d-.5)/B; double u2=log(i0>1e-9?i0:1e-9); if(u2<u)u=u2; }
    if(d>.2)for(int j=0;j<3;j++){double x=exp(u); double f=B*x+n*(u-log(m->diodeIs))-d; u-=f/(B*x+n);} i=exp(u); (void)r0; }
  m->vc+=hc*(i-il); m->vA=(m->vA+h*i/.022e-6)*k; m->v5+=h*i5/.22e-6;
  m->c19+=h*((one?i:0)/6.8e-6-m->c19/.32); m->c20+=h*((one?0:i)/6.8e-6-m->c20/.32); }
static double step(M*m,double x){ double N,vo=preamp(m,x*m->ingain,&N); vo=sat(vo,13,9.5); m->lastvo=vo; detector(m,vo,N); return vo; }
static void settle(M*m){network(m);m->vc=m->vb;m->v5=m->vb;}

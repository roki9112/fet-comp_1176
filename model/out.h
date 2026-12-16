#include "fl20.h"
#include "fin.h"
static const double KV=13.79; // 0 dBFS peak = +22 dBu -> volts
static double relpot=2.4e6;
static void relset(M*m,double rel){double y=1-(rel-1)/6,lo=relpot*(1-y);m->Rrel=relpot*y+lo*270e3/(lo+270e3)+1;}
typedef struct{double phi,sx,sy,lp,dx,dy,t1;} O;
static double sat8(double x,double L){double a=fabs(x)/L;a*=a;a*=a;a*=a;return x/sqrt(sqrt(sqrt(1+a)));}
static double outst(O*o,double v,int D,double h){ // v: after OUTPUT pot
  double y=v-o->dx+o->dy*(1-2*M_PI*1.5*h);o->dx=v;o->dy=y; double w2=2*M_PI;
  if(!D){ // F: push-pull, lead network R33/C13
    double b0,a1=exp(-w2*15.4e3*h),z1=exp(-w2*13.2e3*h); double g=(1-a1)/(1-z1); (void)b0;
    double s=g*(y-z1*o->sx)+a1*o->sy;o->sx=y;o->sy=s; y=4.9*s; y-=2e-5*y*y*y/(1+y*y*.002); y=sat8(y,12.5);}
  else { y*=4.9; y+=.0008*y*y/(1+y*y*.002); y=sat(y,14,10.5);}
  double fl=D?8:5,ps=D?.08:.1,b=D?.01:0,f=o->phi+b; double dr=w2*fl*(f*(1+.5*f*f/(ps*ps))-b*(1+.5*b*b/(ps*ps)));
  y-=dr; o->phi+=h*y; double a=1-exp(-w2*(D?55e3:45e3)*h); o->lp+=a*(y-o->lp); return o->lp*2.2; }

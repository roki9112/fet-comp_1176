#include "../out.h"
#include <stdlib.h>
static double bess(double x){double s=1,t=1;for(int n=1;n<31;n++){t*=x/2/n*x/2/n;s+=t;}return s;}
// p: 0 ingain dB (FS->V at FET series R) 1 Vp 2 Idss 3 Vb 4 Rt 5 sidechain scale 6 vtap-vb 7 Rrel 8 Rb 9 Rp 10 C27/C5 11 C5 coupling(0..1) 12 t1 corner Hz 13 init offset
void sim(const double*p,const double*x,double*y,double*gv,int n){
  static __thread double fir[161];static __thread int ok=0;int os=4,N=161;if(!ok){double s=0;for(int i=0;i<N;i++){double q=i-80;fir[i]=(q==0?.25:sin(M_PI*q/4)/(M_PI*q))*bess(5.65*sqrt(fmax(0,1-q*q/6400)))/bess(5.65);s+=fir[i];}for(int i=0;i<N;i++)fir[i]/=s;ok=1;}
  M m;init(&m,176400);m.ratio=4;network(&m);m.vp=p[1];m.beta=p[2]/(p[1]*p[1]);double scg=m.scg;m.vb=p[3];m.Rt=p[4];m.scg=scg*p[5];m.sch=1;m.vtap=m.vb+p[6];m.Rrel=p[7];m.Rb=p[8];m.Rp=p[9];m.vc=m.vb+p[13];m.v5=m.vb+p[13];m.ingain=1;
  double g=pow(10,p[0]/20),t1=0,kt=2*M_PI*p[12]*m.h;int L=n*4+400;double*o=calloc(L,8);
  for(int k=0;k<n+45;k++)for(int s=0;s<4;s++){double v=0;for(int j=0;s+4*j<N;j++){int i=k-j;if(i>=0&&i<n)v+=fir[s+4*j]*x[i];}v*=4*g;t1+=kt*(v-t1);o[k*4+s]=step(&m,v-t1);if(s==0&&k>=20&&k-20<n&&gv)gv[k-20]=.5*(m.vc+m.v5);}
  for(int k=0;k<n;k++){double a=0;int c=(k+40)*4;for(int j=0;j<N;j++)if(c-j>=0)a+=fir[j]*o[c-j];y[k]=a;}free(o);}

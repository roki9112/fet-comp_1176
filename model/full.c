#include "out.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#define DB(x) (20*log10(x))
typedef struct{M m;O o;double t1,fir[200],xb[128],yb[1024];int os,ip,op;double gi,go,mix;int D;}C;
static double bess(double x){double s=1,t=1;for(int n=1;n<31;n++){t*=x/2/n*x/2/n;s+=t;}return s;}
static void cinit(C*c,double sr,int r,double in,double out,double at,double re,int D){memset(c,0,sizeof*c);c->os=sr<5e4?4:sr<1e5?2:1;init(&c->m,sr*c->os);c->m.ratio=r;setk(&c->m,at,re);relset(&c->m,re);settle(&c->m);c->D=D;
 c->gi=pow(10,-45*(1-in/10)/20)*fmin(in,1);c->go=pow(10,-32*(1-out/10)/20)*fmin(out,1);int N=c->os*40+1;double s=0;if(c->os>1){for(int i=0;i<N;i++){double x=i-(N-1)*.5,q=2*x/(N-1);c->fir[i]=(x==0?1./c->os:sin(M_PI*x/c->os)/(M_PI*x))*bess(5.65*sqrt(fmax(0,1-q*q)))/bess(5.65);s+=c->fir[i];}for(int i=0;i<N;i++)c->fir[i]/=s;}}
static double run(C*c,double x){double wet=0;if(c->os>1){c->ip=(c->ip+1)&63;c->xb[c->ip]=c->xb[c->ip+64]=x;}
 for(int p=0;p<c->os;p++){double v=x;if(c->os>1){v=0;for(int k=0;p+k*c->os<=c->os*40;k++)v+=c->fir[p+k*c->os]*c->xb[c->ip+64-k];v*=c->os;}
  v*=KV*c->gi;c->t1+=2*M_PI*6*c->m.h*(v-c->t1);double y=outst(&c->o,step(&c->m,v-c->t1)*c->go,c->D,c->m.h);
  if(c->os>1){c->op=(c->op+1)&511;c->yb[c->op]=c->yb[c->op+512]=y;if(!p){wet=0;for(int k=0;k<=c->os*40;k++)wet+=c->fir[k]*c->yb[c->op+512-k];}}else wet=y;}return wet/KV;}
static double tn(C*c,double sr,double f,double db,double*H){double a=pow(10,db/20),w=2*M_PI*f/sr,cc[10]={0},s[10]={0};long ns=2*sr,n=(long)(sr/2);for(long k=0;k<ns+n;k++){double y=run(c,a*sin(w*k));if(k>=ns)for(int j=1;j<10&&j*f<sr/2;j++){cc[j]+=y*cos(w*j*k);s[j]+=y*sin(w*j*k);}}double f1=hypot(cc[1],s[1])*2/n,t=0;for(int j=2;j<10;j++)t+=cc[j]*cc[j]+s[j]*s[j];H[0]=sqrt(t)*200/n/f1;return DB(f1/a);}
int main(){C c;double H[10];char*nm[]={"4","8","12","20","ALL"};double srs[]={44100,48000,96000,192000};
 for(int s=0;s<4;s++){double sr=srs[s];printf("sr %.0f  F resp(no GR):",sr);double fr[]={20,100,1000,10000,15000,18000,20000};for(int D=0;D<2;D++){double r=0;for(int k=2;k>=0;k-=2)if(k==2){cinit(&c,sr,0,5,6,4,4,D);r=tn(&c,sr,1000,-50,H);}for(int k=0;k<7;k++){cinit(&c,sr,0,5,6,4,4,D);printf(" %.2f",tn(&c,sr,fr[k],-50,H)-r);}printf(" |");}printf("\n");
  for(int r=0;r<5;r++){printf(" %s:",nm[r]);for(double l=-30;l<=0;l+=6){cinit(&c,sr,r,5,6,4,4,0);double g=tn(&c,sr,1000,l,H);printf("  %.0f>%.1f(%.2f%%)",l,l+g,H[0]);}cinit(&c,sr,r,5,6,4,4,1);double g=tn(&c,sr,1000,-12,H);printf("  D@-12>%.1f(%.2f%%)\n",-12+g,H[0]);}}
 // latency
 cinit(&c,48000,0,5,6,4,4,0);double pk=0;int pi=0;for(int k=0;k<200;k++){double y=fabs(run(&c,k==10?.001:0));if(y>pk){pk=y;pi=k;}}printf("latency %d\n",pi-10);
 // torture
 int bad=0;double mx=0;srand(1);for(int t=0;t<240;t++){double sr=srs[t%4];cinit(&c,sr,t%5,(t/4%3)*5,10,(t%3)*3+1,(t/3%3)*3+1,t&1);for(long k=0;k<sr/2;k++){double x=(k/2000%2?4.:.001)*(t%2?(rand()/(double)RAND_MAX*2-1):sin(2*M_PI*(40+t*70)*k/sr));double y=run(&c,x);if(!isfinite(y))bad++;if(fabs(y)>mx)mx=fabs(y);}}printf("torture: nonfinite %d, max %.2f\n",bad,mx);
 // aliasing: 9 kHz, ALL
 for(int r=0;r<5;r+=4){cinit(&c,48000,r,7,5,7,7,0);double e=0,w=2*M_PI*9000/48000,co=0,si=0;static double b[48000];double dc=0;for(int k=0;k<96000;k++){double y=run(&c,.25*sin(w*k));if(k>=48000){b[k-48000]=y;co+=y*cos(w*k)/24000;si+=y*sin(w*k)/24000;dc+=y/48000;}}for(int k=0;k<48000;k++){double z=b[k]-dc-co*cos(w*(k+48000))-si*sin(w*(k+48000));double q=0;e+=z*z;(void)q;}double c2=0,s2=0;for(int k=0;k<48000;k++){c2+=b[k]*cos(2*w*k)/24000;s2+=b[k]*sin(2*w*k)/24000;}e=e/48000-(c2*c2+s2*s2)/2;printf("alias+noise ratio %s: %.1f dB\n",nm[r],10*log10(fabs(e)/((co*co+si*si)/2)));}
 clock_t t0=clock();cinit(&c,48000,0,5,6,4,4,0);double z=0;for(int k=0;k<480000;k++)z+=run(&c,.1*sin(k*.1));printf("10 s mono: %.2f s cpu (%g)\n",(clock()-t0)/1e6,z);}

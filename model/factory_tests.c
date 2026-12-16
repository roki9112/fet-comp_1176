#include "out.h"

#include <stdio.h>
#include <stdlib.h>
#define DB(x) (20*log10(x))
static double PK(double dbu){return .7746*sqrt(2)*pow(10,dbu/20);}
static double tone(M*m,double f,double dbu,double tset,double tm,double*H){ // rms fundamental of preamp out
  long ns=tset*m->fs,n=(long)(round(tm*f)/f*m->fs);double w=2*M_PI*f/m->fs,a=PK(dbu),c[12]={0},s[12]={0};
  for(long k=0;k<ns+n;k++){double y=step(m,a*sin(w*k));if(k>=ns)for(int h=1;h<=(H?9:1);h++){c[h]+=y*cos(w*h*k);s[h]+=y*sin(w*h*k);}}
  double f1=sqrt(c[1]*c[1]+s[1]*s[1])*2/n; if(H){double t=0;for(int h=2;h<=9;h++){H[h]=sqrt(c[h]*c[h]+s[h]*s[h])*2/n/f1;t+=H[h]*H[h];}H[0]=sqrt(t);}return f1;}
static void mk(M*m,double fs,int r,double at,double re,double q,double Rt){init(m,fs);m->q=q;m->Rt=Rt;m->ratio=r;setk(m,at,re);settle(m);}
static double calib(double Rt){double lo=.2,hi=1;for(int k=0;k<40;k++){double q=(lo+hi)/2;M m;mk(&m,192e3,3,7,7,q,Rt);double v=0,N;v=preamp(&m,1e-3,&N);for(int j=0;j<5;j++)v=preamp(&m,1e-3,&N);double g=v/1e-3/(1+6980./360);if(DB(g)>-1)hi=q;else lo=q;}return lo;}
// note: larger q = more negative bias = less conduction
int main_old2(int c,char**v){double Rt=c>1?atof(v[1]):180;double fs=192e3,q=calib(Rt);M m;mk(&m,fs,3,7,7,q,Rt);
 printf("q=%.3f Vb=%.3f Vp=%.2f\n",q,m.vb,m.vp);char*nm[]={"4","8","12","20","ALL"};double H[12];
 for(int r=0;r<5;r++){mk(&m,fs,r,7,7,q,Rt);printf("\nratio %s vb %.2f tap %.2f scg %.2f\n",nm[r],m.vb,m.vtap,m.scg);
  mk(&m,fs,r,7,7,q,Rt);double g0=tone(&m,2e3,-70,.3,.05,0)/PK(-70);double th=0,o1=0;double trg=r==0?3:1;
  // threshold of 1 dB and factory ratio measure
  for(int pass=0;pass<2;pass++){double L=pass?trg:1,a=-50,b=20;for(int k=0;k<16;k++){double x=(a+b)/2;mk(&m,fs,r,7,7,q,Rt);double g=tone(&m,2e3,x,1.0,.05,0)/PK(x);if(DB(g0/g)<L)a=x;else b=x;}if(!pass)th=a;else{mk(&m,fs,r,7,7,q,Rt);o1=tone(&m,2e3,a,2,.05,0);mk(&m,fs,r,7,7,q,Rt);double o2=tone(&m,2e3,a+20,2,.05,0);printf(" thr(1dB) %.1f dBu (rev H equiv %.1f)  +20dB in -> +%.2f dB out; preout@thr %.2f Vpk\n",th,th-6,DB(o2/o1),o1);}}
  for(double x=-30;x<=18;x+=6){mk(&m,fs,r,7,7,q,Rt);double o=tone(&m,1e3,x,2,.1,H);printf("  in %4.0f GR %5.1f THD %.3f%% h2 %.3f h3 %.3f\n",x,DB(g0*PK(x)/o),100*H[0],100*H[2],100*H[3]);}}
}
int main(int c,char**v){if(c>1)gVp=atof(v[1]);if(c>2)gIs=atof(v[2]);if(c>3)gS=atof(v[3]);double q=cal3();M m;double g0=.5*.891*(1+6980./360),H[12];mk3(&m,192e3,3,7,7,q);printf("q %.3f vb %.2f\n",q,m.vb);char*nm[]={"4","8","12","20","ALL"};
 for(int r=0;r<5;r++){double th=0,at=0;for(int p=0;p<2;p++){double L=p?(r?1:3):1,x=-40,y=0;for(int k=0;k<11;k++){double z=(x+y)/2;mk3(&m,96e3,r,7,7,q);double g=tone(&m,2e3,z,3,.01,0)/PK(z)/g0;if(-DB(g)<L)x=z;else y=z;}if(!p)th=x-6;at=x;}
 mk3(&m,96e3,r,7,7,q);double o1=tone(&m,2e3,at,3,.01,0);mk3(&m,96e3,r,7,7,q);double o2=tone(&m,2e3,at+20,3,.01,0);
 double x=at-3;for(int k=0;k<25;k++){mk3(&m,96e3,r,5,7,q);double g=-DB(tone(&m,1e3,x,2,.05,0)/PK(x)/g0);x+=(10-g)*.6;}
 double T[4];double s[4][2]={{3,7},{3,5},{1,7},{7,7}};for(int k=0;k<4;k++){mk3(&m,192e3,r,s[k][0],s[k][1],q);tone(&m,1e3,x,2,.1,H);T[k]=H[0]*100;}
 printf("%s: thr(H-equiv) %.1f  +20->%.2f  | 10dB GR@%.1f THD A3R7 %.2f A3R5 %.2f A1R7 %.2f A7R7 %.2f\n",nm[r],th,DB(o2/o1),x,T[0],T[1],T[2],T[3]);}
 // timing, 20:1, 10 dB GR level
 double fs=768e3;double x=-9;for(int k=0;k<20;k++){mk3(&m,192e3,3,7,7,q);double g=-DB(tone(&m,2e3,x,2,.05,0)/PK(x)/g0);x+=(10-g)*.6;}printf("20:1 10dB GR at %.1f\n",x);
 for(int kn=1;kn<=7;kn+=1){ // 20 kHz burst, positive peak envelope to within 1 dB of final(1ms)
  mk3(&m,fs,3,kn,7,q);double a=PK(x);double pk[41]={0};int np=0;double cur=0;long n=fs*.02;double tt[2000];static double pp[2000];int hp=(int)(fs/40e3+.5);
  for(long k=0;k<n;k++){double y=fabs(step(&m,a*cos(2*M_PI*20e3*k/fs)));if(y>cur)cur=y;if(k%hp==hp-1&&np<2000){pp[np]=cur;tt[np++]=(k+1)/fs;cur=0;}}
  double fin=pp[np-1],p0=a*g0;double t63=0,t90=0;for(int j=0;j<np;j++){if(!t63&&pp[j]<p0-.63*(p0-fin))t63=tt[j];if(!t90&&pp[j]<p0-.9*(p0-fin))t90=tt[j];}
  printf("attack knob %d: t63 %.0f us t90 %.0f us (first pk %.2f, unlimited %.2f, final %.2f)\n",kn,t63*1e6,t90*1e6,pp[0],p0,fin);}
 for(int dur=0;dur<3;dur++)for(int kn=1;kn<=7;kn+=3){double ds[]={.01,.3,4};mk3(&m,192e3,3,7,kn,q);double a=PK(x),lo=PK(-36);long n1=ds[dur]*192e3,n=192e3*6;double cur=0,f=lo*g0,s=0,t=0;for(long k=0;k<n1+n;k++){double y=fabs(step(&m,(k<n1?a:lo)*sin(2*M_PI*2e3*k/192e3)));if(y>cur)cur=y;if(k%48==47){if(k>n1+96){if(!s)s=cur;if(cur>s+.63*(f-s)){t=(k-n1)/192e3;break;}}cur=0;}}printf("release knob %d after %.2fs: %.0f ms\n",kn,ds[dur],t*1e3);}
}

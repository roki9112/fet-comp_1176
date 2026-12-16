static double gIs=3e-12,gS=.92,gVp=-2.2;
static void mk3(M*m,double fs,int r,double at,double re,double q){init(m,fs);m->q=q;m->Rt=174;m->ratio=r;setk(m,at,re);{double y=1-(re-1)/6,lo=2.4e6*(1-y);m->Rrel=2.4e6*y+lo*270e3/(lo+270e3)+1;}m->diodeIs=gIs;m->sch=gS;m->vp=gVp;m->beta=4e-3/(gVp*gVp);settle(m);}
static double cal3(){double lo=.1,hi=1;for(int k=0;k<40;k++){double q=(lo+hi)/2;M m;mk3(&m,192e3,3,7,7,q);double v=0,N;for(int j=0;j<6;j++)v=preamp(&m,1e-3,&N);if(20*log10(v/1e-3/(1+6980./360))>-1)hi=q;else lo=q;}return lo;}

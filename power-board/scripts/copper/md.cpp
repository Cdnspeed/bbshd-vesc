// identical modules placed three times. stdin problem.
#include <bits/stdc++.h>
using namespace std;typedef double D;int W,H;D X0,Y0,G;vector<char>fr;mt19937 R;D U(){return uniform_real_distribution<D>(0,1)(R);}
struct P{D w,h;vector<array<D,2>>p;};struct T{D x,y;int r;};struct E{int a,ap,b,bp;D w;};
int main(int c,char**v){R.seed(atoi(v[1]));D TT=atof(v[2]);cin>>W>>H>>X0>>Y0>>G;fr.resize(W*H);string s;for(int i=0;i<H;i++){cin>>s;for(int j=0;j<W;j++)fr[i*W+j]=s[j]=='1';}
int n;cin>>n;vector<P>p(n);for(auto&q:p){int k;cin>>q.w>>q.h>>k;q.p.resize(k);for(auto&z:q.p)cin>>z[0]>>z[1];}
int m;cin>>m;vector<array<D,2>>fx(m);for(auto&q:fx)cin>>q[0]>>q[1];cin>>m;vector<E>es(m);for(auto&e:es)cin>>e.a>>e.ap>>e.b>>e.bp>>e.w; // b<0: fixed idx bp+phase
D dx0,dx1,dy0,dy1;cin>>dx0>>dx1>>dy0>>dy1;
auto pin=[&](T&t,array<D,2>q){static const int cs[4]={1,0,-1,0},sn[4]={0,1,0,-1};D a=cs[t.r],b=sn[t.r];return array<D,2>{t.x+q[0]*a+q[1]*b,t.y-q[0]*b+q[1]*a};};
auto hw=[&](int i,int r){return r%2?p[i].h/2:p[i].w/2;};auto hh=[&](int i,int r){return r%2?p[i].w/2:p[i].h/2;};
vector<int>sat((W+1)*(H+1),0);for(int i=0;i<H;i++)for(int j=0;j<W;j++)sat[(i+1)*(W+1)+j+1]=sat[i*(W+1)+j+1]+sat[(i+1)*(W+1)+j]-sat[i*(W+1)+j]+!fr[i*W+j];
auto blk=[&](D a,D b,D c2,D d){int i0=floor((a-X0)/G),i1=ceil((b-X0)/G),j0=floor((c2-Y0)/G),j1=ceil((d-Y0)/G);D tot=(D)(i1-i0)*(j1-j0);i0=max(i0,0);j0=max(j0,0);i1=min(i1,W);j1=min(j1,H);if(i1<=i0||j1<=j0)return tot*G*G+5;D in=(D)(i1-i0)*(j1-j0);return (tot-in+sat[j1*(W+1)+i1]-sat[j0*(W+1)+i1]-sat[j1*(W+1)+i0]+sat[j0*(W+1)+i0])*G*G;};
struct S{vector<T>t;D dx,dy;};S st;st.t.resize(n);st.dx=(dx0+dx1)/2;st.dy=(dy0+dy1)/2;for(auto&t:st.t)t={X0+W*G*(.3+.4*U()),Y0+H*G*(.3+.4*U()),(int)(U()*4)};
D ov;auto cost=[&](S&q,D lam){D r=0;ov=0;for(auto&e:es)for(int j=0;j<3;j++){auto a=pin(q.t[e.a],p[e.a].p[e.ap]);D X=(j-1)*q.dx,Y=(j-1)*q.dy;if(e.b>=0){if(j)continue;auto b=pin(q.t[e.b],p[e.b].p[e.bp]);r+=3*e.w*hypot(a[0]-b[0],a[1]-b[1]);}else r+=e.w*hypot(a[0]+X-fx[e.bp+j][0],a[1]+Y-fx[e.bp+j][1]);}
for(int i=0;i<n;i++){auto&t=q.t[i];D a=hw(i,t.r),b=hh(i,t.r);for(int j=0;j<3;j++){D X=(j-1)*q.dx+t.x,Y=(j-1)*q.dy+t.y;ov+=blk(X-a,X+a,Y-b,Y+b);}for(int k=0;k<n;k++)for(int j=0;j<3;j++){if(j==0&&k<=i)continue;auto&z=q.t[k];if(j&&0)continue;D ox=a+hw(k,z.r)-fabs(t.x-z.x-j*q.dx),oy=b+hh(k,z.r)-fabs(t.y-z.y-j*q.dy);if(ox>0&&oy>0)ov+=(j==0?3:3-j)*(ox*oy+.05);}}
return r+lam*ov;};
S best;D bc=1e18,bo=1e9;auto t0=chrono::steady_clock::now();D f=0;for(long it=0;;it++){if(it%5000==0){f=chrono::duration<D>(chrono::steady_clock::now()-t0).count()/TT;if(f>=1)break;}D te=40*pow(1-f,2.5)+.05,lam=3+80*f*f;static D cur=0;if(it%5000==0)cur=cost(st,lam);S o=st;D u=U();int i=U()*n;if(u<.08){st.dx+=(U()-.5)*(1-f*.9);st.dy+=(U()-.5)*(1-f*.9);st.dx=min(max(st.dx,dx0),dx1);st.dy=min(max(st.dy,dy0),dy1);}else if(u<.2){int k=U()*n;swap(st.t[i].x,st.t[k].x);swap(st.t[i].y,st.t[k].y);}else if(u<.32)st.t[i].r=U()*4;else if(u<.4){D a=(U()-.5)*2*(1-f*.9),b=(U()-.5)*2*(1-f*.9);for(auto&t:st.t)t.x+=a,t.y+=b;}else{D g=.1+4*(1-f)*U();st.t[i].x+=g*(U()*2-1);st.t[i].y+=g*(U()*2-1);}
D b=cost(st,lam);if(b<=cur||U()<exp((cur-b)/te)){cur=b;if(f>.5&&(ov<1e-6?(bo>1e-6||b<bc):(bo>1e-6&&ov<bo))){best=st;bc=b;bo=ov;}}else st=o;}
cout<<bc<<" "<<bo<<" "<<best.dx<<" "<<best.dy<<"\n";for(auto&t:best.t)cout<<t.x<<" "<<t.y<<" "<<t.r*90<<"\n";}

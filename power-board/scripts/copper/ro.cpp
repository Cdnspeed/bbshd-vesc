// PathFinder negotiated router. args: dir iterations
#include <bits/stdc++.h>
using namespace std;typedef float F;int W,H;const int L=6;F G;
struct Net{string name;F w,clr;F viac;vector<vector<array<int,3>>> terms;vector<unsigned char> cost;vector<unsigned char> via;vector<int> segs;vector<vector<int>> paths;};
int main(int c,char**v){string d=v[1];int IT=atoi(v[2]);ifstream f(d+"/prob.txt");int n;f>>W>>H>>G>>n;vector<Net>N(n);int A=W*H;
for(int i=0;i<n;i++){auto&t=N[i];int k;f>>t.name>>t.w>>t.clr>>t.viac>>k;t.terms.resize(k);for(auto&q:t.terms){int m;f>>m;q.resize(m);for(auto&z:q)f>>z[0]>>z[1]>>z[2];}t.cost.resize(A*L);t.via.resize(A);ifstream b(d+"/"+to_string(i)+".bin",ios::binary);b.read((char*)t.cost.data(),A*L);b.read((char*)t.via.data(),A);}
// classes of width
vector<F>cw;auto cls=[&](F w){for(size_t i=0;i<cw.size();i++)if(fabs(cw[i]-w)<1e-4)return(int)i;cw.push_back(w);return(int)cw.size()-1;};vector<int>nc(n);for(int i=0;i<n;i++)nc[i]=cls(N[i].w);const F VD=.5;int vc=cls(VD);int C=cw.size();
vector<vector<unsigned short>>occ(C,vector<unsigned short>(A*L,0));vector<vector<F>>hist(C,vector<F>(A*L,0));
map<int,vector<array<int,2>>>disc;auto dsk=[&](F r)->vector<array<int,2>>&{int k=lround(r*1000);auto&q=disc[k];if(q.empty()){int R=ceil(r/G);for(int a=-R;a<=R;a++)for(int b=-R;b<=R;b++)if(hypot(a,b)*G<r)q.push_back({a,b});}return q;};
struct Us{int cell;bool via;};vector<vector<Us>>use(n);
vector<vector<int>>stampv(C,vector<int>(A*L,-1));int st=0;
auto apply=[&](int i,int s,F hh){for(int k=0;k<C;k++){st++;auto&S=stampv[k];for(auto&u:use[i]){F w=u.via?VD:N[i].w;F r=w/2+cw[k]/2+max(N[i].clr,.2f)+.03f;if(u.via&&k==vc)r=max(r,.8f);auto&D=dsk(r);int l=u.cell/A,p=u.cell%A,y=p/W,x=p%W;for(auto&q:D){int a=y+q[0],b=x+q[1];if(a<0||b<0||a>=H||b>=W)continue;int m=l*A+a*W+b;if(S[m]==st)continue;S[m]=st;occ[k][m]+=s;}}}};
vector<F>D(A*L);vector<int>P(A*L),mk(A*L,-1);int mark=0;F pf=.6;
vector<int>bad(n,1);auto ncon=[&](int i){int t=0;for(auto&u:use[i]){int k=u.via?vc:nc[i];if(occ[k][u.cell]>1)t++;}return t;};
vector<char>okr(n,1);int bestbad=1e9;vector<vector<vector<int>>>bp;
for(int it=0;it<IT;it++){int routed=0;for(int i=0;i<n;i++){if(it&&!bad[i])continue;routed++;auto&t=N[i];if(!use[i].empty())apply(i,-1,0);use[i].clear();t.paths.clear();okr[i]=1;int k=nc[i];
 vector<int>tree;for(auto&z:t.terms[0])tree.push_back(z[0]*A+z[1]*W+z[2]);vector<char>done(t.terms.size(),0);done[0]=1;int left=t.terms.size()-1;vector<char>*g=nullptr;static vector<int>goal;goal.assign(A*L,0);for(size_t q=1;q<t.terms.size();q++)for(auto&z:t.terms[q])goal[z[0]*A+z[1]*W+z[2]]=q;
 static vector<char>tm;tm.assign(A*L,0);for(auto&q:t.terms)for(auto&z:q)tm[z[0]*A+z[1]*W+z[2]]=1;
 while(left){mark++;priority_queue<pair<F,int>,vector<pair<F,int>>,greater<>>Q;for(int s:tree){D[s]=0;P[s]=-1;mk[s]=mark;Q.push({0,s});}int e=-1;
  while(!Q.empty()){auto[a,s]=Q.top();Q.pop();if(a>D[s]+1e-5)continue;int gg=goal[s];if(gg&&!done[gg]){e=s;done[gg]=1;break;}int l=s/A,p=s%A,y=p/W,x=p%W;
   for(int q=0;q<8;q++){static const int dy[8]={0,1,0,-1,1,1,-1,-1},dx[8]={1,0,-1,0,1,-1,1,-1};int a2=y+dy[q],b2=x+dx[q];if(a2<0||b2<0||a2>=H||b2>=W)continue;int m=l*A+a2*W+b2;int co=t.cost[m];if(!co&&!tm[m])continue;if(!co)co=10;F cc=co/10.f*(q>3?1.4142f:1)*G;cc=cc*(1+hist[k][m])*(1+pf*occ[k][m]*8);F nd=a+cc;if(mk[m]!=mark||nd<D[m]-1e-6){mk[m]=mark;D[m]=nd;P[m]=s;Q.push({nd,m});}}
   if(t.via[p]){F oc=0,hs=0;for(int l2=0;l2<L;l2++){oc+=occ[vc][l2*A+p];hs+=hist[vc][l2*A+p];}F cc=t.viac*(1+hs)*(1+pf*oc*4);for(int l2=0;l2<L;l2++)if(l2!=l&&(t.cost[l2*A+p]||tm[l2*A+p])){int m=l2*A+p;F nd=a+cc;if(mk[m]!=mark||nd<D[m]-1e-6){mk[m]=mark;D[m]=nd;P[m]=s;Q.push({nd,m});}}}
  }
  if(e<0){okr[i]=0;break;}left--;vector<int>path;for(int s=e;s>=0;s=P[s])path.push_back(s);t.paths.push_back(path);for(size_t q=0;q<path.size();q++){tree.push_back(path[q]);if(!tm[path[q]]||1)use[i].push_back({path[q],false});if(q+1<path.size()&&path[q]/A!=path[q+1]/A)for(int l2=0;l2<L;l2++)use[i].push_back({l2*A+path[q]%A,true});}
  // other cells of the reached terminal join the tree
  for(auto&z:t.terms[goal[e]])tree.push_back(z[0]*A+z[1]*W+z[2]);
 }
 apply(i,1,0);}
 int nb=0,cells=0;for(int i=0;i<n;i++){bad[i]=ncon(i);if(!okr[i])bad[i]=1e6;if(bad[i])nb++,cells+=min(bad[i],1000);}
 int score=cells;if(score<bestbad){bestbad=score;bp.clear();for(auto&t:N)bp.push_back(t.paths);}
 if(it%10==9||nb==0||it==IT-1){cerr<<"it "<<it<<" nets in conflict "<<nb<<" cells "<<cells<<" routed "<<routed<<"\n";}
 if(!nb)break;for(int k=0;k<C;k++)for(int m=0;m<A*L;m++)if(occ[k][m]>1)hist[k][m]+=.35f*(occ[k][m]-1);pf*=1.12f;if(pf>60)pf=60;
 // reroute anything touching conflicts
 }
for(int i=0;i<n;i++)if(bad[i])cerr<<"BAD "<<N[i].name<<" "<<bad[i]<<" ";cerr<<"\n";
ofstream o(d+"/out.txt");o<<bestbad<<"\n";for(int i=0;i<n;i++){o<<N[i].name<<" "<<bp[i].size()<<"\n";for(auto&p:bp[i]){o<<p.size();for(int s:p)o<<" "<<s;o<<"\n";}}}

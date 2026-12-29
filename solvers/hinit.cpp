// hsol lm.txt cipher.tok truth|- restarts iters seed : homophonic "prefix+suffix / single word" solver with letter 5-gram LM
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <functional>
#include <iostream>
#include <iterator>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <sstream>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;
const int O=5;int A;vector<float>LP,L1;string al;int idx[256];
size_t key(const int*c){size_t k=0;for(int i=0;i<O;i++)k=k*A+c[i];return k;}
int main(int argc,char**argv){
  // ---- LM
  ifstream lf(argv[1]);string t((istreambuf_iterator<char>(lf)),{});
  map<char,long>f;for(char c:t)if(c>='a'&&c<='z')f[c]++;vector<pair<long,char>>v;for(auto&p:f)v.push_back({-p.second,p.first});sort(v.begin(),v.end());
  for(auto&p:v)if(-p.first>=20&&al.size()<26)al+=p.second;A=al.size();memset(idx,-1,sizeof idx);for(int i=0;i<A;i++)idx[(int)al[i]]=i;
  vector<int>s;for(char c:t)if(idx[(int)c]>=0)s.push_back(idx[(int)c]);
  vector<unordered_map<long long,float>>C(O+1);vector<unordered_map<long long,int>>Nx(O+1),D1(O+1);
  for(size_t i=0;i<s.size();i++)for(int n=1;n<=O&&n<=(int)i+1;n++){long long h=0,c=0;for(int j=i-n+1;j<=(int)i;j++)h=h*A+s[j];c=h/A;C[n][h]++;Nx[n][c]++;if(C[n][h]==1)D1[n][c]++;}
  size_t TS=1;for(int i=0;i<O;i++)TS*=A;LP.assign(TS,0);L1.assign(A,0);double tot=s.size();
  vector<double>p1(A);double H=0;for(int a=0;a<A;a++){p1[a]=(C[1][a]+1)/(tot+A);H-=p1[a]*log2(p1[a]);}for(int a=0;a<A;a++)L1[a]=getenv("LLR")?log2(p1[a]):-H;
  vector<int>c(O);
  for(size_t k=0;k<TS;k++){size_t x=k;for(int i=O-1;i>=0;i--){c[i]=x%A;x/=A;}double p=p1[c[O-1]];
    for(int n=2;n<=O;n++){long long h=0;for(int j=O-n;j<O;j++)h=h*A+c[j];long long ctx=h/A;auto it=Nx[n].find(ctx);if(it==Nx[n].end())continue;double cnt=0;auto q=C[n].find(h);if(q!=C[n].end())cnt=q->second;double d=.75;p=(max(cnt-d,0.)+d*D1[n][ctx]*p)/it->second;}
    LP[k]=log2(p);}
  vector<vector<float>>LS(O+1);{size_t sz=1;for(int m=1;m<O;m++){sz*=A;LS[m].assign(sz,0);vector<int>c(m);for(size_t k=0;k<sz;k++){size_t x=k;for(int i=m-1;i>=0;i--){c[i]=x%A;x/=A;}double p=p1[c[m-1]];
    for(int n=2;n<=m;n++){long long h=0;for(int j=m-n;j<m;j++)h=h*A+c[j];long long ctx=h/A;auto it=Nx[n].find(ctx);if(it==Nx[n].end())continue;double cnt=0;auto q=C[n].find(h);if(q!=C[n].end())cnt=q->second;double d=.75;p=(max(cnt-d,0.)+d*D1[n][ctx]*p)/it->second;}LS[m][k]=log2(p);}}}
  // ---- cipher
  ifstream cf(argv[2]);int NT,N;cf>>NT>>N;vector<string>tw(NT);vector<int>tp(NT),ts(NT);map<string,int>pm,sm;
  for(int i=0;i<NT;i++){string w,a,b;cf>>w>>a>>b;tw[i]=w;tp[i]=a=="-"?-1:pm.emplace(a,pm.size()).first->second;ts[i]=b=="-"?-1:sm.emplace(b,sm.size()).first->second;}
  vector<int>tok(N);for(int&x:tok)cf>>x;int NP=pm.size(),NS=sm.size();
  vector<string>truth;bool hasT=string(argv[3])!="-";if(hasT){ifstream tf(argv[3]);string x;while(tf>>x)truth.push_back(x);}
  vector<vector<int>>occ(NT),tP(NP),tS(NS);for(int j=0;j<N;j++)if(tok[j]>=0)occ[tok[j]].push_back(j);for(int i=0;i<NT;i++){if(tp[i]>=0){tP[tp[i]].push_back(i);tS[ts[i]].push_back(i);}}
  int R=atoi(argv[4]);long IT=atol(argv[5]);mt19937 rng(atoi(argv[6]));uniform_real_distribution<double>U(0,1);
  vector<int>Ci,Vi;vector<char>isV(A);bool FR=getenv("FREE")!=0;for(int i=0;i<A;i++){bool q=strchr("aeiouy",al[i])!=0;isV[i]=q;if(FR){Vi.push_back(i);Ci.push_back(i);}else (q?Vi:Ci).push_back(i);}
  vector<int>P(NP),S(NS),Ul(NT);vector<char>uni(NT);
  auto dec=[&](int ty,int*o)->int{if(uni[ty]||tp[ty]<0){o[0]=Ul[ty];return 1;}o[0]=P[tp[ty]];o[1]=S[ts[ty]];return 2;};
  auto contrib=[&](int j)->float{if(tok[j]<0)return 0;int ctx[8];int n=0;for(int k=j-1;k>=0&&n<O-1;k--){if(tok[k]<0)break;int o[2];int l=dec(tok[k],o);for(int q=l-1;q>=0&&n<O-1;q--)ctx[n++]=o[q];}
    int buf[O];for(int q=0;q<O-1;q++)buf[q]=0;int have=n;for(int q=0;q<n;q++)buf[O-2-q]=ctx[q];int o[2];int l=dec(tok[j],o);float sc=0;
    for(int q=0;q<l;q++){int cc[O];for(int r=0;r<O-1;r++)cc[r]=buf[r];cc[O-1]=o[q];float lp;if(have>=O-1)lp=LP[key(cc)];else{size_t z=0;for(int r=O-1-have;r<O;r++)z=z*A+cc[r];lp=LS[have+1][z];}sc+=lp-L1[o[q]];for(int r=0;r<O-2;r++)buf[r]=buf[r+1];buf[O-2]=o[q];have++;}
    if(!FR&&j>0&&tok[j-1]>=0&&l==1&&isV[o[0]]){int q=tok[j-1];if((uni[q]||tp[q]<0)&&!isV[Ul[q]])sc-=8;}return sc;};
  vector<float>cb(N);vector<int>stamp(N,0);int st=0;vector<int>aff;vector<float>nw;
  double bestAll=-1e18;double W=getenv("W")?atof(getenv("W")):1.0;vector<double>cnt(A);double Nt=0;
  auto F=[&](vector<double>&c,double n){double f=0;for(int a=0;a<A;a++)if(c[a]>0)f+=c[a]*log2(c[a]/(n*p1[a]));return W*f;};vector<int>bP,bS,bU;vector<char>bu;
  for(int rr=0;rr<R;rr++){
    for(int&x:P)x=Ci[rng()%Ci.size()];for(int&x:S)x=Vi[rng()%Vi.size()];for(int&x:Ul)x=rng()%A;for(int i=0;i<NT;i++)uni[i]=tp[i]<0;
    if(getenv("INIT")){double nz=atof(getenv("INIT"));
      auto greedy=[&](vector<double>cn,vector<int>&out,const vector<int>&L){double tot=0;for(double x:cn)tot+=x;double pl=0;for(int a:L)pl+=p1[a];
        vector<double>need(A,0);for(int a:L)need[a]=tot*p1[a]/pl;vector<int>ord(cn.size());iota(ord.begin(),ord.end(),0);sort(ord.begin(),ord.end(),[&](int x,int y){return cn[x]>cn[y];});
        for(int k:ord){int b=L[0];double bv=-1e18;for(int a:L){double v=need[a]*(1+nz*(U(rng)-.5));if(v>bv){bv=v;b=a;}}out[k]=b;need[b]-=cn[k];}};
      vector<double>cP(NP,0),cS(NS,0),cU(NT,0);for(int t=0;t<NT;t++){double n=occ[t].size();if(uni[t])cU[t]=n;else{cP[tp[t]]+=n;cS[ts[t]]+=n;}}
      vector<int>all(A);iota(all.begin(),all.end(),0);greedy(cP,P,Ci);greedy(cS,S,Vi);greedy(cU,Ul,all);}
    if(argc>7&&hasT&&(string(argv[7])=="oracle"||string(argv[7])=="perturb")){for(int j=0;j<N;j++){int ty=tok[j];const string&g=truth[j];if(g.size()==1){uni[ty]=1;Ul[ty]=idx[(int)g[0]];}else{uni[ty]=0;P[tp[ty]]=idx[(int)g[0]];S[ts[ty]]=idx[(int)g[1]];}}
      double e0=0;for(int j=0;j<N;j++)e0+=contrib(j);fprintf(stderr,"SPRAVNY KLIC skore %.0f\n",e0);
      if(string(argv[7])=="perturb"){for(int&x:P)if(rng()%10<3)x=rng()%A;for(int&x:S)if(rng()%10<3)x=rng()%A;for(int&x:Ul)if(rng()%10<3)x=rng()%A;}}
    double E=0;for(int j=0;j<N;j++)E+=cb[j]=contrib(j);fill(cnt.begin(),cnt.end(),0);Nt=0;for(int j=0;j<N;j++)if(tok[j]>=0){int o[2];int l=dec(tok[j],o);for(int q=0;q<l;q++)cnt[o[q]]++;Nt+=l;}E-=F(cnt,Nt);double best=E;
    for(long it=0;it<IT;it++){
      double T=(argc>8?atof(argv[8]):8)*pow(0.1/8,(double)it/IT);
      int j=rng()%N,ty=tok[j];if(ty<0)continue;int kind;// 0 P 1 S 2 U 3 flip
      if(tp[ty]<0)kind=2;else{int r=rng()%8;kind=r==0?3:(uni[ty]?2:(r<5?0:1));}
      int old=0,nv=kind==0?Ci[rng()%Ci.size()]:kind==1?Vi[rng()%Vi.size()]:rng()%A;
      if(kind==0){old=P[tp[ty]];if(nv==old)continue;P[tp[ty]]=nv;}else if(kind==1){old=S[ts[ty]];if(nv==old)continue;S[ts[ty]]=nv;}else if(kind==2){old=Ul[ty];if(nv==old)continue;Ul[ty]=nv;}else{old=Ul[ty];uni[ty]^=1;if(uni[ty])Ul[ty]=nv;}
      st++;aff.clear();auto add=[&](int t2){for(int q:occ[t2])for(int k=q;k<min(N,q+O);k++)if(stamp[k]!=st){stamp[k]=st;aff.push_back(k);}};
      if(kind==0){for(int t2:tP[tp[ty]])if(!uni[t2])add(t2);}else if(kind==1){for(int t2:tS[ts[ty]])if(!uni[t2])add(t2);}else add(ty);
      double d=0;nw.resize(aff.size());for(size_t a=0;a<aff.size();a++){nw[a]=contrib(aff[a]);d+=nw[a]-cb[aff[a]];}
      vector<double>c2=cnt;double n2=Nt;int no=0;
      if(kind==0){for(int t2:tP[tp[ty]])if(!uni[t2]){no=occ[t2].size();c2[old]-=no;c2[nv]+=no;}}
      else if(kind==1){for(int t2:tS[ts[ty]])if(!uni[t2]){no=occ[t2].size();c2[old]-=no;c2[nv]+=no;}}
      else if(kind==2){no=occ[ty].size();c2[old]-=no;c2[nv]+=no;}
      else{no=occ[ty].size();if(uni[ty]){c2[P[tp[ty]]]-=no;c2[S[ts[ty]]]-=no;c2[Ul[ty]]+=no;n2-=no;}else{c2[old]-=no;c2[P[tp[ty]]]+=no;c2[S[ts[ty]]]+=no;n2+=no;}}
      d+=F(cnt,Nt)-F(c2,n2);
      double sc_=getenv("LIN")?aff.size()*0.05+1:sqrt((double)aff.size());if(d>=0||U(rng)<exp(d/(T*sc_))){E+=d;cnt=c2;Nt=n2;for(size_t a=0;a<aff.size();a++)cb[aff[a]]=nw[a];if(E>bestAll){bestAll=E;bP=P;bS=S;bU=Ul;bu=uni;}best=max(best,E);}
      else{if(kind==0)P[tp[ty]]=old;else if(kind==1)S[ts[ty]]=old;else if(kind==2)Ul[ty]=old;else{uni[ty]^=1;Ul[ty]=old;}}
    }
    fprintf(stderr,"restart %d best %.0f\n",rr,best);
  }
  P=bP;S=bS;Ul=bU;uni=bu;string out;long L=0;double lp=0;int ctxb[O];int have=0;
  long real=0;for(int j=0;j<N;j++){if(tok[j]<0){out+=".";continue;}int o[2];int l=dec(tok[j],o);for(int q=0;q<l;q++){out+=al[o[q]];real++;}}
  L=1;int ok=0,totl=0,okt=0;if(hasT){for(int j=0;j<N;j++){int o[2];int l=dec(tok[j],o);string d;for(int q=0;q<l;q++)d+=al[o[q]];totl+=truth[j].size();if(d.size()==truth[j].size())for(size_t q=0;q<d.size();q++)ok+=d[q]==truth[j][q];okt+=(uni[tok[j]]||tp[tok[j]]<0)==(truth[j].size()==1);}}
  printf("%s %s LLR/pismeno=%.3f bity/pismeno=%.3f pismen=%ld",argv[1],argv[2],bestAll/real,-lp/L,(long)out.size());
  if(hasT)printf(" PRESNOST=%.1f%% trideni=%.1f%%",100.*ok/totl,100.*okt/N);
  printf("\n  %s\n",out.c_str());if(hasT){string tr;for(int j=0;tr.size()<160&&j<N;j++)tr+=truth[j];printf("  %s\n",tr.substr(0,160).c_str());}
}

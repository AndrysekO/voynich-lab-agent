// hc train file restarts iters : injective key fitted on line 1 with a 4-gram letter model incl. spaces; evaluated on line 2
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
using namespace std;const int A=27;static float P4[A][A][A][A];
int main(int c,char**v){ifstream f(v[1]);string s((istreambuf_iterator<char>(f)),{});vector<int>t={26,26,26};unordered_set<string>D;{stringstream q(s);string w;while(q>>w){D.insert(w);for(char x:w)t.push_back(x-'a');t.push_back(26);}}
static double c1[A],c2[A][A],c3[A][A][A],n2[A],n3[A][A],n4[A][A][A];static float c4[A][A][A][A];double N=0;static int d3[A][A],d4[A][A][A],d2[A];
for(size_t i=3;i<t.size();i++){int a=t[i-3],b=t[i-2],d=t[i-1],e=t[i];N++;c1[e]++;if(!c2[d][e])d2[d]++;c2[d][e]++;n2[d]++;if(!c3[b][d][e])d3[b][d]++;c3[b][d][e]++;n3[b][d]++;if(!c4[a][b][d][e])d4[a][b][d]++;c4[a][b][d][e]++;n4[a][b][d]++;}
for(int d=0;d<A;d++)for(int e=0;e<A;e++){double p1=(c1[e]+.5)/(N+.5*A),p2=(c2[d][e]+d2[d]*p1)/max(1e-9,n2[d]+d2[d]);if(n2[d]==0)p2=p1;for(int b=0;b<A;b++){double p3=n3[b][d]?(c3[b][d][e]+d3[b][d]*p2)/(n3[b][d]+d3[b][d]):p2;for(int a=0;a<A;a++)P4[a][b][d][e]=log2(n4[a][b][d]?(c4[a][b][d][e]+d4[a][b][d]*p3)/(n4[a][b][d]+d4[a][b][d]):p3);}}
ifstream g(v[2]);string l1,l2;getline(g,l1);getline(g,l2);map<string,int>id;auto rd=[&](string&l){stringstream q(l);string w;vector<int>o;while(q>>w){if(w=="_")o.push_back(-1);else{auto it=id.emplace(w,id.size()).first;o.push_back(it->second);}}return o;};
auto X=rd(l1),Y=rd(l2);int K=26;vector<int>k(27),best;
auto sc=[&](const vector<int>&z){int a=26,b=26,d=26;float s=0;for(int x:z){int e=x<0?26:k[x];s+=P4[a][b][d][e];a=b;b=d;d=e;}return s/z.size();};
mt19937 r(5);uniform_real_distribution<double>U(0,1);int R=atoi(v[3]),I=atoi(v[4]);double bs=-1e9;int S=id.size();vector<double>tops;
for(int q=0;q<R;q++){iota(k.begin(),k.end(),0);shuffle(k.begin(),k.begin()+K,r);double E=sc(X),lb=E;for(int i=0;i<I;i++){double T=.03*pow(.01,(double)i/I);int a=r()%S,b=r()%K;if(a==b)continue;swap(k[a],k[b]);double e=sc(X);if(e>=E||U(r)<exp((e-E)/T)){E=e;if(e>lb)lb=e;if(e>bs){bs=e;best=k;}}else swap(k[a],k[b]);}tops.push_back(lb);}
k=best;int same=0;for(double x:tops)same+=x>bs-.01;double he=sc(Y);
vector<vector<int>>W(1);for(int x:Y)if(x<0)W.push_back({});else W.back().push_back(x);if(W.size()>1)W.pop_back();int h=0,n=0;string ex;for(size_t i=0;i<W.size();i++){string y;for(int x:W[i])y+=char('a'+k[x]);if(y.size()>=4){n++;h+=D.count(y);}if(i<16)ex+=(D.count(y)?"":"")+y+" ";}
ex="";{int c=0;for(int x:Y){if(c++>75)break;ex+=x<0?' ':char('a'+k[x]);}}double sh=0;for(int q=0;q<20;q++){auto Z=W;shuffle(Z.begin(),Z.end(),r);vector<int>z;for(auto&w:Z){z.insert(z.end(),w.begin(),w.end());z.push_back(-1);}sh+=sc(z)/20;}
string a=v[1],b=v[2];printf("%s %-18s fit=%.2f test=%.2f slovosled=%+.3f slova4+=%.0f%% (%d) shoda=%d/%d | %s\n",a.substr(2).c_str(),b.substr(2).c_str(),-bs,-he,he-sh,n?100.*h/n:0,n,same,R,ex.c_str());}

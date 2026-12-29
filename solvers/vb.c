// vb lm cipher truth|- restarts iters seed maxlen mincount : semi-Markov EM, letter bigram LM, glyph groups -> letters
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define MAXS 32
int S;char al[MAXS];int ix[256];double A[MAXS][MAXS],pi[MAXS];
char*rd(const char*f,long*n){FILE*q=fopen(f,"rb");fseek(q,0,2);*n=ftell(q);rewind(q);char*b=malloc(*n+1);fread(b,1,*n,q);b[*n]=0;fclose(q);return b;}
unsigned long long rs=1;double ur(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (rs>>11)*(1.0/9007199254740992.0);}
int main(int c,char**v){
 long n;char*t=rd(v[1],&n);long f[256]={0},tot=0;for(long i=0;i<n;i++)if(t[i]>='a'&&t[i]<='z'){f[(int)t[i]]++;tot++;}
 S=0;memset(ix,-1,sizeof ix);for(int k=0;k<26;k++){int b=-1;for(int ch='a';ch<='z';ch++)if(ix[ch]<0&&(b<0||f[ch]>f[b]))b=ch;if(b<0||f[b]<tot*0.0005||S>=MAXS)break;ix[b]=S;al[S++]=b;}
 double C2[MAXS][MAXS]={{0}},C1[MAXS]={0};int p=-1;for(long i=0;i<n;i++){int x=(t[i]>='a'&&t[i]<='z')?ix[(int)t[i]]:-1;if(x<0)continue;C1[x]++;if(p>=0)C2[p][x]++;p=x;}
 for(int a=0;a<S;a++){double r=0;for(int b=0;b<S;b++)r+=C2[a][b]+0.1;for(int b=0;b<S;b++)A[a][b]=(C2[a][b]+0.1)/r;pi[a]=C1[a]/tot;}
 double H2=0;{double r=0;for(int a=0;a<S;a++)for(int b=0;b<S;b++){double q=pi[a]*A[a][b];if(q>0)H2-=q*log2(A[a][b]);}}
 long m;char*cs=rd(v[2],&m);int ML=atoi(v[7]),MC=atoi(v[8]);
 // glyph stream + allowed boundaries
 char*g=malloc(m);char*spb=calloc(m+2,1);long T=0;for(long i=0;i<m;i++){if(cs[i]>='a'&&cs[i]<='z')g[T++]=cs[i];else if(T>0)spb[T]=1;}spb[T]=1;
 // segment dictionary: strings len<=ML not crossing spaces, count>=MC
 typedef struct{char s[8];int n;}Seg;int cap=1<<20;Seg*D=calloc(cap,sizeof(Seg));int ND=0;
 #define H(s,l) ({unsigned h=5381;for(int _k=0;_k<l;_k++)h=h*33+s[_k];h&(cap-1);})
 int*sid=malloc(sizeof(int)*(T+1)*(ML+1));for(long i=0;i<(T+1)*(ML+1);i++)sid[i]=-1;
 for(int pass=0;pass<2;pass++){for(long j=1;j<=T;j++)for(int l=1;l<=ML&&l<=j;l++){long i=j-l;int ok=1;for(long k=i+1;k<j;k++)if(spb[k]){ok=0;break;}if(!ok)break;
   unsigned h=H((g+i),l);while(D[h].n&&!(strlen(D[h].s)==(size_t)l&&!memcmp(D[h].s,g+i,l)))h=(h+1)&(cap-1);
   if(pass==0){if(!D[h].n){memcpy(D[h].s,g+i,l);D[h].s[l]=0;}D[h].n++;}else{if(D[h].n>=MC||l==1){if(D[h].n<1000000000){D[h].n=1000000000+ND++;}sid[j*(ML+1)+l]=D[h].n-1000000000;}}}}
 int NS=ND;char(*nm)[8]=malloc(8*NS);for(int h=0;h<cap;h++)if(D[h].n>=1000000000)strcpy(nm[D[h].n-1000000000],D[h].s);
 // every position must be coverable: ensure all single glyphs are segments
 {int miss=0;for(long j=1;j<=T;j++)if(sid[j*(ML+1)+1]<0)miss++;if(miss)fprintf(stderr,"vzacne znaky bez segmentu: %d\n",miss);}
 fprintf(stderr,"pismen %d (%s) H2=%.2f glyfu %ld segmentu %d\n",S,al,H2,T,NS);
 double*B=malloc(sizeof(double)*S*NS),*Bn=malloc(sizeof(double)*S*NS),*bestB=malloc(sizeof(double)*S*NS);
 double*ah=malloc(sizeof(double)*(T+1)*S),*bh=malloc(sizeof(double)*(T+1)*S),*vv=malloc(sizeof(double)*(T+1)*S),*sc=malloc(sizeof(double)*(T+1));
 int R=atoi(v[4]),IT=atoi(v[5]);rs=atoi(v[6])*2654435761ULL+1;double bestLL=-1e300;
 for(int r=0;r<R;r++){
  for(int s=0;s<S;s++){double z=0;for(int k=0;k<NS;k++){B[s*NS+k]=-log(ur()+1e-12);z+=B[s*NS+k];}for(int k=0;k<NS;k++)B[s*NS+k]/=z;}
  double LL=0;
  for(int it=0;it<IT;it++){
   // forward
   for(int s=0;s<S;s++){vv[s]=pi[s];}sc[0]=1;
   for(long j=1;j<=T;j++){double u[MAXS]={0};double pr=1;for(int l=1;l<=ML&&l<=j;l++){if(l>1)pr*=sc[j-l+1];int k=sid[j*(ML+1)+l];if(k<0)break;double*vp=vv+(j-l)*S;for(int s=0;s<S;s++)u[s]+=vp[s]/pr*B[s*NS+k];}
     double z=0;for(int s=0;s<S;s++)z+=u[s];if(z<=0)z=1e-300;sc[j]=z;double*a=ah+j*S;for(int s=0;s<S;s++)a[s]=u[s]/z;
     double*w=vv+j*S;for(int b=0;b<S;b++){double q=0;for(int s=0;s<S;s++)q+=a[s]*A[s][b];w[b]=q;}}
   LL=0;for(long j=1;j<=T;j++)LL+=log(sc[j]);
   // backward: bh[j][s]= prob of rest given letter s ends at j (scaled)
   for(int s=0;s<S;s++)bh[T*S+s]=1;
   for(long j=T-1;j>=0;j--){double*o=bh+j*S;for(int s=0;s<S;s++)o[s]=0;double pr=1;
     for(int l=1;l<=ML&&j+l<=T;l++){pr*=sc[j+l];int k=sid[(j+l)*(ML+1)+l];if(k<0)break;double tmp[MAXS];for(int s=0;s<S;s++)tmp[s]=B[s*NS+k]*bh[(j+l)*S+s]/pr;
       if(j==0){for(int s=0;s<S;s++)o[s]+=tmp[s];} else for(int a=0;a<S;a++){double q=0;for(int s=0;s<S;s++)q+=A[a][s]*tmp[s];o[a]+=q;}}}
   // expected counts
   memset(Bn,0,sizeof(double)*S*NS);
   for(long j=1;j<=T;j++){double pr=1;for(int l=1;l<=ML&&l<=j;l++){pr*=sc[j-l+1];int k=sid[j*(ML+1)+l];if(k<0)break;double*vp=vv+(j-l)*S;for(int s=0;s<S;s++)Bn[s*NS+k]+=vp[s]*B[s*NS+k]*bh[j*S+s]/pr;}}
   for(int s=0;s<S;s++){double z=0;for(int k=0;k<NS;k++)z+=Bn[s*NS+k]+1e-4;for(int k=0;k<NS;k++)B[s*NS+k]=(Bn[s*NS+k]+1e-4)/z;}
  }
  fprintf(stderr,"restart %d LL/glyf %.4f\n",r,LL/T);if(LL>bestLL){bestLL=LL;memcpy(bestB,B,sizeof(double)*S*NS);}
 }
 // viterbi
 memcpy(B,bestB,sizeof(double)*S*NS);double*V=malloc(sizeof(double)*(T+1)*S);int*bk=malloc(sizeof(int)*(T+1)*S*2);
 for(long j=1;j<=T;j++)for(int s=0;s<S;s++){double best=-1e300;int bl=0,bp=-1;for(int l=1;l<=ML&&l<=j;l++){int k=sid[j*(ML+1)+l];if(k<0)break;double e=log(B[s*NS+k]+1e-300);
   if(j==l){double q=log(pi[s])+e;if(q>best){best=q;bl=l;bp=-1;}} else for(int a=0;a<S;a++){double q=V[(j-l)*S+a]+log(A[a][s])+e;if(q>best){best=q;bl=l;bp=a;}}}
   V[j*S+s]=best;bk[(j*S+s)*2]=bl;bk[(j*S+s)*2+1]=bp;}
 int s=0;for(int a=1;a<S;a++)if(V[T*S+a]>V[T*S+s])s=a;char*out=malloc(T+1);long no=0;long j=T;double lv=V[T*S+s];
 while(j>0){out[no++]=al[s];int l=bk[(j*S+s)*2],p2=bk[(j*S+s)*2+1];j-=l;s=p2<0?0:p2;}for(long i=0;i<no/2;i++){char x=out[i];out[i]=out[no-1-i];out[no-1-i]=x;}out[no]=0;
 // bigram bits/letter of the decoding
 double bits=0;for(long i=1;i<no;i++)bits-=log2(A[ix[(int)out[i-1]]][ix[(int)out[i]]]);bits/=(no-1);
 printf("%s %s LL/glyf=%.4f pismen=%ld glyfu/pismeno=%.2f bity/pismeno=%.2f (jazyk %.2f)\n",v[1],v[2],bestLL/T,no,(double)T/no,bits,H2);
 // learned code: for each letter top segments
 for(int a=0;a<S;a++){printf("  %c:",al[a]);for(int z=0;z<3;z++){int bk2=0;double bv=-1;for(int k=0;k<NS;k++)if(B[a*NS+k]>bv){int used=0;for(int y=0;y<z;y++);bv=B[a*NS+k];bk2=k;}printf(" %s(%.2f)",nm[bk2],bv);B[a*NS+bk2]=-1;break;}}
 printf("\n  %.150s\n",out);if(c>9){FILE*o=fopen(v[9],"w");fputs(out,o);fclose(o);}
 if(strcmp(v[3],"-")){long q;char*tr=rd(v[3],&q);int L=no<q?no:q;if(L>3000)L=3000;
   // global alignment score: LCS ratio on first L chars
   int*dp=calloc((L+1)*(L+1),sizeof(int));for(int x=1;x<=L;x++)for(int y=1;y<=L;y++)dp[x*(L+1)+y]=out[x-1]==tr[y-1]?dp[(x-1)*(L+1)+y-1]+1:(dp[(x-1)*(L+1)+y]>dp[x*(L+1)+y-1]?dp[(x-1)*(L+1)+y]:dp[x*(L+1)+y-1]);
   printf("  PRAVDA %.150s\n  shoda (LCS) %.1f%%\n",tr,100.0*dp[L*(L+1)+L]/L);}
}

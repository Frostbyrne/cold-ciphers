// Pigeonhole-filtered version of ts_search (identical output semantics, much faster).
// A window within k mismatches of a length-L query must match at least one of k+1 disjoint segments exactly.
// usage: ts_search2 stream.bin queries.txt hits_out.tsv counts_out.tsv
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXQ 4096
#define HB 22
#define HS (1u<<HB)
char qs[MAXQ][64], qid[MAXQ][64]; int ql[MAXQ], qk[MAXQ], qc[MAXQ]; long cnt[MAXQ][8];
int segoff[MAXQ][8], seglen[MAXQ][8], nseg[MAXQ];
typedef struct E { unsigned long long code; int len, q, t; struct E* next; } E;
E* tab[HS];
static unsigned hsh(unsigned long long c,int len){ c^=(unsigned long long)len*0x9E3779B97F4A7C15ULL; c*=0xBF58476D1CE4E5B9ULL; return (unsigned)(c>>(64-HB)); }
static unsigned long long enc(const unsigned char*p,int len){ unsigned long long c=0; for(int i=0;i<len;i++){ int v=(p[i]>='A'&&p[i]<='Z')?p[i]-'A':26; c=c*27+v; } return c; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f); fseek(f,0,SEEK_SET);
  unsigned char*s=malloc(n+128); memset(s,'#',64); s+=64; if(fread(s,1,n,f)!=(size_t)n) return 1; fclose(f); memset(s+n,'#',64);
  FILE*q=fopen(argv[2],"r"); int nq=0; char line[256];
  while(fgets(line,256,q)&&nq<MAXQ){ if(sscanf(line,"%63s\t%63s\t%d\t%d",qid[nq],qs[nq],&qk[nq],&qc[nq])==4){ql[nq]=strlen(qs[nq]);nq++;} }
  fclose(q);
  int lens[64]={0};
  for(int a=0;a<nq;a++){ int L=ql[a],m=qk[a]+1; nseg[a]=m; int o=0;
    for(int t=0;t<m;t++){ int l=L/m+(t<L%m); segoff[a][t]=o; seglen[a][t]=l;
      E*e=malloc(sizeof(E)); e->code=enc((unsigned char*)qs[a]+o,l); e->len=l; e->q=a; e->t=t; unsigned h=hsh(e->code,l); e->next=tab[h]; tab[h]=e; lens[l]=1; o+=l; } }
  FILE*h=fopen(argv[3],"w");
  for(long i=0;i<n;i++){
    for(int l=1;l<64;l++){ if(!lens[l]) continue; unsigned long long c=enc(s+i,l); unsigned hh=hsh(c,l);
      for(E*e=tab[hh];e;e=e->next){ if(e->code!=c||e->len!=l) continue;
        int a=e->q,t=e->t; long st=i-segoff[a][t]; if(st<0||st+ql[a]>n) continue;
        // earlier segments matching exactly at this alignment take precedence (avoid double count)
        int dup=0; for(int u=0;u<t;u++){ if(!memcmp(s+st+segoff[a][u],qs[a]+segoff[a][u],seglen[a][u])){dup=1;break;} } if(dup) continue;
        int m=0,L=ql[a],k=qk[a]; for(int j=0;j<L;j++){ unsigned char ch=s[st+j]; if(ch=='#'){m=99;break;} if(ch!=(unsigned char)qs[a][j]&&++m>k) break; }
        if(m<=k){ cnt[a][m]++; if(!qc[a]) fprintf(h,"%s\t%ld\t%d\n",qid[a],st,m); }
      } }
  }
  fclose(h);
  FILE*o=fopen(argv[4],"w");
  for(int a=0;a<nq;a++){ fprintf(o,"%s\t%s\t%d\t%d",qid[a],qs[a],qk[a],qc[a]); for(int m=0;m<=qk[a];m++) fprintf(o,"\t%ld",cnt[a][m]); fprintf(o,"\n"); }
  fclose(o); fprintf(stderr,"n=%ld nq=%d\n",n,nq); return 0;
}

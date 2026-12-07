// Substitution solver (mono or homophonic: up to 64 ciphertext symbols mapped many-to-one onto A-Z).
// Hill-climbing with random restarts maximising English quadgram log10-probability.
// usage: subsolve quadgrams.f32 ct_file restarts iters seed [mono]
//   ct_file: each non-space char is one ciphertext symbol. If 6th arg == "mono", key is kept injective.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float Q[26*26*26*26];
static unsigned long long rs;
static inline unsigned rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (unsigned)(rs>>11); }
static int n, ns, ct[40000], key[64], gbest[64];
static double score(const int*k){ double s=0; int a=k[ct[0]],b=k[ct[1]],c=k[ct[2]];
  for(int i=3;i<n;i++){ int d=k[ct[i]]; s+=Q[((a*26+b)*26+c)*26+d]; a=b;b=c;c=d; } return s; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); if(!f||fread(Q,4,26*26*26*26,f)!=26*26*26*26) return 1; fclose(f);
  f=fopen(argv[2],"r"); int map[256]; memset(map,-1,sizeof map); char sym[64]; int ch;
  while((ch=fgetc(f))!=EOF){ if(ch<=' ') continue; if(map[ch]<0){ if(ns>=64) return 2; map[ch]=ns; sym[ns]=ch; ns++; } ct[n++]=map[ch]; }
  fclose(f);
  int R=atoi(argv[3]), I=atoi(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+88172645463325252ULL;
  int mono = argc>6 && !strcmp(argv[6],"mono") && ns<=26;
  double G=-1e300;
  for(int r=0;r<R;r++){
    if(mono){ int p[26]; for(int i=0;i<26;i++) p[i]=i; for(int i=25;i>0;i--){int j=rnd()%(i+1);int t=p[i];p[i]=p[j];p[j]=t;} for(int s=0;s<ns;s++) key[s]=p[s]; }
    else for(int s=0;s<ns;s++) key[s]=rnd()%26;
    double cur=score(key); int stale=0;
    for(int it=0; it<I && stale<20000; it++){
      int s=rnd()%ns, old=key[s], j=-1, oldj=0;
      if(mono){ int t=rnd()%26; if(t==old) continue; for(int q=0;q<ns;q++) if(key[q]==t){ j=q; break; }
                key[s]=t; if(j>=0){ oldj=key[j]; key[j]=old; } }
      else { int t=rnd()%26; if(t==old) continue; key[s]=t; }
      double v=score(key);
      if(v>=cur){ if(v>cur) stale=0; else stale++; cur=v; }
      else { key[s]=old; if(j>=0) key[j]=oldj; stale++; }
    }
    if(cur>G){ G=cur; memcpy(gbest,key,sizeof(int)*ns); }
  }
  printf("%.4f\t%.5f\t",G,G/(n-3));
  for(int i=0;i<n;i++) putchar('A'+gbest[ct[i]]); printf("\t");
  for(int s=0;s<ns;s++) printf("%c=%c ",sym[s],'A'+gbest[s]); printf("\n"); return 0;
}

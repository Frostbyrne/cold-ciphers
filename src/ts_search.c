// Approximate initial-letter search: report windows of the initial-letter stream within k mismatches of each query.
// usage: ts_search stream.bin queries.txt hits_out.tsv counts_out.tsv
// queries.txt lines: <qid>\t<string>\t<kmax>\t<is_control>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXQ 4096
char qs[MAXQ][64]; char qid[MAXQ][64]; int ql[MAXQ], qk[MAXQ], qc[MAXQ]; long cnt[MAXQ][8];
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f); fseek(f,0,SEEK_SET);
  unsigned char*s=malloc(n+64); if(fread(s,1,n,f)!=(size_t)n) return 1; fclose(f); memset(s+n,'#',64);
  FILE*q=fopen(argv[2],"r"); int nq=0; char line[256];
  while(fgets(line,256,q)&&nq<MAXQ){ if(sscanf(line,"%63s\t%63s\t%d\t%d",qid[nq],qs[nq],&qk[nq],&qc[nq])==4){ql[nq]=strlen(qs[nq]);nq++;} }
  fclose(q);
  FILE*h=fopen(argv[3],"w"); memset(cnt,0,sizeof cnt);
  for(long i=0;i<n;i++){
    for(int a=0;a<nq;a++){
      int L=ql[a],k=qk[a],m=0; const char*Q=qs[a]; int j;
      for(j=0;j<L;j++){ unsigned char c=s[i+j]; if(c=='#'){m=99;break;} if(c!=(unsigned char)Q[j] && ++m>k) break; }
      if(m<=k){ cnt[a][m]++; if(!qc[a]) fprintf(h,"%s\t%ld\t%d\n",qid[a],i,m); }
    }
  }
  fclose(h);
  FILE*o=fopen(argv[4],"w");
  for(int a=0;a<nq;a++){ fprintf(o,"%s\t%s\t%d\t%d",qid[a],qs[a],qk[a],qc[a]); for(int m=0;m<=qk[a];m++) fprintf(o,"\t%ld",cnt[a][m]); fprintf(o,"\n"); }
  fclose(o); fprintf(stderr,"n=%ld nq=%d\n",n,nq); return 0;
}

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "data.h"
static int SLOTS=10,TARGET=14,EMB=-1,NE=0,EM[4],ban[NU],must[NU];
static int cnt[NT],nt[NU],avail[NU+1][NT],maxk[NU+1],chosen[16],nch=0;
static long long nsol=0,nodes=0; static int akTD=-1,akKDA=-1;
static int bound(int start,int r){
  int a=0,n1=0,n2=0,n3=0;
  for(int t=0;t<NT;t++){int d=NEED[t]-cnt[t]; if(d<=0){a++;continue;}
    if(d>r||avail[start][t]<d) continue; if(d==1)n1++;else if(d==2)n2++;else n3++;}
  int cap=maxk[start]*r,k;
  k=n1<cap?n1:cap; a+=k; cap-=k;
  k=n2<cap/2?n2:cap/2; a+=k; cap-=2*k;
  k=n3<cap/3?n3:cap/3; a+=k; return a;
}
int chosen_has(int u);
static int has(int u,int t){for(int j=0;j<3;j++)if(UT[u][j]==t)return 1;return 0;}
static int assign(int e,int*used){ if(e==NE)return 1;
  for(int i=0;i<nch;i++){ if(used[i]||has(chosen[i],EM[e]))continue; used[i]=1; if(assign(e+1,used))return 1; used[i]=0;} return 0;}
static void dfs(int start,int r){
  nodes++;
  if(r==0){int a=0;for(int t=0;t<NT;t++)if(cnt[t]>=NEED[t])a++;
    if(a<TARGET)return;
    {int used[16]={0}; if(!assign(0,used))return;}
    nsol++; printf("%d",a); for(int i=0;i<nch;i++)printf(" %s",UN[chosen[i]]); printf("\n"); return;}
  if(start>=NU||bound(start,r)<TARGET)return;
  for(int k=start;k<NU;k++){ if(ban[k]||must[k])continue;
    if((k==akTD&&chosen_has(akKDA))||(k==akKDA&&chosen_has(akTD)))continue;
    for(int j=0;j<3;j++)if(UT[k][j]>=0)cnt[UT[k][j]]++;
    chosen[nch++]=k; dfs(k+1,r-1); nch--;
    for(int j=0;j<3;j++)if(UT[k][j]>=0)cnt[UT[k][j]]--;}
}
int chosen_has(int u){for(int i=0;i<nch;i++)if(chosen[i]==u)return 1;return 0;}
int main(int argc,char**argv){
  // args: target emblem(or -) must(csv or -) bantraits(csv or -)
  TARGET=atoi(argv[1]); if(getenv("SLOTS"))SLOTS=atoi(getenv("SLOTS"));
  {char*s2=strdup(argv[2]);for(char*p=strtok(s2,"+");p;p=strtok(NULL,"+"))for(int t=0;t<NT;t++)if(!strcmp(TN[t],p))EM[NE++]=t;}
  for(int u=0;u<NU;u++){ if(!strcmp(UN[u],"AkaliTD"))akTD=u; if(!strcmp(UN[u],"AkaliKDA"))akKDA=u;
    for(int j=0;j<3;j++)if(UT[u][j]>=0)nt[u]++; }
  if(argc>3&&strcmp(argv[3],"-")){char*s=strdup(argv[3]);for(char*p=strtok(s,",");p;p=strtok(NULL,","))for(int u=0;u<NU;u++)if(!strcmp(UN[u],p)){must[u]=1;chosen[nch++]=u;for(int j=0;j<3;j++)if(UT[u][j]>=0)cnt[UT[u][j]]++;SLOTS--;}}
  if(argc>4&&strcmp(argv[4],"-")){char*s=strdup(argv[4]);for(char*p=strtok(s,",");p;p=strtok(NULL,","))for(int u=0;u<NU;u++)for(int j=0;j<3;j++)if(UT[u][j]>=0&&!strcmp(TN[UT[u][j]],p))ban[u]=1;}
  for(int e=0;e<NE;e++)cnt[EM[e]]++;
  for(int s=NU-1;s>=0;s--){for(int t=0;t<NT;t++)avail[s][t]=avail[s+1][t];
    if(!ban[s]&&!must[s])for(int j=0;j<3;j++)if(UT[s][j]>=0)avail[s][UT[s][j]]++;
    maxk[s]=(!ban[s]&&!must[s]&&nt[s]>maxk[s+1])?nt[s]:maxk[s+1];}
  dfs(0,SLOTS);
  fprintf(stderr,"emb=%s sols=%lld nodes=%lld\n",argv[2],nsol,nodes);
}

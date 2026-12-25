// Aligns a line that has a gap with lines of a possible copy. A sign: >=0 survives, -1 one unknown place, -2 a break of unknown length.
// row(): the best score of a local alignment that ENDS at the gap (last sign of the query), for every place j of the copy.
#include <string.h>
#define M 220
static void row(const int*sa,const int*ba,int n,const int*sb,const int*bb,int m,const float*is,const float*ib,int rev,float*o){
  float P[M+1],H[M+1]; memset(P,0,sizeof P);
  for(int i=1;i<=n;i++){int ia=rev?n-i:i-1,x=sa[ia]; H[0]=0;
    for(int j=1;j<=m;j++){int jb=rev?m-j:j-1,y=sb[jb]; float w;
      if(x<0||y<0)w=-.1f; else if(x==y)w=is[x]; else if(ba[ia]>=0&&ba[ia]==bb[jb])w=.8f*ib[ba[ia]]; else w=-2.5f;
      float h=P[j-1]+w,u=P[j]-(x==-2?0:x<0?.3f:y==-2?.15f:2.f),l=H[j-1]-(y==-2?0:y<0?.3f:x==-2?.15f:2.f);
      if(u>h)h=u; if(l>h)h=l; H[j]=h>0?h:0;}
    memcpy(P,H,sizeof P);}
  memcpy(o,P,sizeof(float)*(m+1));}
static int cont(const int*a,int na,const int*b,int nb,int d){int c=0; while(c<6&&c<na&&c<nb&&a[d*c]>=0&&a[d*c]==b[d*c])c++; return c;}
// query q: signs before the gap [0,g), after it [g,n). Copies: parts [at0,at1) of the stream S. out: j, score before, score after, exact signs before and after
// (gap of k signs), then place, length and both scores with any length
void run(int N,const int*q,const int*qb,int g,int n,int k,const int*S,const int*Bs,const long*a0,const long*a1,const float*is,const float*ib,float*out){
  static float F[M+1],B[M+1];
  for(int z=0;z<N;z++){const int*s=S+a0[z],*b=Bs+a0[z]; int m=a1[z]-a0[z]; if(m>M)m=M; float*o=out+9*z; for(int c=0;c<9;c++)o[c]=-1;
    row(q,qb,g,s,b,m,is,ib,0,F); row(q+g,qb+g,n-g,s,b,m,is,ib,1,B); float best=0,bf=0;
    for(int j=0;j<=m;j++)for(int t=0;t<=k+4&&j+t<=m;t++){ if(t&&s[j+t-1]<0)break;
      float v=F[j]+B[m-j-t]; if(t==k&&v>best){best=v;o[0]=j;o[1]=F[j];o[2]=B[m-j-t];o[3]=cont(q+g-1,g,s+j-1,j,-1);o[4]=cont(q+g,n-g,s+j+t,m-j-t,1);}
      v-=.7f*(t>k?t-k:k-t); if(v>bf){bf=v;o[5]=j;o[6]=t;o[7]=F[j];o[8]=B[m-j-t];}}}}

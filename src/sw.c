// Local alignment (Smith and Waterman 1981) of two lines of signs. A sign is s (ABZ number) and b (reading without its index). s=-1 is a gap (lost or unreadable).
// A match scores the rarity of the sign; a gap costs next to nothing. Returns the score and the ends of the matching span.
#include <string.h>
#define M 120
static float one(const int*sa,const int*ba,int n,const int*sb,const int*bb,int m,const float*is,const float*ib,int*o){
  static __thread float H[M+1][M+1]; static __thread short I0[M+1][M+1],J0[M+1][M+1],C[M+1][M+1]; float best=0; if(n>M)n=M; if(m>M)m=M; memset(o,0,5*sizeof(int));
  for(int j=0;j<=m;j++)H[0][j]=0,I0[0][j]=0,J0[0][j]=j,C[0][j]=0;
  for(int i=1;i<=n;i++){H[i][0]=0;I0[i][0]=i;J0[i][0]=0;C[i][0]=0;
    for(int j=1;j<=m;j++){int x=sa[i-1],y=sb[j-1],hit=0; float w;
      if(x<0||y<0)w=-.1f; else if(x==y)w=is[x],hit=1; else if(ba[i-1]>=0&&ba[i-1]==bb[j-1])w=.8f*ib[ba[i-1]],hit=1; else w=-3.5f;
      float d=H[i-1][j-1]+w,u=H[i-1][j]-(x<0?.4f:2.5f),l=H[i][j-1]-(y<0?.4f:2.5f),h=0; int k=0;
      if(d>h)h=d,k=1; if(u>h)h=u,k=2; if(l>h)h=l,k=3; H[i][j]=h;
      if(k==1){if(H[i-1][j-1]<=0)I0[i][j]=i-1,J0[i][j]=j-1,C[i][j]=hit;else I0[i][j]=I0[i-1][j-1],J0[i][j]=J0[i-1][j-1],C[i][j]=C[i-1][j-1]+hit;}
      else if(k==2)I0[i][j]=I0[i-1][j],J0[i][j]=J0[i-1][j],C[i][j]=C[i-1][j]; else if(k==3)I0[i][j]=I0[i][j-1],J0[i][j]=J0[i][j-1],C[i][j]=C[i][j-1]; else I0[i][j]=i,J0[i][j]=j,C[i][j]=0;
      if(h>best&&k==1&&hit){best=h;o[0]=I0[i][j];o[1]=i;o[2]=J0[i][j];o[3]=j;o[4]=C[i][j];}
    }} return best;}
void run(long N,const int*p,const int*q,const int*s,const int*b,const long*at,const float*is,const float*ib,float*sc,int*o){
  for(long k=0;k<N;k++){long a=at[p[k]],c=at[q[k]]; sc[k]=one(s+a,b+a,at[p[k]+1]-a,s+c,b+c,at[q[k]+1]-c,is,ib,o+5*k);}}

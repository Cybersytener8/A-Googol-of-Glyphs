// Fourth subdivision. Fill 1,000 by 1,000 squares with child slots.
// Search only. check.cpp verifies every claimed interface from the files.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using I=int64_t;
constexpr int N=1000,W=1000000,H=10000;
struct Tile {uint32_t id; unsigned char v[100]={},used[100]={};};
vector<Tile> grid(N*N);
bool risk[32768][100][100];
I mod(I a,I p){I r=a%p;return r<0?r+p:r;}
int near0(I a,I p){return mod(a+p/2,p)-p/2;}
I period(int i){return (i%100==0)?4294967296LL:(i%10==0?67108864:524288);}
int idx(int x,int y){return y*N+x;}
I base(int a){return I(grid[a].id)*W;}
void put(int a,int pos,int t){
 auto&g=grid[a];
 assert(0<=t&&t<100&&!g.used[t]&&!g.v[pos]);
 g.v[pos]=t+1;g.used[t]=1;
}
void corner(int x,int y){
 const I px=x==0||x==N?1:period(x);
 const I py=y==0||y==N?1:period(y);
 const I P=max(px,py),p=min(px,py);
 const bool hor=px>=py;
 const int L=((px>524288&&(y%10==1||y%10==9))||(py>524288&&(x%10==1||x%10==9)))?40000:140000;
 int a[4],pos[4],off[4]={},count=0;
 int width=(P==1?1:2);
 for(int r=-1;r<=0;r++)for(int c=-1;c<=0;c++){
  int i=x+(hor?c:r),j=y+(hor?r:c);if(i<0||i>=N||j<0||j>=N)continue;
  a[count]=idx(i,j);pos[count]=9*(i<x)+90*(j<y);
  if(count%width)off[count]=near0(base(a[count-1])-base(a[count]),P);
  count++;
 }
 if(count==4){
  int lo=max(0,off[1])-min(0,off[3])-(W-L);
  int hi=W-L+min(0,off[1])-max(0,off[3]);
  int d=lo+mod(base(a[0])-base(a[2])-lo,p);
  assert(d<=hi);
  if(d<0)d+=min((hi-d)/p,(p/2-d)/p)*p;
  off[2]+=d;off[3]+=d;
 }
 int low=*min_element(off,off+count);
 int ph[5];for(int j=0;j<count;j++){off[j]-=low;ph[j]=mod(-off[j],H);}
 sort(ph,ph+count);ph[count]=ph[0]+H;
 int gap=0,t=0;
 for(int j=0;j<count;j++)if(ph[j+1]-ph[j]>=gap){gap=ph[j+1]-ph[j];t=ph[j];}
 for(;t+gap<=L;t+=H){
  bool ok=true;for(int j=0;j<count;j++)if(grid[a[j]].used[(off[j]+t)/H])ok=false;
  if(!ok)continue;
  for(int j=0;j<count;j++)put(a[j],pos[j],(off[j]+t)/H);
  return;
 }
 assert(false);
}
int failures=0;
void side(int a,int b,int axis,int k){
 int l=max(0,-k),r=max(0,k);
 int x=axis?90:9,y=0,s=axis?1:10;
 Tile &A=grid[a],&B=grid[b];
 auto &R=risk[A.id%32768],&S=risk[B.id%32768];
 auto ok=[&](int i,int j){
  return !R[l+i][l+j]&&!S[r+i][r+j];
 };
 auto endok=[&](int i,int d){
  return !R[l+i][A.v[x+d*s]-1]&&!S[r+i][B.v[y+d*s]-1];
 };
 int pool[100],n=0;
 for(int i=0;i<100-abs(k);i++)if(!A.used[i+l]&&!B.used[i+r])pool[n++]=i;
 int path[8]; bool used[100]={};
 for(int ii=0;ii<n;ii++){
  int i=pool[ii];if(!endok(i,0))continue;
  for(int jj=0;jj<n;jj++){
   int j=pool[jj];if(i==j||!endok(j,9))continue;
   path[0]=i;path[7]=j;used[i]=used[j]=true;
   int u=1;
   for(;u<=6;u++){
    int z=0;
    while(z<n&&(used[pool[z]]||!ok(path[u-1],pool[z])||(u==6&&!ok(pool[z],j))))z++;
    if(z==n)break;
    used[path[u]=pool[z]]=true;
   }
   if(u==7){
    for(int z=0;z<8;z++){
     put(a,x+(z+1)*s,path[z]+l);
     put(b,y+(z+1)*s,path[z]+r);
    }
    return;
   }
   used[j]=false;for(int t=0;t<u;t++)used[path[t]]=false;
  }
 }
 if(++failures<8)cerr<<"side failed "<<a<<" "<<b<<" "<<k<<" "<<n<<endl;
 assert(n>=8);
 for(int z=0;z<8;z++){put(a,x+(z+1)*s,pool[z]+l);put(b,y+(z+1)*s,pool[z]+r);}
}
int step[4]={1,-1,10,-10};
void finish(int a){
 auto& A=grid[a];auto&R=risk[A.id%32768];
 int free[100],m[100],todo[100],n=0;
 for(int i=0;i<100;i++){
  if(!A.used[i])free[n++]=i;
  m[i]=A.v[i]-1;
 }
 int q=0;for(int i=0;i<100;i++)if(m[i]<0)todo[q++]=i;
 assert(n==q);
 auto good=[&](int pos,int t){
  for(int s:step){
   int u=pos+s;
   if(u>=0&&u<100&&abs(u%10-pos%10)<=1&&R[t][m[u]])return false;
  }
  return true;
 };
 for(int trial=0;trial<128;trial++){
  if(trial){
   uint32_t z=trial;
   for(int i=n-1;i>0;i--){z=z*1664525+1013904223;swap(free[i],free[z%(i+1)]);}
  }
  for(int i=0;i<n;i++)m[todo[i]]=free[i];
  bool pass=true;
  for(int i=0;i<n;i++){
   int pos=todo[i];if(good(pos,m[pos]))continue;
   bool found=false;
   for(int j=0;j<n;j++){
    int b=todo[j];if(pos==b||abs(b-pos)==1||abs(b-pos)==10)continue;
    if(good(pos,m[b])&&good(b,m[pos])){swap(m[pos],m[b]);found=true;break;}
   }
   if(!found){
    for(int j=0;j<n&&!found;j++){
     int b=todo[j];
     if(b==pos||abs(pos-b)==1||abs(pos-b)==10||!good(pos,m[b]))continue;
     for(int k=0;k<n;k++){
      int c=todo[k];
      if(c==pos||c==b||abs(pos-c)==1||abs(pos-c)==10||abs(b-c)==1||abs(b-c)==10)continue;
      if(good(b,m[c])&&good(c,m[pos])){
       swap(m[pos],m[b]);swap(m[b],m[c]);found=true;break;
      }
     }
    }
   }
   if(!found){pass=false;break;}
  }
  if(pass){for(int i=0;i<n;i++)put(a,todo[i],m[todo[i]]);return;}
 }
 if(__sync_add_and_fetch(&failures,1)<8)cerr<<"tile failed "<<a<<endl;
}
int main(){
 ifstream in("d6.bin",ios::binary);
 for(auto& t:grid)in.read((char*)&t.id,4);
 assert(in&&grid.back().id<1000000);
 #pragma omp parallel for
 for(int r=0;r<32768;r++)for(int i=0;i<100;i++)for(int j=0;j<i;j++){
  I a=I(r)*W+i*H,b=I(r)*W+j*H;
  for(int u=a/4096;u<=(a+9999)/4096;u++)for(int v=b/4096;v<=(b+9999)/4096;v++){
   int z=u^v;
   if(__builtin_popcount(z^(2*z))>6&&max({I(0),a-u*I(4096),b-v*I(4096)})<min({I(4096),a+10000-u*I(4096),b+10000-v*I(4096)}))
    risk[r][i][j]=risk[r][j][i]=true;
  }
 }
 for(int color=0;color<6;color++)for(int j=0;j<=N;j++)for(int i=0;i<=N;i++){
  int c=(i&&i<N&&i%10==0&&(j%10==1||j%10==9))?0:
    (j&&j<N&&j%10==0&&(i%10==1||i%10==9))?1:2+2*(j%2)+i%2;
  if(c==color)corner(i,j);
 }
 cerr<<"corners complete"<<endl;
 for(int stage=0;stage<7;stage++)for(int y=0;y<N;y++)for(int x=0;x<N;x++)for(int axis=0;axis<2;axis++){
  int pos=1+(axis?y:x);if(pos>=N)continue;
  int a=idx(x,y),b=a+(axis?N:1);
  int d=near0(base(a)-base(b),period(pos));
  int c=pos%10?3+2*axis+pos%2:(3*(W-abs(d))<W?0:1+axis);
  if(c==stage)side(a,b,axis,d<0?-((-d+5000)/10000):(d+5000)/10000);
 }
 cerr<<"side failures "<<failures<<endl;
 #pragma omp parallel for
 for(int i=0;i<N*N;i++)finish(i);
 cerr<<"total failures "<<failures<<endl;
 if(failures)return 1;
 ofstream out("level4.bin",ios::binary);
 for(auto& t:grid)out.write((char*)t.v,100);
 assert(out.good());
}

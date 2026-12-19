// Read-only verifier. C++17, release optimisation allowed, assertions required.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Enable assertions
#endif
using I=int64_t;
using U=uint32_t;
I period(I w){
 I p=1;while(200*p<=67*w)p*=2;return p;
}
I line(int i,I w){
 assert(i>0);while(i%10==0){i/=10;w*=100;}
 return period(w);
}
I md(I x,I p){return (x%p+p)%p;}
int graycost(I a,I b){
 return __builtin_popcountll((a^(a>>1))^(b^(b>>1)));
}
// Enumerate every possible period shift. The cost is constant up to
// the next multiple of p, since both low remainders are identical.
bool compatible(I a,I b,I w,I p){
 if(a>b)swap(a,b);
 if(b-a+w<=43*p)return true;
 I left=(b-a-w)/p+1,right=(b-a+w-1)/p;
 for(I k=left;k<=right;k++){
  I x=max(a,b-k*p),stop=min(a+w,b+w-k*p);
  while(x<stop){
   if(graycost(x,x+k*p)>6)return false;
   x=(x/p+1)*p;
  }
 }
 return true;
}
I shift(I a,I b,I p,I w){
 I v=md(b-a,p);if(v>=w)v-=p;
 assert(-w<v&&v<w&&p>2*w);return v;
}
void terminal(const vector<U>& g,int n){
 vector<unsigned char> seen(g.size(),0);
 I short_count=0,mixed=0,old=0;
 for(int axis=0;axis<2;axis++){
  auto id=[&](int i,int j){return axis?i*n+j:j*n+i;};
  for(int i=10;i<n;i+=10){
   I P=line(i,100),previous=0,prevspan=0;
   for(int j=0;j<n;j++){
    I a=100LL*g[id(i-1,j)],b=100LL*g[id(i,j)];
    I v=shift(a,b,P,100),s=a+max<I>(v,0),span=100-abs(v);
    assert(span>=25);
    if(span<34){
     assert(!seen[id(i-1,j)]++&&!seen[id(i,j)]++);
     short_count++;
    }
    if(j%10){
     int L=(j%10==1||j%10==9)?4:14;
     // Find the first multiple of 64 in the interval of start differences.
     I lo=s-previous-prevspan+L,hi=s+span-L-previous;
     assert(lo+md(-lo,64)<=hi);
     mixed++;
    }
    previous=s;prevspan=span;
   }
  }
 }
 for(int j=10;j<n;j+=10)for(int i=10;i<n;i+=10){
  int k=j*n+i;
  I a=100LL*g[k-n-1],b=100LL*g[k-n],c=100LL*g[k-1],d=100LL*g[k];
  I u=shift(a,b,line(i,100),100),v=shift(a,c,line(j,100),100);
  I z=u+shift(b,d,line(j,100),100);
  assert(z==v+shift(c,d,line(i,100),100));
  assert(max({I(0),u,v,z})-min({I(0),u,v,z})<=86);
  old++;
 }
 cout<<"terminal short "<<short_count<<" mixed "<<mixed<<" double-old "<<old<<endl;
}
void check(int d){
 int m=d==3?100:1000;
 vector<U> ids(m*m);
 ifstream in("d"+to_string(d)+".bin",ios::binary);
 assert(in.read((char*)ids.data(),4*ids.size())&&in.peek()==EOF);
 int n=m;
 if(d==5){
  n=10000;
  vector<U> expanded(n*n);
  unsigned char slots[100];
  ifstream tile("tiles.bin",ios::binary);
  for(int y=0;y<m;y++)for(int x=0;x<m;x++){
   assert(tile.read((char*)slots,100));
   assert(ids[y*m+x]<1000000);
   for(int i=0;i<100;i++){
    assert(slots[i]>0&&slots[i]<=100);
    expanded[(10*y+i/10)*n+10*x+i%10]=100*ids[y*m+x]+slots[i]-1;
   }
  }
  assert(tile.peek()==EOF);
  ids.swap(expanded);
 }
 cout<<"depth "<<d<<endl;
 for(U v:ids)assert(v<U(n*n));
 terminal(ids,n);
 I w=100,side=10,total=I(180)*n*n;
 while(n>1){
  vector<U> next(n*n/100);
  I p=period(w),edges=0;
  for(int y=0;y<n;y+=10)for(int x=0;x<n;x+=10){
   U base=ids[y*n+x]/100;
   bool used[100]={};
   for(int j=y;j<y+10;j++)for(int i=x;i<x+10;i++){
    int k=j*n+i;
    U v=ids[k];
    assert(v/100==base&&!used[v%100]);
    used[v%100]=true;
    if(i>x){assert(compatible(w*v,w*ids[k-1],w,p));edges++;}
    if(j>y){assert(compatible(w*v,w*ids[k-n],w,p));edges++;}
   }
   next[y/10*(n/10)+x/10]=base;
  }
  cout<<"side "<<side<<" certified sibling interfaces "<<edges<<endl;
  total+=edges*side;
  w*=100;side*=10;n/=10;ids.swap(next);
 }
 assert(ids[0]==0&&total==2*side*(side-1));
 cout<<"edges covered "<<total<<endl;
}
int main(){
 for(int d=3;d<=5;d++)check(d);
}

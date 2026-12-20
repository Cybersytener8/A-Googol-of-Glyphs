// Each group holds a mask of sites, their initially assigned ranks, and
// all ranks forbidden in adjacent positions. Try multiple scan orders.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
#include <array>
using namespace std;
using M=__uint128_t;
using Order=array<int,64>;
M bit(int x){return M(1)<<x;}
M bad[100];
double score[65];
int dirs[]={1,-1,10,-10};
struct Tile {
    int a[100],id;
    Order order,best,values,bestOrder;
    double maximum=-1;
    double attempt() {
        M bans[100];
        for(int i=0;i<100;i++)bans[i]=bad[a[i]];
        int positions[100],left=64,num=0;
        Order list=order;
        double points=0;
        while(left) {
            M ranks=0,blocked=0,forbidden=0,nearby=0;
            int group[64],n=0,rejects=0;
            bool touches=false;
            for(int k=0;k<left;k++){
                int i=list[k],v=a[i];
                M around=bans[i+1]|bans[i-1]|bans[i+10]|bans[i-10];
                bool t=touches || (nearby&bit(i));
                if((bit(v)&blocked)||(around&ranks)||(t && ((ranks|bit(v))&(forbidden|bad[v])))) {
                    list[rejects++]=i;continue;
                }
                group[n++]=i;
                touches=t;
                ranks|=bit(v);blocked|=around;forbidden|=bad[v];
                for(int j:dirs)nearby|=bit(i+j);
                positions[i]=num;
            }
            if(!n)abort();
            for(int j=0;j<n;j++)bans[group[j]]=forbidden;
            points+=score[n];num++;left=rejects;
        }
        if(points>maximum+1e-8) {
            maximum=points;bestOrder=order;
            for(int k=0;k<64;k++){int i=11+10*(k/8)+k%8;best[k]=positions[i];values[k]=a[i];}
        }
        return points;
    }
    bool legal(int i,int j){
        for(int d:dirs) if(i+d!=j && (bad[a[j]]&bit(a[i+d])))return false;
        return true;
    }
    void run(){
        mt19937 gen(id+217);
        for(int i=0;i<64;i++)order[i]=11+i%8+10*(i/8);
        auto scan=[&](auto key){
            stable_sort(order.begin(),order.end(),[&](int i,int j){return key(i)<key(j);});
            attempt();
        };
        attempt();
        scan([&](int i){return a[i];});
        scan([&](int i){return -a[i];});
        sort(order.begin(),order.end());scan([](int i){return i%10;});
        sort(order.begin(),order.end());scan([&](int i){return abs(99-2*a[i]);});
        sort(order.begin(),order.end());scan([](int i){return (i+i/10)%2;});
        for(int r=0;r<600;r++){
            shuffle(order.begin(),order.end(),gen);
            if(r%3==0){
                int center=gen()%100;
                scan([&](int i){return abs(a[i]-center)/8;});
            } else if(r%3==1){
                int p=gen()%2;
                scan([&](int i){return (a[i]+p)%2;});
            } else attempt();
        }
        int original[100];
        copy(a,a+100,original);
        for(int r=0;r<40;r++) {
            copy(original,original+100,a);
            auto projection=[&](int i){
                int x=i%10,y=i/10;
                if(r&1)swap(x,y);
                if(r&2)x=9-x;
                if(r&4)y=9-y;
                return x*10+y*(r%5);
            };
            for(int k=0;k<1500;k++){
                int i=order[gen()%64],j=order[gen()%64];
                if((a[i]-a[j])*(projection(i)-projection(j))>0)continue;
                if(legal(i,j)&&legal(j,i))swap(a[i],a[j]);
            }
            scan([&](int i){return a[i];});
            scan([&](int i){return -a[i];});
            scan(projection);
            scan([&](int i){return -projection(i);});
            for(int rep=0;rep<6;rep++){
                shuffle(order.begin(),order.end(),gen);
                int center=gen()%100;
                scan([&](int i){return abs(a[i]-center)/13;});
            }
        }
        // Improve the best candidate by perturbing both the reference permutation
        // and the order in which the algorithm grows its groups.
        for(int r=0;r<2900;r++){
            order=bestOrder;
            for(int k=0;k<64;k++)a[11+k%8+10*(k/8)]=values[k];
            int count=1+gen()%8;
            for(int k=0;k<count;k++){
                int i=gen()%64,j=gen()%64;
                if(gen()%3==0)swap(order[i],order[j]);
                else if(legal(order[i],order[j]) && legal(order[j],order[i]))
                    swap(a[order[i]],a[order[j]]);
            }
            attempt();
        }
        Order localOrder,localValues;
        double local=0;
        for(int r=0;r<48000 || (maximum<152 && r<420000);r++){
            if(r%1900==0){localOrder=bestOrder;localValues=values;local=maximum;}
            order=localOrder;
            for(int k=0;k<64;k++)a[11+k%8+10*(k/8)]=localValues[k];
            int count=1+gen()%5;
            for(int k=0;k<count;k++){
                int i=gen()%64,j=gen()%64;
                if(gen()%3==0)swap(order[i],order[j]);
                else if(legal(order[i],order[j]) && legal(order[j],order[i]))
                    swap(a[order[i]],a[order[j]]);
            }
            double cur=attempt();
            double temp=.1+1.4*(1-(r%1900)/1900.);
            if(cur>=local || gen()/4294967296.0<exp((cur-local)/temp)) {
                localOrder=order;local=cur;
                for(int k=0;k<64;k++)localValues[k]=a[11+k%8+10*(k/8)];
            }
        }
    }
};
int main(){
    for(int i=1;i<=64;i++)score[i]=score[i-1]+log2(i);
    for(int i=0;i<100;i++)for(int j=0;j<100;j++)
        for(int x:{43,45,51,53,75,77,83,85,86,87,89,90,91,93,99})
            if(abs(i-j)==x)bad[i]|=bit(j);
    vector<Tile> t(3510);
    for(int i=0;i<3510;i++){
        t[i].id=i;
        for(int& v:t[i].a)if(!(cin>>v))return 1;
    }
    #pragma omp parallel for schedule(dynamic)
    for(int i=0;i<3510;i++){
        t[i].run();
        for(int retry=1;retry<=32 && t[i].maximum<152;retry++){
            Tile other=t[i];
            other.maximum=-1;
            other.id=i+retry*3510;
            other.run();
            if(other.maximum>t[i].maximum)t[i]=other;
        }
    }
    for(auto& tile:t){
        for(int i:tile.values)cout<<i<<" ";
        for(int i:tile.best)cout<<i<<" ";
        cout<<"\n";
    }
}

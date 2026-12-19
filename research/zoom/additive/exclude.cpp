// Enumerate every additive decimal factor pair and apply necessary path tests.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <set>
#include <vector>
#ifdef NDEBUG
#error Assertions required
#endif
using namespace std;
using Wide = __int128_t;
using Digits = vector<int>;
using Values = vector<Wide>;
struct Pair { Digits a,b; };
vector<Pair> splits;

// If n is the smallest absent sum, either n+0 or 0+n must generate it.
void enumerate(Pair p) {
    array<bool,100> used{};
    for (int a:p.a) for(int b:p.b) {
        if(a+b>=100 || used[a+b]) return;
        used[a+b]=true;
    }
    int n=find(used.begin(),used.end(),false)-used.begin();
    if (n==100) { splits.push_back(p); return; }
    if (p.a.size()<10) {
        p.a.push_back(n);
        enumerate(p);
        p.a.pop_back();
    }
    if (p.b.size()<10) {
        p.b.push_back(n);
        enumerate(p);
    }
}

struct Axis {
    Digits digits;
    array<Digits,100> shifts;
    explicit Axis(const Digits &d) : digits(d) {
        set<int> all;
        for (int a:d) for(int b:d) all.insert(a-b);
        for (int diff:all) shifts[(diff+100)%100].push_back(diff);
    }
    Values reduce(const Values &src) const {
        Values out;
        for(Wide n:src) for(int delta:shifts[n%100]) {
            Wide k=(n-delta)/100;
            if (k>0) out.push_back(k);
        }
        sort(out.begin(),out.end());
        out.erase(unique(out.begin(),out.end()),out.end());
        return out;
    }
};
vector<Axis> X,Y;
using Mask = array<bool,100>;
Mask small(const Values &v) {
    Mask m{};
    for (auto k:v) {
        if(k>=100) break;
        m[size_t(k)]=true;
    }
    return m;
}
bool path(const Digits &d, const Mask &m) {
    int adj[10]={}, leaves=0;
    for(int i=0;i<10;++i) {
        for(int j=0;j<10;++j)
            if(m[abs(d[i]-d[j])]) adj[i]|=1<<j;
        if(!adj[i])return false;
        if(__builtin_popcount(adj[i])==1 && ++leaves>2)return false;
    }
    int failed[1024]={};
    auto search = [&](auto&& self,int i,int seen)->bool {
        if(seen==1023)return true;
        if(failed[seen]&(1<<i))return false;
        for(int s=adj[i]&~seen;s;s&=s-1){
            int j=__builtin_ctz(s);
            if(self(self,j,seen|(1<<j)))return true;
        }
        failed[seen]|=1<<i;
        return false;
    };
    for(int i=0;i<10;++i) if(search(search,i,1<<i))return true;
    return false;
}

// Enumerate non-adjacent signed digits from the least significant end.
void generate(Values &out,Wide H,Wide power,int budget,Wide v) {
    if(power>=2*H || budget<=0) {
        if(v>0 && v<H)out.push_back(v);
        return;
    }
    generate(out,H,power*2,budget,v);
    int cost=(power==1?1:2);
    if(budget>=cost)for(int sign:{-1,1})
        generate(out,H,power*4,budget-cost,v+sign*power);
}
int depth;
array<long long,12> counts;
array<int,12> schedule;
vector<array<int,12>> candidates;

void walk(int j,const Values& x,const Values& y) {
    const auto a=small(x),b=small(y);
    for(int i=0;i<int(X.size());++i) {
        if(!j && X[i].digits>Y[i].digits) continue;
        if(!path(X[i].digits,a) || !path(Y[i].digits,b)) continue;
        ++counts[j];
        schedule[j]=i;
        if(j+1<depth)walk(j+1,X[i].reduce(x),Y[i].reduce(y));
        else candidates.push_back(schedule);
    }
}

// R[u] is a bit set of possible exit digits when entering at u.
// After each step the lower-level details are forgotten. This can only
// enlarge the set of possible solutions.
using Rel = array<unsigned,10>;
int endpoint_check(const vector<Axis>& axes,const array<int,12>& plan,Values gaps) {
    Rel R{};
    R[0]=1;
    for (int j=0;j<depth;++j){
        auto& B=axes[plan[j]].digits;
        Digits C=j?axes[plan[j-1]].digits:Digits{0};
        unsigned next[10][10][10]={};
        // Exit u of block a, then entry v of block b, followed by a traversal of b.
        for(int a=0;a<10;++a)for(int b=0;b<10;++b)if(a!=b){
            for(int u=0;u<int(C.size());++u)for(int v=0;v<int(C.size());++v){
                int gap=abs((j?100:1)*(B[b]-B[a])+C[v]-C[u]);
                if(binary_search(gaps.begin(),gaps.end(),gap))next[a][b][u]|=R[v];
            }
        }
        unsigned starts=0;
        for(unsigned r:R) starts|=r;
        Rel updated{};
        for(int first=0;first<10;++first){
            unsigned dp[1024][10]={};
            dp[1<<first][first]=starts;
            for(int mask=1;mask<1023;++mask)for(int a=0;a<10;++a){
                if(!dp[mask][a])continue;
                for(int b=0;b<10;++b)if(!(mask&(1<<b))){
                    for(unsigned t=dp[mask][a];t;t&=t-1)
                        dp[mask|(1<<b)][b]|=next[a][b][__builtin_ctz(t)];
                }
            }
            for(int b=0;b<10;++b)if(dp[1023][b])updated[first]|=1u<<b;
        }
        R=updated;
        if(all_of(R.begin(),R.end(),[](unsigned r){return r==0;}))return j+1;
        if(j>0)gaps=axes[plan[j-1]].reduce(gaps);
    }
    return 0;
}

int main(){
    enumerate({{0},{0}});
    sort(splits.begin(),splits.end(),[](const Pair& p,const Pair& q){return p.a<q.a;});
    assert(splits.size()==14);
    for(auto &p:splits){X.emplace_back(p.a);Y.emplace_back(p.b);}
    cout<<"Ordered digit pairs "<<splits.size()<<"\n";
    const int depths[]={0,0,1,2,4,5,8,8};
    for(int cap=2;cap<=7;++cap) {
        depth=depths[cap];
        Wide H=1;
        for(int i=0;i<depth;++i) H*=100;
        Values gaps;
        generate(gaps,H,1,cap,0);
        sort(gaps.begin(),gaps.end());
        counts.fill(0);
        candidates.clear();
        walk(0,gaps,gaps);
        cout<<"Cap "<<cap<<" path counts";
        for(int i=0;i<depth;++i)cout<<" "<<counts[i];
        cout<<endl;
        for (auto& plan:candidates){
            int x=endpoint_check(X,plan,gaps),y=endpoint_check(Y,plan,gaps);
            cout<<"  schedule";
            for(int j=0;j<depth;++j)cout<<" "<<plan[j];
            cout<<" -> first empty levels "<<x<<" "<<y<<endl;
            if(!x && !y) return 1;
        }
    }
    cout<<"All exclusion checks passed."<<endl;
}

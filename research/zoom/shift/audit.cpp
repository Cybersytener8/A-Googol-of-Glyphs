// Independent audit. Use a fixed lattice of reciprocal ratios and
// enumerate both open cells and individual breakpoint masks.
#include <algorithm>
#include <array>
#include <cassert>
#include <bitset>
#include <iostream>
#include <set>
#include <vector>
#ifdef NDEBUG
#error Enable assertions
#endif
using namespace std;
using Mask = bitset<100>;

int main() {
    // Find gaps with a Gray cost above eight for equal low bits, directly
    // from the run count. No signed-weight code or hard-coded heavy gaps.
    vector<int> gaps;
    for (int k=1; k<=298; ++k) {
        for (int u=0; u<2048; ++u) {
            unsigned z=u^(u+k);
            if (__builtin_popcount(z^(2*z)) > 8) {
                gaps.push_back(k);
                break;
            }
        }
    }
    assert((gaps==vector<int>{171,173,179,181,203,205,211,213}));
    // p/h is in (0.335,0.67]. Breakpoints j/k have k<=213.
    // Their separation is >=1/213^2, larger than 1/50000.
    set<vector<int>> families;
    auto record = [&](int p,int h) {
        vector<int> F;
        for (int j=1; j<=99; ++j) {
            for (int k:gaps) if (abs(j*h-k*p)<h) {
                F.push_back(j);
                break;
            }
        }
        families.insert(F);
    };
    for (int p=16750; p<=33500; ++p) record(p,50000);
    for (int k:gaps) for (int j=1; j<=100; ++j)
        if (200*j>=67*k && 100*j<=67*k) record(j,k);
    array<int,6> maxima{};
    for (const auto& F:families) {
        if (F.empty()) continue;
        assert(F.size()<=12 && F.front()>=57 && F.back()-F.front()<=21);
        array<Mask,100> graph{};
        for (int delta:F) for (int i=0; i+delta<100; ++i) {
            graph[i].set(i+delta);
            graph[i+delta].set(i);
        }
        for (int i=0; i<100; ++i) for (int j=0; j<i; ++j) {
            Mask cover=graph[i]|graph[j];
            int size=cover.count();
            if (size<19) continue;
            int hist[13]={};
            for (const auto& row:graph) ++hist[(row&cover).count()];
            int seen=0,sum=0,extra=4;
            for (int v=12; v>=0 && seen<28; --v) {
                int copies=min(extra,hist[v]);
                extra-=copies;
                for (int m=0; m<hist[v]+copies && seen<28; ++m) {
                    ++seen;
                    sum+=v;
                    int k=seen/2;
                    if (seen%2==0 && k>=9 && size>=33-k)
                        maxima[k-9]=max(maxima[k-9],sum);
                }
            }
        }
    }
    cout<<"Masks including breakpoints "<<families.size()<<"\n";
    for (int k=9; k<=14; ++k) {
        assert(maxima[k-9]<k*(33-k));
        cout<<k<<" "<<maxima[k-9]<<" < "<<k*(33-k)<<"\n";
    }
}

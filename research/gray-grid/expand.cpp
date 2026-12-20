// An independent streaming audit of every step of both axes. No memoisation.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Checks require assertions
#endif
using namespace std;
using U=uint64_t;
struct Step { int digit,child; };
using Rule=array<Step,10>;
using Alphabet=array<int,10>;
vector<Rule> rules;
U power100[10];
U frequency[20];
Alphabet sets[2][9];
bool firstVisit[2][9];
int axis;
U countSteps,previousValue;

void stream(int id,int level,U base) {
    if(level==0) {
        assert(id==-1);
        if(countSteps) {
            U gap=base>previousValue?base-previousValue:previousValue-base;
            assert(gap>0);
            // Recover a signed expansion using 3g - g = 2g.
            U plus = ((3*gap) & ~gap) >> 1;
            U minus = (gap & ~(3*gap)) >> 1;
            U mask=plus|minus;
            assert(plus==gap+minus && !(mask & (mask>>1)));
            int cost=2*__builtin_popcountll(mask)-(gap&1);
            assert(cost>0 && cost<20);
            ++frequency[cost];
        }
        previousValue=base;
        ++countSteps;
        return;
    }
    assert(id>=0 && id<int(rules.size()));
    Alphabet a{};
    for(int i=0;i<10;++i)a[i]=rules[id][i].digit;
    sort(a.begin(),a.end());
    assert(a[0]==0 && a[9]<=99 && adjacent_find(a.begin(),a.end())==a.end());
    if(firstVisit[axis][level]){
        sets[axis][level]=a;
        firstVisit[axis][level]=false;
    } else assert(sets[axis][level]==a);
    for(auto p:rules[id]) {
        assert(-1<=p.child && p.child<id);
        stream(p.child,level-1,base+U(p.digit)*power100[level-1]);
    }
}

void audit(int d,int bound) {
    ifstream in("d"+to_string(d)+".txt");
    int depth,size,root[2];
    assert(in>>depth>>root[0]>>root[1]>>size);
    assert(d==depth && size>0);
    rules.resize(size);
    for(auto& r:rules)for(auto& p:r)assert(in>>p.digit>>p.child);
    string extra;
    assert(!(in>>extra));
    fill(begin(frequency),end(frequency),0);
    U n=1;
    for(int i=0;i<d;++i)n*=10;
    for(axis=0;axis<2;++axis) {
        fill(begin(firstVisit[axis]),end(firstVisit[axis]),true);
        countSteps=0;
        stream(root[axis],d,0);
        assert(countSteps==n);
    }
    for(int i=1;i<=d;++i){
        array<bool,100> seen{};
        for(int a:sets[0][i])for(int b:sets[1][i]){
            assert(a+b<100 && !seen[a+b]);
            seen[a+b]=true;
        }
    }
    U total=0;
    cout<<"d="<<d<<" frequencies";
    for(int i=1;i<=bound;++i){total+=frequency[i];cout<<" "<<frequency[i];}
    assert(frequency[bound] && total==2*(n-1));
    cout<<" grid edges "<<total*n<<endl;
}
int main(){
    power100[0]=1;
    for(int i=1;i<9;++i)power100[i]=power100[i-1]*100;
    audit(1,3);audit(3,4);audit(4,5);audit(7,6);audit(8,8);
}

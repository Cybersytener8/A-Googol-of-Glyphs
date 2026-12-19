// Verify the three depth-six arrays without calling or linking the generator.
// Requires C++17 and a little-endian host. OpenMP is optional.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#ifdef NDEBUG
#error Checks require assertions
#endif
using namespace std;
using I = int64_t;
using U = uint32_t;
using Byte = unsigned char;
constexpr int N = 10000;
constexpr I P[] = {1,64,4096,524288,67108864,4294967296LL};

// Check all pairs of congruent ranks in two sibling intervals. Equal
// remainders cancel, so only quotient breakpoints can change the cost.
bool safe(I a, I b, I w, I p) {
    if (a > b) swap(a,b);
    if (b-a+w <= 43*p) return true;
    for (I t = ((b-a-w)/p+1)*p; t < b-a+w; t += p) {
        I end = min(a+w,b+w-t);
        for (I x = max(a,b-t); x < end; x = (x/p+1)*p) {
            I z = x ^ (x+t);
            if (__builtin_popcountll(z ^ (z>>1)) > 6) return false;
        }
    }
    return true;
}

// Byte values are one plus the subinterval index, in spatial row order.
void group(const Byte* slots, I parent, I w, I p) {
    bool used[100] = {};
    I starts[100];
    for (int i = 0; i < 100; ++i) {
        int v = int(slots[i])-1;
        assert(0 <= v && v < 100 && !used[v]);
        used[v] = true;
        starts[i] = (100*parent+v)*w;
        if (i >= 10) assert(safe(starts[i-10],starts[i],w,p));
        if (i%10) assert(safe(starts[i-1],starts[i],w,p));
    }
}

vector<U> upper() {
    const U one = 1;
    assert(*reinterpret_cast<const Byte*>(&one) == 1);
    vector<U> ids(1000000);
    ifstream in("d6.bin",ios::binary), level("level4.bin",ios::binary);
    assert(in.read(reinterpret_cast<char*>(ids.data()),4000000) && in.peek()==EOF);
    vector<U> result(N*N);
    Byte slots[100];
    for (int j = 0; j < 1000; ++j) for (int i = 0; i < 1000; ++i) {
        U id = ids[1000*j+i];
        assert(id < 1000000 && level.read(reinterpret_cast<char*>(slots),100));
        group(slots,id,10000,P[2]);
        for (int k = 0; k < 100; ++k)
            result[(10*j+k/10)*N+10*i+k%10] = 100*id+slots[k]-1;
    }
    assert(level.peek()==EOF);
    int n = 1000;
    I w = 1000000;
    for (int r = 3; r <= 5; ++r) {
        vector<U> next(n*n/100);
        for (int y = 0; y < n; y += 10) for (int x = 0; x < n; x += 10) {
            U parent = ids[y*n+x]/100;
            for (int k = 0; k < 100; ++k) {
                U id = ids[(y+k/10)*n+x+k%10];
                assert(id/100 == parent);
                slots[k] = 1 + id%100;
            }
            group(slots,parent,w,P[r]);
            next[(y/10)*(n/10)+x/10] = parent;
        }
        ids.swap(next);
        n /= 10;
        w *= 100;
    }
    assert(ids.size()==1 && ids[0]==0);
    return result;
}

I period(int line) {
    assert(line > 0 && line < N);
    int r = 2;
    while (line%10 == 0) { ++r; line /= 10; }
    return P[r];
}

I shift(I a, I b, I p) {
    I s = (b-a) % p;
    if (s > p/2) s -= p;
    if (s < -p/2) s += p;
    assert(abs(s) <= 75);
    return s;
}

struct Stats { I shortSides=0, mixed=0, junctions=0; };

// Each block of side 100 owns the seams immediately to its right and
// below. For a short seam mark both incident terminal tiles at their
// common corner. Noncorner perimeter tiles meet at most one old side.
Stats check_row(int y, const vector<U>& ids, int fd) {
    Stats stats;
    vector<Byte> bytes(2*100*N);
    I length = (y==N-1 ? 1 : 2)*100*N;
    assert(pread(fd,bytes.data(),length,I(y)*100*N) == length);
    auto start = [&](int x,int dy,int k) -> I {
        int v = bytes[(dy*N+x)*100+k];
        assert(v >= 1 && v <= 100);
        return 100*(I(ids[(y+dy)*N+x])*100+v-1);
    };
    for (int x = 0; x < N; ++x) {
        group(&bytes[x*100],ids[y*N+x],100,P[1]);
        for (int axis = 0; axis < 2; ++axis) {
            int line = (axis ? y : x)+1;
            if (line == N) continue;
            I p = period(line), previous = 0, prevSpan = 0;
            for (int j = 0; j < 10; ++j) {
                int k = axis ? j : j*10;
                I a = start(x,0,k+(axis ? 90 : 9)), b = start(x+1-axis,axis,k);
                I delta = shift(a,b,p);
                I span = 100-abs(delta), s = a+max(I(0),delta);
                if (span < 34) {
                    // A short edge away from a corner has no competitor.
                    ++stats.shortSides;
                }
                if (j) {
                    I L = (j==1 || j==9) ? 4 : 14;
                    I low = s-previous-prevSpan+L, high = s-previous+span-L;
                    assert(low+((-low%64+64)%64) <= high);
                    ++stats.mixed;
                }
                previous = s;
                prevSpan = span;
            }
        }
        if (y+1 < N && x+1 < N) {
            I a=start(x,0,99), b=start(x+1,0,90);
            I c=start(x,1,9), d=start(x+1,1,0);
            I u=shift(a,b,period(x+1)), v=shift(a,c,period(y+1));
            I w=shift(c,d,period(x+1)), z=shift(b,d,period(y+1));
            assert(u+z == v+w);
            I span = max({I(0),u,v,u+z}) - min({I(0),u,v,u+z});
            assert(span <= 86);
            assert(max(abs(u),abs(w)) <= 66 || max(abs(v),abs(z)) <= 66);
            ++stats.junctions;
        }
    }
    return stats;
}

int main() {
    auto ids = upper();
    cout << "First four subdivisions passed." << endl;
    int fd=open("level5.bin",O_RDONLY);
    struct stat st;
    assert(fd>=0 && fstat(fd,&st)==0 && st.st_size==I(N)*N*100);
    I shorts=0, mixed=0, junctions=0;
    #pragma omp parallel for schedule(dynamic,8) reduction(+:shorts,mixed,junctions)
    for (int y=0; y<N; ++y) {
        Stats s=check_row(y,ids,fd);
        shorts+=s.shortSides;
        mixed+=s.mixed;
        junctions+=s.junctions;
    }
    assert(close(fd)==0);
    assert(mixed==18LL*N*(N-1) && junctions==I(N-1)*(N-1));
    cout << "Short sides " << shorts << ", mixed junctions " << mixed
         << ", double-old junctions " << junctions << endl;
    I total=180LL*N*N*100;
    for (I side=10; side<1000000; side*=10) {
        I parents=100000/side;
        I count=180*parents*parents;
        cout << "Child side " << side << ", interfaces " << count << endl;
        total+=side*count;
    }
    assert(total==2LL*1000000*999999);
    cout << "Grid edges covered with terminal lemma " << total << endl;
}

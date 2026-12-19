// Independent check for Note 07. C++20, about 200 MiB of memory.
// Each word represents a full block of 32 cells with the same high field.
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using Word = std::uint32_t;
using Count = std::uint64_t;
constexpr Word Y = 3125, R = 48828125, B = 32;
constexpr Word gray(Word i) { return i ^ (i >> 1); }

void require(bool ok) {
    if (!ok) throw std::runtime_error("invalid reversal or edge");
}

// Set a single bit at each round, following the proof in Note 06.
Word update(Word w, Word i, Word D, int t) {
    if (i >= D) return w;
    int v = std::countr_zero(D);
    if (v && t == 1) return w ^ (1u << (v-1));
    int u = t - (v != 0);
    int r = v + u/2;
    if (r >= 12) return w;
    Word j = D-1-i;
    if (u == 1 || u % 2 == 0) return w ^ ((w ^ j ^ (D >> 1)) & (1u << r));
    return w ^ ((w ^ gray(j)) & (1u << (r-1)));
}

int main() {
    std::vector<Word> words(R);
    std::vector<Word> seen((R+31)/32);
    Count across = 0, along = 0, joins = 0;
    for (Word c : {0u, 1u}) {
        Word D = R-c*Y;
        for (Word t=0; t<32; ++t) {
            std::fill(seen.begin(), seen.end(), 0);
            Word prev = 0;
            for (Word i=0; i<R; ++i) {
                Word old = words[i];
                Word w = t ? update(old, i, D, t) : gray(i);
                words[i] = w;
                Word h = w ^ (R >> 1);
                require(h < R);
                Word bit = 1u << (h%32);
                require(!(seen[h/32] & bit));
                seen[h/32] |= bit;
                if (t && old != w) {
                    require(std::has_single_bit(old ^ w));
                    along += B;
                }
                if (i%Y) {
                    int d = std::popcount(prev ^ w);
                    require(d == 1 || d == 2);
                    across += d == 2;
                }
                prev = w;
            }
        }
        // All start seams share gray(i). At a finish seam, the even
        // strip uses the next pair. Verify those endpoints first.
        if (c == 0) {
            // Check against the closed form before reusing the buffer.
            for (Word i=0; i<R; ++i)
                require(words[i] == ((gray(i) & ~4095u) | gray((R-1-i) & 4095u)));
        } else {
            for (Word i=0; i<D; ++i) {
                Word right = (gray(i+Y) & ~4095u) | gray((D-1-i) & 4095u);
                Word diff = right ^ words[i];
                require(!diff || std::has_single_bit(diff));
                if (diff) joins += B;
            }
        }
    }
    require(across == 137439089 && along == 32811587712ull && joins == 1192000000);
    Count total = 2ull*100000*1000000-100000-1000000;
    std::cout << "High words checked: " << 64ull*R << "\nTwo-bit edges (x, y inside, y joins): "
              << across << ' ' << along << ' ' << joins
              << "\nOne-bit edges: " << total-across-along-joins
              << "\nTwo-bit edges: " << across+along+joins << '\n';
}

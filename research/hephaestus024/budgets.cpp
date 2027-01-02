// Independent full-menu audit. No row symmetry reduction beyond the
// declared overall sign. No input from the synthesizer or its frozen banks.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <iostream>

using Row = std::array<int, 8>;
constexpr unsigned all = (1u << 28) - 1;
Row output[40];
int taps[40], panel[8];
unsigned blocks[40][40];
long long checked;

void build(int gap) {
    // Encode taps by two disjoint bit sets. World w has negative signs
    // on set bits and its fourth coordinate is positive.
    int n = 0;
    for (int pos = 1; pos < 16; ++pos) {
        for (int neg = 0; neg < pos; ++neg) {
            if (pos & neg) continue;
            for (int bit = 1; bit <= 8; bit *= 2) {
                int coeff = bool(pos & bit) - bool(neg & bit);
                taps[n] += std::abs(coeff);
                for (int w = 0; w < 8; ++w)
                    output[n][w] += (w & bit) ? -coeff : coeff;
            }
            for (int &v : output[n]) v = std::abs(v);
            ++n;
        }
    }
    if (n != 40) std::abort();
    for (int a = 0; a < n; ++a) for (int b = 0; b < n; ++b) {
        // Test the candidate common ranking by summed nominal magnitudes.
        // A violation of a forced order in either world obstructs it.
        unsigned data = 0;
        for (int x = 0; x < 8; ++x) for (int y = 0; y < x; ++y) {
            int u = output[a][x] - output[b][x];
            int v = output[a][y] - output[b][y];
            bool bad = (std::min(u, v) <= -gap && u+v >= 0) ||
                       (std::max(u, v) >= gap && u+v <= 0);
            data = 2*data + bad;
        }
        blocks[a][b] = data;
    }
}

bool separates(int size, int removed) {
    unsigned conflict = 0;
    for (int a = 0; a < size; ++a) if (a != removed)
        for (int b = 0; b < a; ++b) if (b != removed)
            conflict |= blocks[panel[a]][panel[b]];
    return conflict == all;
}

void audit(int size, int limit, int tapsLeft, bool protect, int i = 0, int next = 0) {
    if (i < size) {
        for (int p = next; p <= 40-(size-i); ++p) {
            int left = tapsLeft - taps[p];
            if (left < size-i-1) continue;
            panel[i] = p;
            audit(size, limit, left, protect, i+1, p+1);
        }
        return;
    }
    ++checked;
    if (protect) {
        for (int j = 0; j < size; ++j) if (!separates(size, j)) return;
    } else if (!separates(size, -1)) return;
    std::cerr << "Unexpected cheaper design at size " << size << " and "
              << limit-tapsLeft << " taps\n";
    std::exit(1);
}

void refute(const char *name, int ports, int cost, bool protect) {
    checked = 0;
    for (int k = 1; k <= ports; ++k) {
        int budget = k == ports ? cost - 1 : 4*k;
        audit(k, budget, budget, protect);
    }
    std::cout << name << " rejected " << checked << " cheaper banks" << std::endl;
}

int main() {
    build(1);
    refute("ideal", 4, 7, false);
    for (auto &r : output) r.fill(0);
    for (int &t : taps) t = 0;
    build(2);
    refute("robust", 5, 14, false);
    refute("protected", 8, 16, true);
}

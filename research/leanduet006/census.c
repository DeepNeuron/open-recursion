/* H-9466. Independent product search, comparison panel and factor test. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

typedef uint8_t Table[8];
static const Table orbit = {1,7,4,2,0,6,5,3};
static const Table echo = {1,7,7,1,0,6,6,0};
static const Table turn = {5,4,7,6,1,0,3,2};
static unsigned view(unsigned i) {
    return (i >> 1 & 2u) | ((i ^ (i >> 1)) & 1u);
}

/* No use of hidden equivalence classes here. Visit the actual state pairs.
   Distance zero denotes no distinction, since the start is shared. */
static unsigned distance(const Table c, const Table d) {
    uint64_t seen = UINT64_C(1) << 36;
    unsigned queue[64] = {36}, lo = 0, hi = 1, depth = 0;
    while (lo < hi) {
        unsigned end = hi;
        depth++;
        while (lo < end) {
            unsigned i = queue[lo++], x = i >> 3, y = i & 7;
            unsigned dest[] = {orbit[x]*8u+echo[y], turn[x]*8u+turn[y], c[x]*8u+d[y]};
            for (int k = 0; k < 3; k++) {
                unsigned j = dest[k];
                if (((j >> 3) ^ j) & 4u) return depth;
                uint64_t bit = UINT64_C(1) << j;
                if (!(seen & bit)) {
                    seen |= bit;
                    queue[hi++] = j;
                }
            }
        }
    }
    return 0;
}

static int factor(const Table c, const Table d) {
    for (unsigned i = 0; i < 8; i++) {
        if (view(c[i]) != view(d[i]) || view(c[i]) != view(d[i^3])) return 0;
    }
    return 1;
}

static Table left, right;
static uint8_t prepX[12], prepY[12];
static void prepare(void) {
    const char *words[] = {"A","B","BAB","ABAB","","AB","ABA","BA",
                           "BAA","BAAA","BABA","ABAA"};
    for (int j = 0; j < 12; j++) {
        unsigned x = 4, y = 4;
        for (const char *p = words[j]; *p; p++) {
            x = *p == 'A' ? orbit[x] : turn[x];
            y = *p == 'A' ? echo[y] : turn[y];
        }
        prepX[j] = x;
        prepY[j] = y;
    }
}

static int panel(const Table c, const Table d) {
    for (int i = 0; i < 12; i++) {
        unsigned x = c[prepX[i]], y = d[prepY[i]];
        if ((x >> 2) != (y >> 2) || (orbit[x] >> 2) != (echo[y] >> 2)) return 0;
    }
    return 1;
}
static int perm(const Table c) {
    unsigned used = 0;
    for (int j = 0; j < 8; j++) used |= 1u << c[j];
    return used == 255;
}

static unsigned counts[3][65], misses[2];
static void scan(unsigned kind, unsigned code) {
    for (unsigned i = 0; i < 8; i++) {
        if (kind == 0) left[i] = right[i] = code >> (i*3) & 7;
        else {
            left[i] = (i & 4) | (code >> (2*(i&3)) & 3);
            right[i] = (i & 4) | (code >> (8+2*(i&3)) & 3);
        }
    }
    unsigned dist = distance(left,right);
    counts[kind][dist]++;
    if (!kind && perm(left)) counts[2][dist]++;
    int f = factor(left,right), p = panel(left,right);
    if (f != (dist==0) || p != (dist==0) || dist>6) {
        if (!misses[kind]++)
            fprintf(stderr,"first counterexample family=%u code=%u distance=%u factor=%d panel=%d\n",
                    kind,code,dist,f,p);
    }
}

int main(void) {
    prepare();
    for (unsigned i = 0; i < (1u<<24); i++) scan(0,i);
    for (unsigned i = 0; i < (1u<<16); i++) scan(1,i);
    const char *names[] = {"common","paired_hidden","permutations"};
    printf("{\n");
    for (int i = 0; i < 3; i++) {
        printf("  \"%s\": {\"blind\": %u",names[i],counts[i][0]);
        for (int j = 1; j <= 64; j++)
            if (counts[i][j]) printf(", \"%d\": %u",j,counts[i][j]);
        printf("},\n");
    }
    printf("  \"mismatches\": [%u, %u]\n}\n",misses[0],misses[1]);
    return (misses[0] || misses[1] || counts[0][0]!=65536 ||
            counts[2][0]!=384 || !counts[0][6]) ? EXIT_FAILURE : EXIT_SUCCESS;
}

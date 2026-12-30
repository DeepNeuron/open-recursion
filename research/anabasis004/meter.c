/* Read (binary exponent, base offset, quarter steps) triples.
   Return the measured change in the positive double's encoding. */
#include <fenv.h>
#include <float.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

_Static_assert(FLT_RADIX == 2 && DBL_MANT_DIG == 53 && DBL_MAX_EXP == 1024
               && sizeof(double) == sizeof(uint64_t), "requires binary64");

static uint64_t bits(double x) {
    uint64_t result;
    memcpy(&result, &x, sizeof result);
    return result;
}

int main(void) {
    if (fegetround() != FE_TONEAREST || bits(1.0) != UINT64_C(0x3ff0000000000000))
        return 2;
    int e, n, d, fields;
    while ((fields = scanf("%d%d%d", &e, &n, &d)) == 3) {
        if (e < -500 || e > 500 || n < 0 || n > 37 || d < 0 || d > 3)
            return 3;
        uint64_t start = ((uint64_t)(e + 1023) << 52) + (unsigned)n;
        double x;
        memcpy(&x, &start, sizeof x);
        volatile double base = x;
        volatile double addend = ldexp((double)d, e - 54);
        volatile double output = base + addend;
        uint64_t after = bits(output);
        if (after < start || after > start + 1) return 4;
        printf("%d %d %d %d\n", e, n, d, (int)(after - start));
    }
    return fields == EOF && !ferror(stdin) ? 0 : 5;
}

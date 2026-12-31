/* Fixed instruction B. The emitted bit tests for a change of value. */
#include <fenv.h>
#include <float.h>
#include <math.h>
#include <stdio.h>

_Static_assert(FLT_RADIX == 2 && FLT_MANT_DIG == 24 && DBL_MANT_DIG == 53
               && FLT_MAX_EXP == 128 && DBL_MAX_EXP == 1024, "binary32/64 required");

int main(void) {
    if (fegetround() != FE_TONEAREST) return 2;
    int width, e, gap, steps, fields;
    while ((fields = scanf("%d %d %d %d", &width, &e, &gap, &steps)) == 4) {
        if ((width != 32 && width != 64) || e < -60 || e > 60 ||
            gap < 1 || gap > 8388608 || steps < 1 || steps > 8388616) return 3;
        const double spacing = ldexp(1.0, e - (width == 32 ? 23 : 52));
        const double start = ldexp(1.0, e+1) - spacing * gap;
        const double add = spacing * 0.75;
        printf("%d %d %d %d ", width, e, gap, steps);
        if (width == 32) {
            volatile float x = (float)start;
            if ((double)x != start || (double)(float)add != add) return 4;
            for (int i = 0; i < steps; ++i) {
                const float previous = x;
                x = previous + (float)add;
                if (!isfinite(x) || x < previous) return 5;
                putchar(x != previous ? '1' : '0');
            }
        } else {
            volatile double x = start;
            for (int i = 0; i < steps; ++i) {
                const double previous = x;
                x = previous + add;
                if (!isfinite(x) || x < previous) return 5;
                putchar(x != previous ? '1' : '0');
            }
        }
        putchar('\n');
    }
    return fields == EOF && !ferror(stdin) && !ferror(stdout) ? 0 : 6;
}

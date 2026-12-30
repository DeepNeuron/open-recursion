/* Each word starts from a fresh power of two. Expose only move bits. */
#include <fenv.h>
#include <float.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

_Static_assert(FLT_RADIX == 2 && FLT_MANT_DIG == 24 && DBL_MANT_DIG == 53
               && FLT_MAX_EXP == 128 && DBL_MAX_EXP == 1024, "binary32/64 required");

int main(void) {
    if (fegetround() != FE_TONEAREST) return 2;
    char word[512], out[512];
    int width, e, fields;
    while ((fields = scanf("%d %d %511s", &width, &e, word)) == 3) {
        if ((width != 32 && width != 64) || e < -60 || e > 60) return 3;
        if (strspn(word, "ABC") != strlen(word)) return 4;
        const double spacing = ldexp(1.0, e - (width == 32 ? 23 : 52));
        volatile float x = ldexpf(1.0f, e);
        volatile double y = ldexp(1.0, e);
        size_t i;
        for (i = 0; word[i]; ++i) {
            const int q = word[i] == 'A' ? 1 : word[i] == 'B' ? 3 : 2;
            const double delta = q * (spacing / 4.0);
            double diff;
            if (width == 32) {
                const float prev = x;
                x = prev + (float)delta;
                diff = (double)x - (double)prev;
            } else {
                const double prev = y;
                y = prev + delta;
                diff = y - prev;
            }
            if (diff != 0 && diff != spacing) return 5;
            out[i] = diff == 0 ? '0' : '1';
        }
        out[i] = 0;
        if (printf("%d %d %s %s\n", width, e, word, out) < 0) return 6;
    }
    return fields == EOF && !ferror(stdin) && !ferror(stdout) ? 0 : 7;
}

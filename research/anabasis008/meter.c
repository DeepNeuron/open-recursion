/* Independent volatile additions. The sensor reads distance in initial grid units. */
#include <fenv.h>
#include <float.h>
#include <math.h>
#include <stdio.h>
#include <string.h>

_Static_assert(FLT_RADIX == 2 && FLT_MANT_DIG == 24 && DBL_MANT_DIG == 53
               && FLT_MAX_EXP == 128 && DBL_MAX_EXP == 1024, "binary32/64 required");

static void sense(double a, double b, double edge, double unit) {
    const int x = (int)((edge-a)/unit), y = (int)((edge-b)/unit);
    int u = 2*x + 3*y;
    printf(" %d %d", u, u*u + x+y);
}

int main(void) {
    if (fegetround() != FE_TONEAREST) return 2;
    char mode, word[1024];
    int width, e, x, y, fields;
    while ((fields = scanf(" %c %d %d %d %d %1023s", &mode,&width,&e,&x,&y,word)) == 6) {
        if ((width != 32 && width != 64) || e < -60 || e > 60 ||
            x < 0 || x > 1024 || y < 0 || y > 1024 ||
            !strchr("IST",mode) || strspn(word,"ABC") != strlen(word)) return 3;
        const double edge = ldexp(1.0,e+1);
        const double unit = ldexp(1.0,e-(width==32 ? 23 : 52));
        const double add = unit * 0.75;
        volatile double a = edge - x*unit, b = edge - y*unit;
        volatile float f = (float)a, g = (float)b;
        if (width == 32 && ((double)f != a || (double)g != b || (double)(float)add != add)) return 4;
        printf("%c %d %d %d %d %s",mode,width,e,x,y,word);
        sense(a,b,edge,unit);
        if (mode != 'I') for (size_t i = 0; word[i]; ++i) {
            const double prev_a = a, prev_b = b;
            if (width == 32) {
                if (word[i] != 'C') f = f + (float)add;
                if (word[i] != 'A') g = g + (float)add;
                a = f;
                b = g;
            } else {
                if (word[i] != 'C') a = a + add;
                if (word[i] != 'A') b = b + add;
            }
            if ((a-prev_a != 0 && a-prev_a != unit) ||
                (b-prev_b != 0 && b-prev_b != unit)) return 5;
            if (mode == 'S' || !i) putchar(' ');
            putchar(a != prev_a || b != prev_b ? '1' : '0');
            if (mode == 'S') sense(a,b,edge,unit);
        }
        putchar('\n');
    }
    return fields == EOF && !ferror(stdin) && !ferror(stdout) ? 0 : 6;
}

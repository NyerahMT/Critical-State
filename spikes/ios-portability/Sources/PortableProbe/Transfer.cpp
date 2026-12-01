#include "PortableProbe.h"
#include <cmath>

int cs_transfer(double a, double b, double amount, double *out_a, double *out_b) {
    if (!out_a || !out_b || out_a == out_b || !std::isfinite(a) ||
        !std::isfinite(b) || !std::isfinite(amount) || a < 0 || b < 0)
        return 0;
    const double next_a = a - amount;
    const double next_b = b + amount;
    if (!std::isfinite(next_a) || !std::isfinite(next_b) || next_a < 0 || next_b < 0)
        return 0;
    *out_a = next_a;
    *out_b = next_b;
    return 1;
}

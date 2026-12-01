#ifndef CRITICAL_STATE_PORTABLE_PROBE_H
#define CRITICAL_STATE_PORTABLE_PROBE_H
#ifdef __cplusplus
extern "C" {
#endif
/* Synthetic two-account transfer; inputs and output use the same units.
   Returns 1 on success; on failure neither output is modified. */
int cs_transfer(double a, double b, double amount, double *out_a, double *out_b);
#ifdef __cplusplus
}
#endif
#endif

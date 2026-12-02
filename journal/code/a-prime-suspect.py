#!/usr/bin/env python3
"""Listings from "A Prime Suspect" (journal/a-prime-suspect.html).

Run:  python a-prime-suspect.py
Expected output (Python 3.10+, about three seconds):

    60053475
    1.4377494165
    115649732607
    [23, 89]
    []
    [3, 5, 7, 13, 17, 19, 31, 61, 89, 107, 127]
"""
from decimal import Decimal, getcontext

# Listing 1 - the size of the suspect M = 2**p - 1
getcontext().prec = 50
p = 199_493_323
x = p * Decimal(2).log10()
print(int(x) + 1)                              # decimal digits
print(str(Decimal(10) ** (x - int(x)))[:12])   # leading digits
print(pow(2, p, 10 ** 12) - 1)                 # last twelve digits


# Listing 2 - trial factoring in miniature
def small_factors(p: int, k_max: int) -> list[int]:
    """Prime-shaped divisors q = 2kp + 1 (k <= k_max) of 2**p - 1."""
    found = []
    for k in range(1, k_max + 1):
        q = 2 * k * p + 1
        if q % 8 not in (1, 7):      # every factor is +-1 (mod 8)
            continue
        if pow(2, p, q) == 1:        # q divides 2**p - 1
            found.append(q)
    return found


print(small_factors(11, 10))                   # M11 = 2047 = 23 * 89
print(small_factors(199_493_323, 2_000_000))   # no candidate q < 2**50 divides M


# Listing 3 - the Lucas-Lehmer test for small exponents
def lucas_lehmer(p: int) -> bool:
    """True if 2**p - 1 is prime (p an odd prime)."""
    m = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        s = (s * s - 2) % m
    return s == 0


odd_primes = [p for p in range(3, 128)
              if all(p % d for d in range(2, int(p ** 0.5) + 1))]
print([p for p in odd_primes if lucas_lehmer(p)])

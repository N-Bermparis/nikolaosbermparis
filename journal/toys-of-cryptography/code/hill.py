#!/usr/bin/env python3
"""A toy Hill cipher over the 26-letter alphabet.

Companion code for "Secrets Between Matrices" (Toys of Cryptography, no. 1).

    EDUCATIONAL ONLY. NOT SUITABLE FOR PRODUCTION SECURITY.
    The Hill cipher is linear and is broken by a few letters of known
    plaintext (see known_plaintext_attack below). Never use it, or any
    other code from this series, to protect real data.

Run:  python hill.py
"""
from math import gcd

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
M = 26


def minor(A, i, j):
    """A with row i and column j removed."""
    return [row[:j] + row[j + 1:] for r, row in enumerate(A) if r != i]


def det(A):
    """Determinant by cofactor expansion (fine for the small keys used here)."""
    if len(A) == 1:
        return A[0][0]
    return sum((-1) ** j * A[0][j] * det(minor(A, 0, j))
               for j in range(len(A)))


def inverse_mod(A, m=M):
    """Inverse of a square matrix modulo m, via the adjugate."""
    d = det(A) % m
    if gcd(d, m) != 1:
        raise ValueError(f"matrix is not invertible mod {m} (det = {d} shares a factor with {m})")
    d_inv = pow(d, -1, m)
    n = len(A)
    return [[d_inv * (-1) ** (i + j) * det(minor(A, j, i)) % m
             for j in range(n)] for i in range(n)]


def mat_mul(A, B, m=M):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) % m for j in range(len(B[0]))]
            for i in range(len(A))]


def to_numbers(text):
    return [ALPHABET.index(c) for c in text]


def to_text(numbers):
    return "".join(ALPHABET[x] for x in numbers)


def apply(K, letters, m=M):
    """Multiply each block of len(K) letters, as a column vector, by K."""
    n, x = len(K), to_numbers(letters)
    out = []
    for b in range(0, len(x), n):
        block = x[b:b + n]
        out += [sum(K[i][j] * block[j] for j in range(n)) % m for i in range(n)]
    return to_text(out)


def encrypt(K, plaintext):
    letters = "".join(c for c in plaintext.upper() if c in ALPHABET)
    letters += "X" * (-len(letters) % len(K))          # pad to a whole block
    return apply(K, letters)


def decrypt(K, ciphertext):
    return apply(inverse_mod(K), ciphertext)


def known_plaintext_attack(plain, cipher, n):
    """Recover an n x n key from n known plaintext/ciphertext blocks: K = C P^-1.

    Needs the plaintext blocks to form an invertible matrix P mod 26; if they
    do not, an attacker simply waits for (or guesses) a different set of blocks.
    """
    P = [[to_numbers(plain)[b * n + i] for b in range(n)] for i in range(n)]   # blocks as columns
    C = [[to_numbers(cipher)[b * n + i] for b in range(n)] for i in range(n)]
    return mat_mul(C, inverse_mod(P))


if __name__ == "__main__":
    K = [[3, 5],
         [2, 7]]
    print("det K mod 26     =", det(K) % M)                 # 11
    print("K^-1 mod 26      =", inverse_mod(K))             # [[3, 9], [14, 5]]
    print("K * K^-1 mod 26  =", mat_mul(K, inverse_mod(K)))  # identity

    print(encrypt(K, "HILL"))                               # JSKV
    print(decrypt(K, "JSKV"))                               # HILL

    c = encrypt(K, "Secrets between matrices")
    print(c)
    print(decrypt(K, c))

    print("recovered key    =", known_plaintext_attack("HILL", "JSKV", 2))

    # A singular key: det = 13 shares a factor with 26, so two plaintexts collide.
    S = [[2, 1], [1, 7]]
    print(encrypt(S, "HI"), encrypt(S, "JE"))               # WL WL

import secrets

import gmpy2
from gmpy2 import mpz

from neutrosophic import to_coords, from_coords


# Seeded from the OS; an unseeded GMP state would repeat the same primes every run
rng = gmpy2.random_state(secrets.randbits(128))


def get_prime(bits):
    while True:
        n = gmpy2.mpz_urandomb(rng, bits)

        n = n | (mpz(1) << (bits - 1))
        n = n | 1

        p = gmpy2.next_prime(n)

        if gmpy2.bit_length(p) == bits:
            return p


def factor(n):
    n = mpz(n)
    factors = set()

    if n % 2 == 0:
        factors.add(mpz(2))
        n //= 2

    if n > 1:
        factors.add(n)

    return factors


def primitive_root(p):
    p = mpz(p)
    factors = factor(p - 1)

    g = mpz(2)

    while g < p:
        good = True

        for q in factors:
            if gmpy2.powmod(
                g,
                (p - 1) // q,
                p
            ) == 1:
                good = False
                break

        if good:
            return g

        g += 1

    raise ValueError("could not find a primitive root")


def make_safe_prime(bits):
    while True:
        q = get_prime(bits - 1)
        p = 2 * q + 1

        if gmpy2.bit_length(p) != bits:
            continue

        if gmpy2.is_prime(p):
            return p


def make_neutro_prime(bits):
    a = make_safe_prime(bits)
    c = make_safe_prime(bits)

    while c == a:
        c = make_safe_prime(bits)

    b = c - a

    return (a, b)


def make_rsa_neutro_prime(bits):
    a = get_prime(bits)
    c = get_prime(bits)

    while c == a:
        c = get_prime(bits)

    b = c - a

    return (a, b)


def make_generator(a, ac):
    g1 = primitive_root(a)
    g2 = primitive_root(ac)

    return from_coords(g1, g2)


if __name__ == "__main__":

    bits = 16

    P = make_neutro_prime(bits)

    print("P =", P)
    print("P coordinates =", to_coords(*P))

    G = make_generator(
        P[0],
        P[0] + P[1]
    )

    print("G =", G)
    print("G coordinates =", to_coords(*G))
import gmpy2
from gmpy2 import mpz

def to_coords(a, b):
    a = mpz(a)
    b = mpz(b)
    return (a, a + b)

def from_coords(u, v):
    u = mpz(u)
    v = mpz(v)
    return (u, v - u)

def neutro_add(a1, b1, a2, b2):
    return (
        mpz(a1) + mpz(a2),
        mpz(b1) + mpz(b2)
    )

def neutro_mul(a1, b1, a2, b2):

    u1, v1 = to_coords(a1, b1)
    u2, v2 = to_coords(a2, b2)

    return from_coords(u1 * u2, v1 * v2)

def my_gcd(x, y):
    return gmpy2.gcd(mpz(x), mpz(y))

def is_coprime(a1, b1, a2, b2):
    g1 = my_gcd(a1, a2)
    g2 = my_gcd(a1 + b1, a2 + b2)

    return g1 == 1 and g2 == 1

def phi(n):
    n = mpz(n)

    if n <= 0:
        return mpz(0)

    result = n
    temp = n
    p = mpz(2)

    while p * p <= temp:
        if temp % p == 0:
            while temp % p == 0:
                temp //= p

            result -= result // p

        p += 1

    if temp > 1:
        result -= result // temp

    return result

def phi_s(x, y):

    x = mpz(x)
    y = mpz(y)

    p1 = phi(x)
    p2 = phi(x + y)

    return from_coords(p1, p2)

def mod_exp(x, y, e1, e2, m, n):

    x = mpz(x)
    y = mpz(y)
    e1 = mpz(e1)
    e2 = mpz(e2)
    m = mpz(m)
    n = mpz(n)

    mod1 = m
    mod2 = m + n

    c1 = gmpy2.powmod(x, e1, mod1)
    c2 = gmpy2.powmod(x + y, e1 + e2, mod2)

    return from_coords(c1, c2)

def ext_gcd(a, b):

    a = mpz(a)
    b = mpz(b)

    r0, r1 = a, b
    s0, s1 = mpz(1), mpz(0)
    t0, t1 = mpz(0), mpz(1)

    while r1 != 0:
        q = r0 // r1

        r0, r1 = r1, r0 - q * r1
        s0, s1 = s1, s0 - q * s1
        t0, t1 = t1, t0 - q * t1

    return r0, s0, t0

def inverse(e, m):
    e = mpz(e)
    m = mpz(m)

    g, x, _ = ext_gcd(e % m, m)

    if g != 1:
        raise ValueError("no inverse exists, not coprime")

    return x % m

def mod_inv(e1, e2, f1, f2):

    e1 = mpz(e1)
    e2 = mpz(e2)
    f1 = mpz(f1)
    f2 = mpz(f2)

    s1 = inverse(e1 % f1, f1)

    total = inverse(
        (e1 + e2) % (f1 + f2),
        f1 + f2
    )

    s2 = total - s1

    return (s1, s2)
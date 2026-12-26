import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from gmpy2 import mpz  # noqa: E402

from neutrosophic import (  # noqa: E402
    to_coords, from_coords,
    neutro_add, neutro_mul,
    my_gcd, is_coprime, phi, phi_s,
    mod_exp, ext_gcd, inverse, mod_inv
)

failures = 0

def check(name, got, expected):
    global failures
    if got == expected:
        print("PASS -", name, "->", got)
    else:
        failures += 1
        print("FAIL -", name, "got", got, "expected", expected)

check("to_coords(3,2)", to_coords(3, 2), (3, 5))
check("to_coords(7,-4)", to_coords(7, -4), (7, 3))

check("from_coords(3,5)", from_coords(3, 5), (3, 2))

check(
    "round trip",
    from_coords(*to_coords(7, -4)),
    (7, -4)
)

check(
    "addition example",
    neutro_add(3, 2, 5, 6),
    (8, 8)
)

check(
    "addition with negative",
    neutro_add(7, -1, 2, 4),
    (9, 3)
)

check(
    "multiplication example",
    neutro_mul(3, 2, 5, 6),
    (15, 40)
)

check(
    "another multiplication",
    neutro_mul(7, 3, 2, 5),
    (14, 56)
)

check(
    "multiplication by zero",
    neutro_mul(0, 0, 9, 4),
    (0, 0)
)

check("gcd 48 and 18", my_gcd(48, 18), 6)
check("gcd 101 and 10", my_gcd(101, 10), 1)

check(
    "coprime example 1",
    is_coprime(3, 2, 7, 1),
    True
)

check(
    "coprime example 2",
    is_coprime(3, 2, 4, 1),
    False
)

check("phi(13)", phi(13), 12)
check("phi(12)", phi(12), 4)

check(
    "phi_s(5,2)",
    phi_s(5, 2),
    (4, 2)
)

check(
    "phi_s(15,40)",
    phi_s(15, 40),
    (8, 32)
)

check(
    "phi_s(11,2)",
    phi_s(11, 2),
    (10, 2)
)

check(
    "modular exponentiation",
    mod_exp(2, 3, 3, 1, 7, 4),
    (1, 8)
)

check(
    "modular exponentiation 2",
    mod_exp(3, 1, 2, 2, 5, 2),
    (4, 0)
)

g, x, y = ext_gcd(48, 18)

check("ext_gcd gcd", g, 6)
check("ext_gcd check", 48 * x + 18 * y, 6)

g, x, y = ext_gcd(35, 12)

check("ext_gcd second gcd", g, 1)
check("ext_gcd second check", 35 * x + 12 * y, 1)

check("inverse of 3 mod 7", inverse(3, 7), 5)

check("inverse of 4 mod 11", inverse(4, 11), 3)

check(
    "neutrosophic modular inverse",
    mod_inv(3, 1, 7, 4),
    (5, -2)
)

check(
    "neutrosophic modular inverse 2",
    mod_inv(2, 1, 5, 2),
    (3, 2)
)

s1, s2 = mod_inv(3, 1, 7, 4)

first = (3 * s1) % 7
second = (4 * (s1 + s2)) % 11

check(
    "inverse multiplication check",
    (first, second),
    (1, 1)
)

check(
    "addition with negative b",
    neutro_add(3, -5, 1, 1),
    (4, -4)
)

big = mpz(2) ** 256 + 12345

check(
    "256 bit gcd",
    my_gcd(big, 1),
    1
)

check(
    "256 bit addition",
    neutro_add(big, 5, 10, 20),
    (big + 10, 25)
)

print()
print("All arithmetic tests finished." if failures == 0 else f"{failures} test(s) failed.")
sys.exit(1 if failures else 0)


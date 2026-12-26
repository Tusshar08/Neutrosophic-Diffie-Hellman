# Neutrosophic Authenticated Diffie–Hellman

A Python implementation of arithmetic over the **neutrosophic integers** ℤ(I), numbers of the form `a + bI` with `I² = I`, and a Diffie–Hellman key exchange over them whose public values are authenticated with neutrosophic RSA signatures. Big-integer arithmetic uses GMP through `gmpy2`.

## Core idea

The map `Φ(a + bI) = (a, a + b)` is a ring isomorphism from ℤ(I) to ℤ × ℤ. Multiplication, exponentiation, totients and inverses can therefore be computed coordinate by coordinate with ordinary integer algorithms and mapped back.

## Protocol

```
Alice                                             Bob
A  = G^a mod P
σA = A^D_alice mod N_alice     ── (A, σA) ──▶     verify σA^E == A, else abort
                                                  B  = G^b mod P
verify σB^E == B, else abort   ◀── (B, σB) ──     σB = B^D_bob mod N_bob
K = B^a mod P                                     K = A^b mod P
```

Without the signatures, an attacker in the middle can replace `A` and `B` with values of their own and share a separate key with each side. With them, a forged value has to verify under the real sender's public key, so it is rejected before any shared secret is computed. The demo includes this attack.

## Project structure

```
.
├── src/
│   ├── neutrosophic.py        # ℤ(I) arithmetic: product, GCD, totient, powers, inverses
│   ├── params.py              # Neutrosophic primes (from safe primes) and generators
│   └── authenticated_dh.py    # Signed key exchange and man-in-the-middle demo
├── tests/
│   ├── test_neutrosophic.py   # 32 arithmetic checks, including 256-bit values
│   └── test_vectors.py        # Replays the files in examples/
├── examples/                  # Test vectors: two honest exchanges and one tampered one
└── requirements.txt
```

## Setup

Needs Python 3 and `gmpy2`. Tested with Python 3.15 and gmpy2 2.3.2.

```sh
pip install -r requirements.txt
```

## Usage

```sh
python src/authenticated_dh.py                                  # built-in parameters
python src/authenticated_dh.py --dh-bits 256 --rsa-bits 256     # new 256-bit parameters and keys
```

The default run uses fixed values (64-bit DH primes, 128-bit RSA moduli) so that the exchange is reproducible. `--dh-bits` generates new primes, a generator, secrets and RSA key pairs of the requested size. `--rsa-bits` sets the size of each generated RSA prime, including the attacker's.

Among the output:

```
Alice signature verified: True
Bob signature verified: True
Shared secret matches: True
...
Eve's fake value accepted: False
```

Print a sample prime and generator:

```sh
python src/params.py
```

## Tests

```sh
python tests/test_neutrosophic.py
python tests/test_vectors.py
```

## Limitations

This is a study implementation, not for real use.

- ℤ(I) is isomorphic to ℤ × ℤ, so the neutrosophic form adds no security over running the protocol twice with ordinary integers.
- Signatures are textbook RSA with no hashing or padding.
- There is no replay protection.
- Each side is assumed to hold the other's authentic public key already.

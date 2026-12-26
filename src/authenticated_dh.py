import argparse
import random
import secrets

from neutrosophic import (
    to_coords,
    from_coords,
    is_coprime,
    mod_exp,
    mod_inv,
    neutro_mul
)

from params import (
    make_neutro_prime,
    make_rsa_neutro_prime,
    make_generator
)

def find_public_exponent(M):
    for e1 in range(3, 300):
        for e2 in range(-15, 15):
            if is_coprime(e1, e2, M[0], M[1]):
                return (e1, e2)

    raise ValueError("could not find a suitable public exponent")

def rsa_keygen(bits):
    P = make_rsa_neutro_prime(bits)
    Q = make_rsa_neutro_prime(bits)

    while P == Q:
        Q = make_rsa_neutro_prime(bits)

    N = neutro_mul(P[0], P[1], Q[0], Q[1])

    p1, p2 = to_coords(*P)
    q1, q2 = to_coords(*Q)

    m1 = (p1 - 1) * (q1 - 1)
    m2 = (p2 - 1) * (q2 - 1)

    M = from_coords(m1, m2)

    E = find_public_exponent(M)
    D = mod_inv(E[0], E[1], M[0], M[1])

    public_key = (N, E)
    private_key = D

    return public_key, private_key

def rsa_sign(message, private_key, public_key):
    N, E = public_key

    return mod_exp(
        message[0],
        message[1],
        private_key[0],
        private_key[1],
        N[0],
        N[1]
    )

def rsa_verify(message, signature, public_key):
    N, E = public_key

    recovered = mod_exp(
        signature[0],
        signature[1],
        E[0],
        E[1],
        N[0],
        N[1]
    )

    return recovered == message

def dh_public_value(G, secret, P):
    return mod_exp(
        G[0],
        G[1],
        secret[0],
        secret[1],
        P[0],
        P[1]
    )

def dh_shared_secret(public_value, secret, P):
    return mod_exp(
        public_value[0],
        public_value[1],
        secret[0],
        secret[1],
        P[0],
        P[1]
    )

def random_secret(limit=500):
    return (
        random.randrange(2, limit),
        random.randrange(2, limit)
    )

def print_neutro(name, value):
    print(f"{name} = {value}")
    print(f"coordinates = {to_coords(*value)}")

def fixed_parameters():
    """The built-in exchange: 64-bit DH primes and 128-bit RSA moduli."""
    rsa_e = (65537, 0)
    return {
        "P": (14458233079703294963, 1424782997494415256),
        "G": (2, 0),
        "alice_secret": (11845210001542879780, 799208228920883799),
        "bob_secret": (14962480056984008653, 106499879826299137),
        "alice_public_key": (
            (102438670767192822391462775660552043899, 17060943195818968867987881217195025880),
            rsa_e
        ),
        "alice_private_key": (88571147275935445315855189892178066473, -56142128029827678601480467106719319320),
        "bob_public_key": (
            (275357915531817449809656626398679480447, 12672337914027124809984313077681157122),
            rsa_e
        ),
        "bob_private_key": (11302207802929474036020719692194629873, 223879062660992201891008896730456233744)
    }

def generate_parameters(dh_bits, rsa_bits):
    """A new neutrosophic prime, generator, secrets and RSA key pairs."""
    P = make_neutro_prime(dh_bits)
    p1, p2 = to_coords(*P)

    def secret():
        return from_coords(
            secrets.randbelow(int(p1) - 3) + 2,
            secrets.randbelow(int(p2) - 3) + 2
        )

    alice_public_key, alice_private_key = rsa_keygen(rsa_bits)
    bob_public_key, bob_private_key = rsa_keygen(rsa_bits)

    return {
        "P": P,
        "G": make_generator(p1, p2),
        "alice_secret": secret(),
        "bob_secret": secret(),
        "alice_public_key": alice_public_key,
        "alice_private_key": alice_private_key,
        "bob_public_key": bob_public_key,
        "bob_private_key": bob_private_key
    }

def run_demo(rsa_bits=256, dh_bits=None):

    if dh_bits is None:
        params = fixed_parameters()
    else:
        params = generate_parameters(dh_bits, rsa_bits)

    P = params["P"]
    G = params["G"]
    alice_secret = params["alice_secret"]
    bob_secret = params["bob_secret"]
    alice_public_key = params["alice_public_key"]
    alice_private_key = params["alice_private_key"]
    bob_public_key = params["bob_public_key"]
    bob_private_key = params["bob_private_key"]

    print("\nDH Parameters")

    print_neutro("P", P)
    print_neutro("G", G)

    print("\nAlice and Bob secrets")

    print_neutro("Alice secret", alice_secret)
    print_neutro("Bob secret", bob_secret)

    print("\nDH Public Values")

    alice_public = dh_public_value(
        G,
        alice_secret,
        P
    )

    bob_public = dh_public_value(
        G,
        bob_secret,
        P
    )

    print_neutro("Alice public value", alice_public)
    print_neutro("Bob public value", bob_public)

    print("\nRSA Keys")

    print_neutro("Alice RSA modulus N", alice_public_key[0])
    print_neutro("Alice RSA public exponent E", alice_public_key[1])

    print_neutro("Bob RSA modulus N", bob_public_key[0])
    print_neutro("Bob RSA public exponent E", bob_public_key[1])

    print("\nAlice signs her public value")

    alice_signature = rsa_sign(
        alice_public,
        alice_private_key,
        alice_public_key
    )

    print_neutro(
        "Alice signature",
        alice_signature
    )

    alice_signature_valid = rsa_verify(
        alice_public,
        alice_signature,
        alice_public_key
    )

    print(
        "Alice signature verified:",
        alice_signature_valid
    )

    if not alice_signature_valid:
        raise ValueError(
            "Alice's DH public value failed authentication."
        )

    print("\nBob signs his public value")

    bob_signature = rsa_sign(
        bob_public,
        bob_private_key,
        bob_public_key
    )

    print_neutro(
        "Bob signature",
        bob_signature
    )

    bob_signature_valid = rsa_verify(
        bob_public,
        bob_signature,
        bob_public_key
    )

    print(
        "Bob signature verified:",
        bob_signature_valid
    )

    if not bob_signature_valid:
        raise ValueError(
            "Bob's DH public value failed authentication."
        )

    print("\nShared Secret")

    alice_shared = dh_shared_secret(bob_public, alice_secret,P)

    bob_shared = dh_shared_secret(alice_public,bob_secret,P)

    print_neutro(
        "Alice shared secret",
        alice_shared
    )

    print_neutro(
        "Bob shared secret",
        bob_shared
    )

    print(
        "Shared secret matches:",
        alice_shared == bob_shared
    )

    print("\nMITM Test")

    eve_public_key, eve_private_key = rsa_keygen(
        rsa_bits
    )

    eve_secret = random_secret()

    eve_fake_public = dh_public_value(
        G,
        eve_secret,
        P
    )

    eve_signature = rsa_sign(
        eve_fake_public,
        eve_private_key,
        eve_public_key
    )

    print_neutro(
        "Eve fake public value",
        eve_fake_public
    )

    print_neutro(
        "Eve signature",
        eve_signature
    )

    fake_check = rsa_verify(
        eve_fake_public,
        eve_signature,
        alice_public_key
    )

    print(
        "Eve's fake value accepted:",
        fake_check
    )

    print("\nDone")

if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Authenticated neutrosophic Diffie-Hellman with RSA signatures"
    )

    parser.add_argument(
        "--dh-bits",
        type=int,
        help="generate new parameters with DH primes of this size instead of the built-in ones"
    )

    parser.add_argument(
        "--rsa-bits",
        type=int,
        default=256,
        help="size of each generated RSA prime (default: 256)"
    )

    args = parser.parse_args()

    if args.dh_bits is not None:
        if args.dh_bits < 8:
            parser.error("--dh-bits must be at least 8")
        # A signed value must be smaller than the signer's modulus
        if 2 * args.rsa_bits - 1 <= args.dh_bits:
            parser.error("--rsa-bits must be more than half of --dh-bits")

    run_demo(rsa_bits=args.rsa_bits, dh_bits=args.dh_bits)

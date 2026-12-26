"""Run the signed key exchange on every file in examples/ and compare the key."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from authenticated_dh import (  # noqa: E402
    dh_public_value, dh_shared_secret, rsa_sign, rsa_verify
)


def load(path):
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or "=" not in line:
            continue
        name, text = (part.strip() for part in line.split("=", 1))
        number = re.fullmatch(r"(\d+) ([+-]) (\d+)I", text)
        if number:
            a, sign, b = number.groups()
            values[name] = (int(a), int(b) if sign == "+" else -int(b))
        else:
            values[name] = text == "True"
    return values


def run_mismatch(v):
    """A tampered exchange: the two keys differ and a foreign signature fails."""
    assert (v["K_ALICE"] == v["K_BOB"]) == v["KEYS_SAME"], "key comparison"

    alice_key = (v["ALICE_RSA_N"], v["RSA_E"])
    bob_key = (v["BOB_RSA_N"], v["RSA_E"])
    value = v["K_ALICE"]
    assert rsa_verify(value, rsa_sign(value, v["ALICE_RSA_D"], alice_key), alice_key)
    assert not rsa_verify(value, rsa_sign(value, v["BOB_RSA_D"], bob_key), alice_key)


def run(v):
    if "K_ALICE" in v:
        return run_mismatch(v)
    P, G = v["DH_MODULUS_P"], v["DH_GENERATOR_G"]
    alice = dh_public_value(G, v["ALICE_DH_SECRET"], P)
    bob = dh_public_value(G, v["BOB_DH_SECRET"], P)

    alice_key = (v["ALICE_RSA_N"], v["RSA_E"])
    bob_key = (v["BOB_RSA_N"], v["RSA_E"])
    assert rsa_verify(alice, rsa_sign(alice, v["ALICE_RSA_D"], alice_key), alice_key)
    assert rsa_verify(bob, rsa_sign(bob, v["BOB_RSA_D"], bob_key), bob_key)

    alice_shared = dh_shared_secret(bob, v["ALICE_DH_SECRET"], P)
    bob_shared = dh_shared_secret(alice, v["BOB_DH_SECRET"], P)
    assert (alice_shared == bob_shared) == v["KEYS_SAME"], "shared secrets"
    assert alice_shared == v["K"], "expected key"


if __name__ == "__main__":
    files = sorted((ROOT / "examples").glob("test-vector-*.txt"))
    for path in files:
        run(load(path))
        print("PASS -", path.name)
    print(f"{len(files)} test vectors passed.")

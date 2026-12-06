"""Sign/verify micro-benchmark through the cryptography package (OpenSSL 4.0.2 bundled). [M] single VM, two runs."""
import time, json, statistics as st
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding, mldsa
msg = b"x" * 1200
def bench(fn, n):
    for _ in range(50): fn()
    t = []
    for _ in range(n):
        a = time.perf_counter_ns(); fn(); t.append((time.perf_counter_ns() - a) / 1000)
    return st.median(t)
res = {}
def add(name, sign, verify, n):
    res[name] = {"sign_us": round(bench(sign, n), 1), "verify_us": round(bench(verify, n), 1)}
k = ec.generate_private_key(ec.SECP256R1()); s = k.sign(msg, ec.ECDSA(hashes.SHA256())); p = k.public_key()
add("ECDSA-P256", lambda: k.sign(msg, ec.ECDSA(hashes.SHA256())), lambda: p.verify(s, msg, ec.ECDSA(hashes.SHA256())), 2000)
for b in (2048, 4096):
    k = rsa.generate_private_key(65537, b); s = k.sign(msg, padding.PKCS1v15(), hashes.SHA256()); p = k.public_key()
    add("RSA-%d" % b, lambda: k.sign(msg, padding.PKCS1v15(), hashes.SHA256()), lambda: p.verify(s, msg, padding.PKCS1v15(), hashes.SHA256()), 300 if b == 4096 else 1000)
for n in ("44", "65", "87"):
    k = getattr(mldsa, "MLDSA%sPrivateKey" % n).generate(); s = k.sign(msg); p = k.public_key()
    add("ML-DSA-" + n, lambda: k.sign(msg), lambda: p.verify(s, msg), 1000)
print(json.dumps(res)); json.dump(res, open("out/bench_sig_%s.json" % __import__("sys").argv[1], "w"), indent=1)

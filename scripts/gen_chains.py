"""Generate synthetic three-certificate chains (root -> intermediate -> leaf) and measure DER sizes. [M]
Chains carry a realistic extension set except Signed Certificate Timestamps (not obtainable offline)."""
import datetime as dt, json, os, sys
from cryptography import x509
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID, AuthorityInformationAccessOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, ec, mldsa
OUT = os.path.join(os.path.dirname(__file__), "..", "out", "chains"); os.makedirs(OUT, exist_ok=True)
NOW = dt.datetime(2026, 12, 5, tzinfo=dt.timezone.utc)
def gen(kind):
    if kind == "ECDSA-P256": return ec.generate_private_key(ec.SECP256R1())
    if kind == "RSA-2048": return rsa.generate_private_key(65537, 2048)
    if kind == "RSA-4096": return rsa.generate_private_key(65537, 4096)
    return getattr(mldsa, "MLDSA%sPrivateKey" % kind[-2:]).generate()
def sign_alg(kind): return None if kind.startswith("ML-DSA") else hashes.SHA256()
def name(cn, o="Example"): return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, o), x509.NameAttribute(NameOID.COMMON_NAME, cn)])
def cert(subj_key, subj_name, iss_key, iss_name, iss_kind, days, role, serial):
    b = (x509.CertificateBuilder().subject_name(subj_name).issuer_name(iss_name).public_key(subj_key.public_key()).serial_number(serial)
         .not_valid_before(NOW).not_valid_after(NOW + dt.timedelta(days=days)))
    b = b.add_extension(x509.SubjectKeyIdentifier.from_public_key(subj_key.public_key()), False)
    if role != "root":
        b = b.add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(iss_key.public_key()), False)
        b = b.add_extension(x509.AuthorityInformationAccess([x509.AccessDescription(AuthorityInformationAccessOID.OCSP, x509.UniformResourceIdentifier("http://ocsp.example.test")),
                            x509.AccessDescription(AuthorityInformationAccessOID.CA_ISSUERS, x509.UniformResourceIdentifier("http://ca.example.test/ca.crt"))]), False)
        b = b.add_extension(x509.CRLDistributionPoints([x509.DistributionPoint([x509.UniformResourceIdentifier("http://crl.example.test/ca.crl")], None, None, None)]), False)
        b = b.add_extension(x509.CertificatePolicies([x509.PolicyInformation(x509.ObjectIdentifier("2.23.140.1.2.1"), None)]), False)
    if role == "leaf":
        b = b.add_extension(x509.BasicConstraints(False, None), True)
        b = b.add_extension(x509.KeyUsage(True, False, False, False, False, False, False, False, False), True)
        b = b.add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH, ExtendedKeyUsageOID.CLIENT_AUTH]), False)
        b = b.add_extension(x509.SubjectAlternativeName([x509.DNSName("example.com"), x509.DNSName("www.example.com")]), False)
    else:
        b = b.add_extension(x509.BasicConstraints(True, 0 if role == "int" else None), True)
        b = b.add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), True)
    return b.sign(iss_key, sign_alg(iss_kind))
def build(name_, kinds, days=(90, 1825, 3650)):
    kl, ki, kr = kinds
    rk, ik, lk = gen(kr), gen(ki), gen(kl)
    rn, inn, ln = name("Example Root", "Example Root CA"), name("Example CA"), name("example.com", "Example Org")
    root = cert(rk, rn, rk, rn, kr, days[2], "root", 1)
    inter = cert(ik, inn, rk, rn, kr, days[1], "int", 2)
    leaf = cert(lk, ln, ik, inn, ki, days[0], "leaf", 3)
    d = os.path.join(OUT, name_); os.makedirs(d, exist_ok=True)
    for n, c in (("leaf", leaf), ("int", inter), ("root", root)):
        open(os.path.join(d, n + ".pem"), "wb").write(c.public_bytes(serialization.Encoding.PEM))
    if not kl.startswith("ML-DSA"):
        for n, k in (("leaf", lk), ("int", ik)):
            open(os.path.join(d, n + ".key"), "wb").write(k.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    sz = [len(c.public_bytes(serialization.Encoding.DER)) for c in (leaf, inter, root)]
    return {"leaf": sz[0], "int": sz[1], "root": sz[2], "wire2": sz[0] + sz[1], "chain3": sum(sz), "kinds": list(kinds)}
CHAINS = {"ECDSA-P256": ("ECDSA-P256",) * 3, "RSA-2048": ("RSA-2048",) * 3, "RSA-4096": ("RSA-4096",) * 3,
          "mixed (ECDSA / RSA-2048 / RSA-4096)": ("ECDSA-P256", "RSA-2048", "RSA-4096"),
          "ML-DSA-44": ("ML-DSA-44",) * 3, "ML-DSA-65": ("ML-DSA-65",) * 3, "ML-DSA-87": ("ML-DSA-87",) * 3}
if __name__ == "__main__":
    res = {}
    for n, k in CHAINS.items():
        res[n] = build(n.split(" ")[0] if n.startswith("mixed") is False else "mixed", k); print(n, res[n])
    json.dump(res, open(os.path.join(os.path.dirname(OUT), "chain_sizes.json"), "w"), indent=1)

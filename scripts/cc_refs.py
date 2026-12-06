import sys; sys.path.insert(0,"/home/claude/qg")
from cc_base import REFS
import qg_refs, qg_base
for k in ["fips203","fips204","ir8547","mosca","rfc8446","rfc9000","rfc10024","hybriddesign","cloudflare","sikeridis","efron"]:
    REFS[k]=qg_base.REFS[k]
N={
"partI":("Baladi, S. <i>QuantGuard: Securing Networks via Post-Quantum Hybrid Cryptography and Crypto-Agile Architectures</i>, Part I, v0.1.0. 2026. doi:10.5281/zenodo.24766430.","S"),
"partII":("Baladi, S. <i>Post-Quantum Transition in TLS 1.3 and QUIC: A Measurement-Driven Performance Analysis</i>, QuantGuard Part II, v0.1.0. 2026. doi:10.5281/zenodo.24807085.","S"),
"fips205":("NIST. <i>FIPS 205: Stateless Hash-Based Digital Signature Standard (SLH-DSA)</i>. 2024. doi:10.6028/NIST.FIPS.205.","R"),
"rfc5280":("Cooper, D., Santesson, S., Farrell, S., Boeyen, S., Housley, R., Polk, W. <i>Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile</i>. RFC 5280, IETF, 2008.","R"),
"rfc6962":("Laurie, B., Langley, A., Kasper, E. <i>Certificate Transparency</i>. RFC 6962, IETF, 2013.","R"),
"rfc9162":("Laurie, B., Messeri, E., Stradling, R. <i>Certificate Transparency Version 2.0</i>. RFC 9162, IETF, 2021.","R"),
"tranco":("Le Pochat, V., Van Goethem, T., Tajalizadehkhoob, S., Korczyński, M., Joosen, W. Tranco: a research-oriented top sites ranking hardened against manipulation. <i>NDSS 2019</i>. tranco-list.eu.","R"),
"durumeric":("Durumeric, Z., Kasten, J., Bailey, M., Halderman, J. A. Analysis of the HTTPS certificate ecosystem. <i>ACM Internet Measurement Conference (IMC)</i>, 2013.","R"),
"letsencrypt":("Internet Security Research Group. Why ninety-day lifetimes for certificates? letsencrypt.org/2015/11/09/why-90-days.html, 2015.","R"),
"cabf":("CA/Browser Forum. <i>Baseline Requirements for the Issuance and Management of Publicly-Trusted TLS Server Certificates</i>, and ballot SC-081v3 (reduction of maximum TLS certificate validity to 200, 100 and 47 days). cabforum.org. The page read in this session states the endpoints (398 and 47 days); the intermediate steps and dates are used as recalled.","B"),
"gidney25":("Gidney, C. How to factor 2048 bit RSA integers with less than a million noisy qubits. arXiv:2505.15917, 2025. Record located by search; content not re-read.","B"),
"gidney19":("Gidney, C., Ekerå, M. How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits. <i>Quantum</i> 5, 433, 2021 (arXiv:1905.09749). Record located by search.","B"),
"mtc":("Benjamin, D., et al. <i>Merkle Tree Certificates</i>. IETF Internet-Draft draft-ietf-plants-merkle-tree-certs (PLANTS working group), work in progress; revision 07 listed in October 2026. Listing located by search; text not re-read.","B"),
"cfmtc":("Cloudflare. Blog post on Merkle Tree Certificates and the Chrome experiment, 2026-09-29. Statements used: handshake of under 1 kB; early-2027 target for a quantum-resistant root store. Read in an earlier part of this session; not re-fetched.","B"),
"nawrocki":("Nawrocki, M., Fotouhi Tehrani, P., Hiesgen, R., Mücke, J., Schmidt, T. C., Wählisch, M. On the interplay between TLS certificates and QUIC performance. <i>ACM CoNEXT 2022</i>. arXiv:2211.02421.","B"),
"pycrypto":("Python Cryptographic Authority. <i>cryptography</i> library, version 50.0.1 (documentation: cryptography.io). Version as installed in this work; ML-DSA support as observed by running it.","B"),
"openssl":("OpenSSL Project. <i>OpenSSL</i>, version 4.0.2 (bundled by the cryptography wheel) and 3.0.13 (system). <i>s_client(1)</i>, <i>s_server(1)</i>. openssl.org.","B"),
"cwe":("Nakamoto, S. is not cited. (placeholder removed)","R"),
}
del N["cwe"]
REFS.update(N)

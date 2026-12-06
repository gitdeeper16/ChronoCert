from cc_base import *
import json
MC = json.load(open("/home/claude/cc/out/mc.json")); CS = json.load(open("/home/claude/cc/out/chain_sizes.json"))
B1 = json.load(open("/home/claude/cc/out/bench_sig_r1.json")); B2 = json.load(open("/home/claude/cc/out/bench_sig_r2.json"))
SEC = {"financial": (10, 3), "healthcare": (25, 4), "government": (25, 5), "e-commerce": (5, 2), "infrastructure": (15, 6), "education": (10, 3)}
def cm(x): return format(int(round(x)), ",")

def mosca():
    H1("4. Corrected Mosca Formulation")
    H2("4.1 Definitions")
    P("Let X be the years needed to migrate, Z the years until a CRQC exists, Y<sub>data</sub> the years the transported data must stay confidential, and t<sub>weak</sub> the longest lifetime, in years, among the certificates considered in the chain (Section 5.1). Define the margin of a quantity L as")
    EQ("m(L) = Z − (L + X)", 1)
    P("with L = t<sub>weak</sub> on the identity axis and L = Y<sub>data</sub> on the HNDL axis. The axis is <b>exposed</b> when m &lt; 0, that is when {E:2} holds:")
    EQ("Identity: t<sub>weak</sub> + X &gt; Z        HNDL: Y<sub>data</sub> + X &gt; Z", 2)
    P("The two inequalities share X and Z and differ only in the lifetime term. Equality (m = 0) is treated as not exposed: the migration finishes exactly when the threat arrives. Part I wrote the same condition as M = X + Y − Z with M &gt; 0 exposed, so m = −M; the new convention puts the safe side on the positive side of every axis in this paper. A margin is a distance in years from the boundary, which makes sectors and chains comparable without a second scale.")
    BOX("Why one axis is not enough", "A certificate lifetime is a few years at most, while Y<sub>data</sub> for health, government or identity records is often decades. Using t<sub>weak</sub> alone makes almost every deployment look safe at Z = 8 and X ≥ 2, because t<sub>weak</sub> + X &lt; 8 for any 90-day leaf. The HNDL axis is the binding one for long-lived data, and it is independent of the certificate. The identity axis can still bind when a chain contains a long-lived intermediate, which the leaf hides.")
    H2("4.2 Worked example: a hospital")
    TBL("hosp", "Hospital worked example with X = 4 y and Z = 8 y [A]. The 90-day leaf is 90/365 = 0.25 y.", ["Axis", "Life term L", "L + X", "Compare with Z = 8", "Margin m", "Verdict"], [
        ["Identity (leaf only)", "0.25 y (90 d)", "4.25", "4.25 &lt; 8", "+3.75", "Safe"],
        ["HNDL", "Y<sub>data</sub> = 25 y", "29", "29 &gt; 8", "−21", "Exposed"]], [0.2, 0.17, 0.1, 0.19, 0.12, 0.22])
    FIG("f1", "c01_mosca", "Corrected Mosca inequality on two axes for the hospital example [A]. Each bar is X followed by the lifetime that must stay safe; the dashed line is Z = 8. The identity-axis endpoint is at 4.25 and the HNDL endpoint at 29.", 0.97)
    P("The identity axis passes with a margin of 3.75 y and the HNDL axis fails by 21 y. A report that gave only the first number would label the hospital safe. This is the case that motivates RQ1. The numbers follow from the definition and the stated inputs; they are not an observation of any hospital.")
    H2("4.3 Properties")
    BL(["<b>Monotone in Z.</b> Raising Z can only turn an exposed axis safe, never the reverse. The count of exposed sectors in Section 5 is therefore a non-increasing function of Z.",
        "<b>Thresholds.</b> For given X and Z the identity axis is exposed when t<sub>weak</sub> &gt; Z − X and the HNDL axis when Y<sub>data</sub> &gt; Z − X. The sector-specific threshold Z − X is the quantity drawn as the boundary in {F:f5}.",
        "<b>Mitigation.</b> A hybrid KEM removes the HNDL exposure for the traffic that uses it, because the recorded key exchange then also depends on ML-KEM. The inequality is unchanged; what changes is whether the premise (classical key exchange) holds.",
        "<b>Boundary.</b> Because equality is not exposed, a 5-year chain with X = 3 and Z = 8 sits exactly on the boundary and is labelled safe. Such cases are reported as boundary in the tool output so they are not read as comfortable."])

def chainmodel():
    H1("5. Chain Bottleneck and Sector Risk Model")
    H2("5.1 Weakest link")
    P("Let C be the set of certificates considered. The identity-axis lifetime is")
    EQ("t<sub>weak</sub> = max over c in C of T(c)", 3)
    P("where T(c) is the validity period of c. Compromising any signing key in the chain lets an attacker issue certificates that chain up to a trusted root, so the exposure window is set by the longest-lived certificate whose key the attacker needs, and the maximum is the conservative choice. By default C is the set of certificates the server transmits (leaf and intermediates), because those are what a scan can observe and what contribute wire bytes. A trust-anchor root is not transmitted in a normal TLS handshake; it is reported separately, and the option <font name='DVM'>--include-root</font> adds it to C. With the root included the maximum is usually the root, and exposure then reflects the trust anchor, which relying parties replace on a different schedule from servers.")
    FIG("f2", "c02_chain", "Weakest link in a chain of leaf (90 d), intermediate (5 y) and root (10 y) [A]. The default rule takes the maximum over transmitted certificates, which is the intermediate; with the root included it is the root.", 0.9)
    P("The leaf-only reading and the chain reading can disagree. In the local scan of Section 7.3, a chain of a 90-day ECDSA-P256 leaf and a 5-year RSA-2048 intermediate under X = 4 and Z = 8 gives identity margins of +3.75 (leaf only) and −1.00 (chain) for the healthcare profile, and the leaf-only risk label hides the identity exposure. We call a deployment <i>single-axis false-safe</i> when a leaf-only reading yields a strictly safer label than the chain reading.")
    H2("5.2 Sector profiles")
    P("Sector profiles supply Y<sub>data</sub> and X. They are the author's assumptions for illustration, based on the typical retention horizon of the data a sector handles and the typical migration effort; they are not measured and no source was used to fix them [TBD-3]. Z = 8 is the baseline horizon, the sweep covers 5–15 y and the central band is [7, 9]. All three are also assumptions.")
    rows = []
    for n, (y, x) in SEC.items():
        rows.append([n, str(y), str(x), str(y + x), "%+d" % (8 - (y + x)), "Exposed" if y + x > 8 else "Safe"])
    TBL("sector", "Sector profiles and HNDL margin at Z = 8 [I]. Y<sub>data</sub> and X are assumptions; the margin is Z − (Y<sub>data</sub> + X).", ["Sector", "Y<sub>data</sub> (y)", "X (y)", "Y<sub>data</sub> + X", "Margin at Z = 8", "HNDL axis"], rows, [0.24, 0.13, 0.1, 0.17, 0.19, 0.17], hl=[1, 2])
    P("Five of the six sectors are HNDL-exposed at Z = 8; e-commerce has a margin of +1 and is safe. The supplied planning figure stated four of six. That count is not reproducible from these parameters at any Z in the sweep (Appendix C). Financial and education coincide because both have Y<sub>data</sub> = 10 and X = 3.")
    FIG("f3", "c03_sector", "Y<sub>data</sub> + X by sector against Z = 8 [I]. The right-hand list is the margin Z − (Y<sub>data</sub> + X). Sector values are assumptions.", 0.97)
    H2("5.3 Risk classes and the risk matrix")
    P("Combining the two axes gives four classes: <i>safe</i> (neither exposed), <i>identity only</i>, <i>HNDL only</i> and <i>both</i>. In the plane of excesses x = t<sub>weak</sub> + X − Z and y = Y<sub>data</sub> + X − Z the classes are the four quadrants, and every sector has the same boundaries x = 0 and y = 0 because X is subtracted from both axes. Plotting a sector with its leaf lifetime (0.25 y) and with a 5-year weakest link shows how the horizontal position moves while the vertical position, set by Y<sub>data</sub>, does not.")
    FIG("f5", "c05_risk", "Risk matrix in excess form [A, I]. Open circles use the leaf lifetime (0.25 y), filled circles the 5-year weakest link. Financial and education coincide (Y<sub>data</sub> = 10, X = 3) and lie on the boundary x = 0 with the 5-year chain.", 0.97)
    P("With the 5-year weakest link, healthcare, government and infrastructure move from <i>HNDL only</i> to <i>both</i> (their X is 4, 5 and 6, so 5 + X &gt; 8). Financial and education land exactly on x = 0 and remain safe on the identity axis by the equality rule. If the weakest link is the 10-year root, they too become exposed on the identity axis. The lesson of the figure is that the weakest-link choice changes labels for several sectors, while the HNDL position never moves.")
    H2("5.4 Migration priority")
    P("A migration plan needs an order. ChronoCert ranks sectors by the HNDL margin, most negative first, and shows the chain margin as a second coordinate. Ties are broken by the chain margin and then by name; the order within a tie is therefore a convention and not a finding. The ranking follows the assumed X and Y<sub>data</sub> and should be recomputed with an organisation's own values.")
    FIG("f10", "c10_priority", "Migration priority [A, I]: data-axis margin against chain margin (5-year weakest link). Government, healthcare and infrastructure are the most negative; financial and education tie at −5.", 0.97)

def wire():
    H1("6. Wire-Size Inflation and Transport Impact")
    H2("6.1 Two size conventions")
    P("Two sizes are in use and must not be mixed. The <b>pk+sig convention</b> sums the public key and the signature of each certificate using FIPS 204 sizes: 3,732 B per ML-DSA-44 certificate, 5,261 B for ML-DSA-65 and 7,219 B for ML-DSA-87 [[fips204]]. The <b>measured DER size</b> is the length of the encoded certificate, which adds names, validity, extension and algorithm identifiers. For a three-certificate ML-DSA-65 chain the convention gives 15,783 B and the measured size is 17,051 B, 8.0% more. The measured size is the one that goes on the wire.")
    H2("6.2 Measured chains [M]")
    P("The generator builds a leaf, an intermediate and a root for each algorithm with the <i>cryptography</i> library [[pycrypto, openssl]]. The chains are synthetic: realistic subject names, basic constraints, key usage and subject alternative name on the leaf, no embedded Certificate Transparency timestamps and no OCSP or CA-issuer URLs. Real chains are larger, so every size below is a lower bound for deployments. The leaf lifetime is 90 d, the intermediate 1,825 d and the root 3,650 d. The mixed chain pairs an ECDSA-P256 leaf, an RSA-2048 intermediate and an RSA-4096 root.")
    order = ["ECDSA-P256", "RSA-2048", "RSA-4096", "mixed (ECDSA / RSA-2048 / RSA-4096)", "ML-DSA-44", "ML-DSA-65", "ML-DSA-87"]
    rows = []
    for k in order:
        d = CS[k]; rows.append([k.replace(" (ECDSA / RSA-2048 / RSA-4096)", ""), cm(d["leaf"]), cm(d["int"]), cm(d["root"]), cm(d["wire2"]), cm(d["chain3"])])
    TBL("chain", "Measured DER sizes in bytes of synthetic chains [M]. \"Sent\" is leaf plus intermediate, which is what a server normally transmits; \"three\" adds the root.", ["Chain", "Leaf", "Intermediate", "Root", "Sent (2)", "Three (3)"], rows, [0.3, 0.12, 0.15, 0.12, 0.15, 0.16], hl=[5])
    base = CS["ML-DSA-65"]["chain3"]
    infl = lambda k: 100 * (base / CS[k]["chain3"] - 1)
    P("Against the three-certificate ECDSA-P256 chain, ML-DSA-65 inflates the bytes by %+d%%; against RSA-2048 by %+d%%; against RSA-4096 by %+d%%; against the mixed chain by %+d%%. For the two certificates actually sent the inflation against ECDSA-P256 is %+d%% (11,519 B against 1,270 B). The percentages depend on the baseline, so each is reported with its baseline; Appendix C explains why the figures supplied with the task, which used inconsistent baselines, are not reused." % (round(infl("ECDSA-P256")), round(infl("RSA-2048")), round(infl("RSA-4096")), round(infl("mixed (ECDSA / RSA-2048 / RSA-4096)")), round(100 * (CS["ML-DSA-65"]["wire2"] / CS["ECDSA-P256"]["wire2"] - 1))))
    FIG("f4", "c04_wire", "Measured chain sizes and ML-DSA-65 inflation against four classical baselines [M]. Lighter bars are the two certificates a server sends, darker bars include the root.", 0.97)
    H2("6.3 Position against transport limits")
    P("Certificate bytes are only part of what a server sends: the ServerHello, the key share (1,120 B for X25519MLKEM768 in QuantGuard Part II) and the CertificateVerify signature also count against the same limits, so the comparison below is optimistic for the larger chains [[partII]]. The limits are 1,200 B (QUIC minimum Initial datagram), 1,500 B (Ethernet MTU), 3,600 B and 7,200 B (QUIC pre-validation budgets for one and two Initial datagrams, from Part II) and 14,480 B (TCP IW10) [[rfc9000, partI, partII]].")
    rows = []
    for k in order:
        w = CS[k]["wire2"]
        rows.append([k.replace(" (ECDSA / RSA-2048 / RSA-4096)", ""), cm(w), "Yes" if w > 1500 else "No", "Yes" if w > 3600 else "No", "Yes" if w > 7200 else "No", "Yes" if w > 14480 else "No"])
    TBL("limits", "Does the pair of certificates a server sends exceed each limit? [M, C]. Certificate bytes only; other handshake bytes make every answer harder to satisfy.", ["Chain", "Sent (B)", "&gt; 1,500 MTU", "&gt; 3,600 QUIC", "&gt; 7,200 QUIC", "&gt; 14,480 IW10"], rows, [0.28, 0.12, 0.15, 0.15, 0.15, 0.15], hl=[4, 5, 6])
    FIG("f11", "c11_budget", "Certificate bytes sent by the server against transport limits [M, C]. Every ML-DSA chain exceeds the 7,200 B QUIC budget; only ML-DSA-87 exceeds IW10.", 0.97)
    P("Three readings follow. First, all classical chains stay under 3,600 B, but RSA-4096 at 3,085 B leaves little room once the rest of the handshake is added. Second, every ML-DSA chain exceeds the 7,200 B QUIC budget, so over QUIC the server must wait for address validation before it can finish the flight, which costs one round trip by the Part II model. Third, ML-DSA-44 and ML-DSA-65 fit the TCP initial window (8,461 B and 11,519 B) but ML-DSA-87 (15,435 B) does not; with the other handshake bytes added the margin for ML-DSA-65 is thin. These statements compare bytes with limits and do not measure latency.")
    H2("6.4 Signature cost [M]")
    P("The micro-benchmark times sign and verify calls through the <i>cryptography</i> library on this machine, in two separate runs. It measures one operation, not a handshake, and absolute values drifted between runs by tens of percent, so only the order of magnitude and the rank are reported.")
    rows = []
    for k in ("ECDSA-P256", "RSA-2048", "RSA-4096", "ML-DSA-44", "ML-DSA-65", "ML-DSA-87"):
        rows.append([k, "%.1f / %.1f" % (B1[k]["sign_us"], B2[k]["sign_us"]), "%.1f / %.1f" % (B1[k]["verify_us"], B2[k]["verify_us"])])
    TBL("bench", "Signature timing in µs per operation, run 1 / run 2 [M]. One virtual machine, library-level calls, no TLS handshake.", ["Algorithm", "Sign (µs)", "Verify (µs)"], rows, [0.4, 0.3, 0.3])
    P("ML-DSA verification is 107–266 µs and signing 322–835 µs in these runs, in the range of RSA-2048 signing (251–337 µs) and well below RSA-4096 signing (1,461–1,881 µs). On this machine computation is not the main cost of a post-quantum chain; the bytes are. This agrees in direction with the byte-based analysis of Section 6.3 and does not replace a handshake measurement.")

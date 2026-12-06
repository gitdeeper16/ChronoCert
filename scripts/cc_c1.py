from cc_base import *
import json
MC = json.load(open("/home/claude/cc/out/mc.json")); CS = json.load(open("/home/claude/cc/out/chain_sizes.json"))
def cm(x): return format(int(round(x)), ",")

def cover():
    st = S("t", fontName="DV-B", fontSize=17, leading=22, alignment=TA_CENTER, textColor=NAVY, spaceAfter=8)
    c = S("c", alignment=TA_CENTER, fontSize=9, leading=13, spaceAfter=2)
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("ChronoCert: Decoupling Certificate Lifetime and Data Shelf-Life for Quantum Risk Assessment and PQC Migration Planning in TLS Chains", st))
    story.append(Paragraph("A two-axis reformulation of Mosca's inequality, a weakest-link chain model, and measured wire-size inflation under ML-DSA", S("sub", alignment=TA_CENTER, fontSize=10, textColor=GREY, spaceAfter=10)))
    story.append(Table([[""]], colWidths=[40 * mm], rowHeights=[1], hAlign="CENTER", style=[("LINEABOVE", (0, 0), (-1, 0), 1.4, NAVY)]))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>Samir Baladi</b>", S("a", alignment=TA_CENTER, fontSize=11, spaceAfter=2)))
    story.append(Paragraph("Principal Investigator &amp; Author", c))
    story.append(Paragraph("Ronin Institute / Rite of Renaissance", c))
    story.append(Paragraph("ORCID: 0009-0003-8903-0029 · gitdeeper@gmail.com", c))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Research area: post-quantum cryptography migration / PKI / TLS risk assessment", c))
    story.append(Paragraph("Project: ChronoCert (Layer 0 of QuantGuard) · DOI: %s" % DOI, c))
    story.append(Paragraph("Companion papers: QuantGuard Part I (doi:10.5281/zenodo.24766430), Part II (doi:10.5281/zenodo.24807085)", c))
    story.append(Paragraph("Version 0.1.0 (working draft) · December 2026", c))
    story.append(Spacer(1, 8))
    bx = Table([[Paragraph("<i><b>Status and scope.</b> Every table, figure and headline result carries one of four labels: <b>[M]</b> measured by code run for this paper, <b>[A]</b> analytical (a stated formula applied to stated inputs), <b>[I]</b> illustrative (Monte Carlo or assumption-based; not data about any real organisation), <b>[C]</b> cited from a standard or source. <b>The Tranco and Certificate Transparency scan described in Section 8 was not run</b>: the workspace had no outbound access to those data sources. The paper therefore reports no measurement of any real website, and its sector parameters are assumptions. ChronoCert reads certificate metadata only; it is not a general PKI scanner and does not measure latency.</i>", S("st", fontSize=8.2, leading=12))]],
               colWidths=[FW], style=[("BOX", (0, 0), (-1, -1), 0.6, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)])
    story.append(bx); story.append(Spacer(1, 8))
    story.append(Paragraph("<b>Abstract</b>", S("ab", alignment=TA_CENTER, fontSize=10.5, spaceAfter=4)))
    ab = ("Mosca's inequality asks whether data that must stay confidential for Y years, migrated in X years, outlives a quantum threat expected in Z years. Applied to TLS certificates it is often reduced to one number, the certificate lifetime, and a short-lived certificate is read as safe. "
          "<b>[A]</b> This paper separates two axes. On the identity axis a chain is exposed when t<sub>weak</sub> + X &gt; Z, where t<sub>weak</sub> is the longest lifetime among the certificates considered. On the harvest-now-decrypt-later (HNDL) axis the traffic is exposed when Y<sub>data</sub> + X &gt; Z, whatever the certificate lifetime. "
          "A 90-day hospital leaf certificate (0.25 y) passes the identity axis (4.25 &lt; 8) while its 25-year patient data fails the HNDL axis (29 &gt; 8). "
          "<b>RQ1</b> asks whether lifetime-only reasoning misclassifies exposure; <b>RQ2</b> how much a post-quantum chain inflates the bytes a server sends and which transport limits it crosses; <b>RQ3</b> how stable the classification is under the horizon Z and under sampling. "
          "<b>[M]</b> We built a 44-test reference implementation and measured real DER sizes of synthetic chains: an ML-DSA-65 chain of three certificates is 17,051 B against 1,677 B for ECDSA-P256 (+917%), 2,864 B for RSA-2048 (+495%) and 4,400 B for RSA-4096 (+288%); the leaf and intermediate that a server sends total 11,519 B, which exceeds the 7,200 B QUIC pre-validation budget used in QuantGuard Part II but not the 14,480 B TCP initial window. "
          "<b>[A, I]</b> With assumed sector profiles and Z = 8, five of six sectors are HNDL-exposed; the count is 6, 5 and 3 for Z ≤ 6, 7–12 and ≥ 13, and stays at 5 across the band Z ∈ [7, 9]. "
          "An illustrative Monte Carlo (10 seeds × 10,000 organisations per sector, 4,000 bootstrap resamples, seed 20261205) shows that only the e-commerce sector is sensitive to Z in the band, and that a 95% interval narrower than 2 percentage points needs about 9,604 organisations per sector. "
          "A locally served test chain shows the single-axis failure: a leaf-only reading and the chain reading disagree on the identity axis. "
          "The protocol for a Tranco Top-10,000 scan is specified but not executed.")
    story.append(Paragraph(ab, S("abt", fontSize=8.3, leading=12)))
    story.append(Paragraph("<b>Keywords:</b> <i>Mosca inequality; harvest now decrypt later; X.509 certificate lifetime; TLS chain; ML-DSA; PQC migration planning.</i>", S("kw", fontSize=8.5, leading=12.2, spaceBefore=4)))
    story.append(NextPageTemplate("body")); story.append(PageBreak())

def toc(order):
    story.append(Paragraph("<b>Table of Contents</b>", S("tc", fontName="DV-B", fontSize=13, spaceAfter=6, alignment=TA_LEFT)))
    rows = [[Paragraph(sub(t), sCell), Paragraph(str(PAGES.get(t, "–")), S("pn", fontSize=7.9, leading=10.6, alignment=TA_CENTER, spaceAfter=0))] for t in order]
    story.append(Table(rows, colWidths=[FW - 16 * mm, 16 * mm], style=[("GRID", (0, 0), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 5), ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4)]))
    story.append(Spacer(1, 8))
    BOX("Evidence labels and conventions", ["<b>[M] measured</b>: produced by running the code in the artifact archive. <b>[A] analytical</b>: a stated formula on stated inputs. <b>[I] illustrative</b>: depends on assumptions or a Monte Carlo prior; not data about real organisations. <b>[C] cited</b>: taken from a standard or source in the reference list. <b>[TBD]</b>: specified but not performed.",
        "<b>Sign convention.</b> The margin is m = Z − (life + X). A negative margin means exposed; zero (equality) is not exposed. QuantGuard Part I used M = X + Y − Z, so m = −M."], fc=OT, ec=OCH)
    TBL("rq", "Research questions and where each is answered.", ["ID", "Question", "Answered in", "Basis"], [
        ["RQ1", "Does lifetime-only reasoning misclassify quantum exposure of TLS deployments?", "Sections 4, 5; {T:hosp}, {T:sector}", "[A] definition; sector values [I]"],
        ["RQ2", "How much does a post-quantum chain inflate the bytes a server sends, and which transport limits does it cross?", "Section 6; {T:chain}, {T:limits}", "[M] real DER sizes; limits [C]"],
        ["RQ3", "How stable is the classification under the horizon Z and under sampling?", "Section 8; {T:mc}, {T:ci}", "[I] Monte Carlo; [A] sample size"]], [0.07, 0.5, 0.22, 0.21])

def intro():
    H1("1. Introduction")
    P("A TLS server proves its identity with a chain of X.509 certificates [[rfc5280]] and agrees a session key with a key-exchange group. Quantum computers that run Shor's algorithm at scale would break the signatures that protect the first and the key exchange that protects the second [[gidney19, gidney25]]. The two failures have different time structures. A forged signature is useful only while the forged certificate is accepted, so what matters is how long a certificate remains valid. Recorded ciphertext is useful for as long as its plaintext keeps its value, so what matters is the shelf-life of the data, a property of the data and not of any certificate.")
    P("Mosca's rule of thumb [[mosca]] states the timing condition: if the migration time X plus the required protection period exceeds the time Z until a cryptographically relevant quantum computer (CRQC), the organisation is already late. Planning tools often apply it with one input, the certificate lifetime, because lifetime is the value a scanner can read from a certificate. That input answers the identity question and does not answer the HNDL question. ChronoCert keeps the two questions apart.")
    H2("1.1 Contributions")
    NL(["<b>[A]</b> A two-axis formulation (Section 4): identity exposure t<sub>weak</sub> + X &gt; Z and HNDL exposure Y<sub>data</sub> + X &gt; Z, with one sign convention and an explicit treatment of the equality case.",
        "<b>[A]</b> A weakest-link rule for chains and a sector risk model (Section 5), including the observation that a leaf-only reading can mislabel a chain.",
        "<b>[M]</b> Measured DER sizes of synthetic classical and ML-DSA chains and their position against MTU, QUIC and TCP initial-window limits (Section 6).",
        "<b>[M]</b> A reference implementation of 44 passing tests, local end-to-end scans of a test server, and a signature micro-benchmark (Section 7).",
        "<b>[I, A]</b> A Monte Carlo with bootstrap intervals, seed stability and a sample-size requirement (Section 8), and a reconciliation of the planning figures supplied with the task (Appendix C)."])
    H2("1.2 What this paper does not claim")
    BL(["It does not report a scan of the Tranco Top 10,000 or of Certificate Transparency logs. The scan is a protocol (Section 8.1) and is marked [TBD].",
        "Sector parameters (Y<sub>data</sub>, X) and the horizon Z are assumptions, not findings. Results that depend on them carry [I] or [A].",
        "It does not measure handshake latency. Sizes are compared with limits; no time is measured over a network.",
        "It does not present ChronoCert as a general PKI scanner. It reads the certificates a server presents and nothing else: no key-exchange probe, no revocation status, no CT lookup.",
        "It does not claim that an exposure label predicts an attack. The labels say where a stated inequality fails under stated inputs."])
    H2("1.3 Paper structure")
    P("Section 2 gives the background and the gaps in current practice. Section 3 fixes the threat model. Section 4 states the corrected inequality and a worked example. Section 5 gives the chain and sector models. Section 6 measures wire-size inflation. Section 7 describes the implementation. Section 8 gives the method and the illustrative sensitivity analysis. Section 9 covers integration with QuantGuard, limitations and the conclusion. Appendices hold reproducibility details, the reference verification status, the reconciliation with the supplied planning figures, figure provenance and open items.")

def background():
    H1("2. Background")
    H2("2.1 Post-quantum standards")
    P("NIST has standardised ML-KEM for key establishment [[fips203]], ML-DSA for lattice-based signatures [[fips204]] and SLH-DSA for hash-based signatures [[fips205]]. NIST IR 8547 (final, October 2026) sets the transition timeline: the quantum-vulnerable public-key algorithms (RSA, ECDSA, EdDSA, finite-field and elliptic-curve Diffie–Hellman) are deprecated after 2030 and disallowed after 2035 [[ir8547]]. ML-DSA signatures and keys are large: for parameter set 65 the public key is 1,952 B and the signature 3,309 B [[fips204]], against 32 B and 64 B for Ed25519. The consequence for chains is the subject of Section 6.")
    H2("2.2 TLS 1.3, hybrid key exchange and QUIC")
    P("TLS 1.3 [[rfc8446]] separates the key exchange from authentication. Browsers and large operators have deployed hybrid key exchange X25519MLKEM768 [[rfc10024, hybriddesign, cloudflare]], which addresses the HNDL axis for traffic that uses it. Authentication still uses classical certificate signatures; post-quantum certificate chains were not in public use in the sources read for QuantGuard Part II [[cloudflare, partII]]. QUIC [[rfc9000]] limits what a server may send before it has validated the client's address to three times the bytes received. QuantGuard Part II derived the resulting byte budgets (3,600 B classical, 7,200 B hybrid), which are reused here as [C] inputs [[partII]]. Prior work has related certificate size to QUIC performance [[nawrocki]] and measured post-quantum authentication in TLS 1.3 [[sikeridis]].")
    H2("2.3 Certificate lifetimes and certificate-authority practice")
    P("The CA/Browser Forum has reduced the maximum validity of publicly trusted TLS server certificates from 398 days to 200 days (from 15 March 2026), 100 days (2027) and 47 days (2029) under ballot SC-081v3 [[cabf]]. Let's Encrypt has issued 90-day certificates since its start [[letsencrypt]]. Intermediate CA certificates commonly last years and roots a decade or more; the 5-year and 10-year values used in this paper are typical values chosen for illustration, not measurements. A leaf lifetime of 47 days is 0.13 y, so for leaves the identity axis becomes less binding over time while the HNDL axis is unaffected.")
    P("Merkle Tree Certificates (MTC) are a proposal that replaces per-connection certificate chains by inclusion proofs relative to periodically published landmarks, with a handshake that Cloudflare reports as under 1 kB; Chrome is running an experiment and an early-2027 target for a quantum-resistant root store has been stated [[mtc, cfmtc]]. If MTC deploys, the wire-size findings of Section 6 apply to the chain-based path that remains and to the transition period, and no further.")
    TBL("std", "Standards and policy facts used as inputs.", ["Item", "Fact used", "Label"], [
        ["ML-DSA-44/65/87 sizes", "pk 1,312 / 1,952 / 2,592 B; signature 2,420 / 3,309 / 4,627 B [[fips204]]", "[C]"],
        ["NIST IR 8547", "Quantum-vulnerable public-key algorithms deprecated after 2030, disallowed after 2035 [[ir8547]]", "[C]"],
        ["CA/B maximum leaf validity", "398 d, then 200 d (2026), 100 d (2027), 47 d (2029) [[cabf]]; intermediate steps recalled", "[C]"],
        ["QUIC pre-validation limit", "3× bytes received; budgets 3,600 B and 7,200 B from QuantGuard Part II [[rfc9000, partII]]", "[C]"],
        ["TCP initial window", "IW10 = 10 × 1,448 B = 14,480 B [[partI]]", "[C]"],
        ["Merkle Tree Certificates", "Handshake under 1 kB; Chrome experiment [[mtc, cfmtc]]", "[C]"]], [0.25, 0.63, 0.12])
    H2("2.4 Gaps in current practice")
    P("The following is the author's characterisation of common practice, not a feature comparison of named tools. (i) Inventory approaches such as CBOM list algorithms and where they are used, but a list does not say how long the protected data must stay confidential. (ii) Measurement studies and scanners that read certificates report algorithm, key size and expiry [[durumeric]]; read alone, expiry invites the single-axis reading discussed above. (iii) Chain-level behaviour is easy to miss when only the leaf is inspected, although the longest-lived certificate in the chain sets the identity-axis exposure. (iv) Transport impact of post-quantum chains is usually discussed separately from migration planning. ChronoCert addresses these four points in one small tool and states what it does not observe.")

def model():
    H1("3. Threat Model")
    P("Two adversaries are considered. The <b>passive recorder</b> stores ciphertext now and decrypts it when a CRQC exists. It threatens the confidentiality of traffic whose session key was established with a quantum-vulnerable key exchange. The <b>future forger</b> uses a CRQC to recover a signing key and forge signatures. It threatens identity: impersonating a server whose certificate chain is still accepted. Both adversaries are assumed to gain capability at time Z, which is an uncertain input, not a prediction.")
    BL(["<b>In scope:</b> exposure classification from certificate lifetimes, sector assumptions and the horizon Z; the byte cost of chains.",
        "<b>Out of scope:</b> key-exchange observation (hybrid KEM deployment is assumed unknown to the scanner), revocation, CT monitoring, downgrade attacks, and implementation vulnerabilities.",
        "<b>Mitigation interplay:</b> if a deployment uses a hybrid KEM such as X25519MLKEM768 [[rfc10024]], the HNDL axis does not apply to that traffic. ChronoCert's HNDL label therefore means <i>exposed if key exchange is classical</i>, and the scanner cannot tell the two cases apart."])
    P("A certificate chain is accepted by a relying party if every signature verifies and every certificate is within its validity period at the time of the connection. A forged leaf under a broken intermediate key is accepted until the intermediate expires or is revoked, so the exposure window is set by the longest-lived key the forger needs to break, not by the leaf.")

from cc_base import *
import json
MC = json.load(open("/home/claude/cc/out/mc.json")); CS = json.load(open("/home/claude/cc/out/chain_sizes.json"))
LS = {s: json.load(open("/home/claude/cc/out/local_scan_%s.json" % s)) for s in ("healthcare", "e-commerce")}
def cm(x): return format(int(round(x)), ",")

def impl():
    H1("7. Architecture, Pipeline and Implementation")
    H2("7.1 Pipeline")
    P("The tool is a Python package, <font name='DVM'>chronocert</font> v0.1.0, with a pipeline of five steps: fetch the chain, analyse it, compute the two margins, classify the risk, and write a JSON report. The scanner step runs <font name='DVM'>openssl s_client -showcerts</font> and parses the returned PEM blocks with the <i>cryptography</i> library; it stops there and does not query Certificate Transparency logs [[rfc6962, rfc9162]] or probe the key exchange [[openssl, pycrypto]].")
    FIG("f6", "c06_pipeline", "ChronoCert analysis pipeline [A]. Sector profile and Z are inputs; only certificate metadata is observed.", 0.97)
    FIG("f8", "c08_arch", "Module architecture of ChronoCert v0.1.0 [A]. An HTML renderer is planned and is not part of v0.1.0; the Tranco list and CT data are not shipped.", 0.8)
    TBL("modules", "Modules of the reference implementation [A].", ["Module", "Responsibility"], [
        ["sectors", "Sector profiles (Y<sub>data</sub>, X) as dataclass entries; constants Z = 8, band [7, 9], sweep 5–15. Values are assumptions."],
        ["mosca", "Margin m = Z − (life + X); exposure on the two axes; input validation (negative values are rejected)."],
        ["chain", "Key labelling (RSA-n, ECDSA curves, Ed25519, Ed448, ML-DSA-44/65/87), PEM parsing, weakest link, wire bytes; root excluded unless requested."],
        ["classifier", "Four risk classes and the single-axis false-safe test."],
        ["wire_size", "FIPS 204 sizes, pk+sig convention, inflation percentage, limits check (MTU, QUIC Initial, QUIC budgets, IW10)."],
        ["scanner", "Chain retrieval through <font name='DVM'>openssl s_client</font>."],
        ["pipeline, cli", "Report assembly (JSON) and commands <font name='DVM'>scan</font>, <font name='DVM'>chain</font>, <font name='DVM'>report</font> with <font name='DVM'>--sector</font>, <font name='DVM'>--z</font>, <font name='DVM'>--include-root</font>."]], [0.2, 0.8])
    H2("7.2 Tests [M]")
    P("The test suite has 44 collected cases (31 test functions, several parametrised) and all pass on Python 3.13 with pytest. They cover the margin sign convention including the equality case, rejection of negative inputs, the four risk classes, the weakest-link rule with and without the root, key labelling for each supported algorithm, wire-size arithmetic against FIPS 204 constants, and the limits check at each boundary. Tests that need an ML-DSA certificate use the <i>cryptography</i> library, because the system OpenSSL 3.0.13 cannot serve ML-DSA; live-scan tests therefore use classical chains only.")
    H2("7.3 Local end-to-end scans [M]")
    P("To exercise the scanner without any external host, an <font name='DVM'>openssl s_server</font> process on the loopback interface served the mixed chain of Section 6 (ECDSA-P256 leaf of 90 d, RSA-2048 intermediate of 1,825 d), and the CLI scanned it under two sector profiles. These are scans of a test server created for this paper, not of any real site.")
    h, e = LS["healthcare"], LS["e-commerce"]
    rows = []
    for s, d in (("healthcare (Y = 25, X = 4)", h), ("e-commerce (Y = 5, X = 2)", e)):
        m = d["margins"]; rows.append([s, "%.0f d / %.0f d" % (d["chain"][0]["lifetime_days"], d["chain"][1]["lifetime_days"]), "%+.2f" % m["identity_leaf"], "%+.2f" % m["identity_chain"], "%+.2f" % m["hndl"], d["risk"], d["risk_leaf_only"], "yes" if d["single_axis_false_safe"] else "no"])
    TBL("scan", "Local scan of the test server, Z = 8 [M]. Margins in years. The hospital-like profile is single-axis false-safe: a leaf-only reading gives <i>hndl_only</i>, the chain reading gives <i>both</i>.", ["Profile", "Leaf / intermediate", "Identity margin (leaf)", "Identity margin (chain)", "HNDL margin", "Risk (chain)", "Risk (leaf only)", "False-safe"], rows, [0.2, 0.13, 0.11, 0.11, 0.1, 0.1, 0.13, 0.12])
    P("For the healthcare profile the identity margin is +3.75 using the leaf and −1.00 using the chain, because 5.0 + 4 &gt; 8 by 1.0 (the intermediate is 1,825 d = 5.0 y). The HNDL margin is −21. For the e-commerce profile the HNDL margin is +1.00 and the chain margin +1.00, so the class is safe. The 90-day lifetime used in this paper is 90/365 = 0.2466 y, which prints as 3.754 in the report.")
    H2("7.4 Roadmap")
    TBL("road", "Planned development phases, assuming one author part-time [A, plan not performed]. Dates are relative weeks, not commitments.", ["Phase", "Weeks", "Version", "Content"], [
        ["1", "1–2", "v0.1.0 → v0.2.0", "Current core (this paper), packaging, command-line stability, documented JSON schema."],
        ["2", "3–4", "v0.3.0", "Batch scan of a host list; deterministic seed handling; CSV export."],
        ["3", "5–6", "v0.5.0", "Scan campaign over a ranked list using the protocol of Section 8.1; sector tagging; result archive."],
        ["4", "7–8", "v1.0.0", "HTML report, regression tests on archived chains, release."]], [0.08, 0.1, 0.2, 0.62])

def method():
    H1("8. Methodology and Illustrative Sensitivity Analysis")
    H2("8.1 Scan protocol [TBD, not executed]")
    P("The protocol below specifies the scan that would turn the sector model into an empirical study. It was not run: the workspace could not reach the Tranco list site, Certificate Transparency logs or the public hosts. Every statement in this subsection is a plan.")
    TBL("proto", "Specified scan protocol [TBD].", ["Step", "Specification"], [
        ["Population", "The first 10,000 domains of a dated Tranco list [[tranco]]; the list ID and date are recorded with the results."],
        ["Fetch", "One TLS 1.3 connection per host on port 443 with SNI; timeout 5 s; at most two retries; record failures separately."],
        ["Parse", "Certificates sent by the server; algorithm, key size, validity, DER size; chain weakest link; root excluded by default."],
        ["Sector labelling", "Rule-based or manual mapping of domains to six sectors, with an explicit 'unlabelled' class; the mapping is released with the data."],
        ["Statistics", "Rate of each risk class per sector with a 95% bootstrap interval (4,000 resamples, seed 20261205); a sector with fewer than 100 labelled hosts is not reported."],
        ["Ethics", "One connection per host, no probing beyond the handshake, published identifiers limited to aggregate counts."]], [0.18, 0.82])
    P("A Tranco list is a ranking of popular sites and is not a sample of any sector's data: popular sites differ from the organisations whose Y<sub>data</sub> is long, and the list contains few hospitals or agencies. Even a completed scan would measure certificate practice among popular domains and not HNDL exposure; the sector rates would remain model outputs. This limitation is stated here because it limits what the planned scan can show.")
    H2("8.2 Monte Carlo design [I]")
    P("Because no scan was possible, we used a synthetic population to study how stable the classification is. For each sector and each draw, Y<sub>data</sub> is lognormal with median equal to the profile value and log-standard-deviation 0.35, X is lognormal with median equal to the profile X and log-standard-deviation 0.40, and the chain weakest link is 3, 5 or 10 years with probabilities 0.15, 0.60 and 0.25. An organisation is counted as exposed if either axis is exposed. These priors are assumptions chosen to give spread without changing the profile medians, and no data supports them. We used 10 seeds (20261205 + k) with 10,000 organisations per sector, a Z grid of 5 to 15 in steps of 0.25, and 4,000 bootstrap resamples for the interval at Z = 8 [[efron]].")
    H2("8.3 Sensitivity to Z")
    P("With the deterministic profile values the number of HNDL-exposed sectors is 6 for Z ≤ 6, 5 for 7 ≤ Z ≤ 12 and 3 for Z ≥ 13. It is 5 for every Z in the band [7, 9]. The only sector that changes across the band edges is e-commerce, which becomes exposed at Z ≤ 6 (Y + X = 7). In the Monte Carlo the mean exposed share for e-commerce falls from 100% near Z = 5 to about 55% at Z = 8 and near 0 by Z = 15, while healthcare and government stay near 100% until Z = 13. The rank of sectors by area under the exposure curve is not identical across seeds because financial and education are tied by construction; the tie breaks differently with different noise.")
    FIG("f9", "c09_sens", "Sensitivity to Z [I]. Left: mean exposed share over 10 seeds, 10,000 synthetic organisations per sector. Right: number of sectors exposed from the deterministic profile values. The count is 5 at Z = 8; a count of 4 never occurs.", 0.97)
    FIG("f7", "c07_landmarks", "Certificate lifetime landmarks [C]: 90-day Let's Encrypt lifetime, CA/B maximum leaf validity steps (398 → 200 → 100 → 47 days) and typical intermediate and root lifetimes (5 and 10 years, used as illustrative values). No measured distribution is shown.", 0.97)
    H2("8.4 Bootstrap intervals and seed stability")
    P("{T:mc} gives the rate at Z = 8 for each sector, with the bootstrap interval from one population and the range over the ten seeds.")
    b = MC["bootstrap_z8_n10000"]; sr = MC["seed_rates_z8"]
    rows = []
    for s in ("financial", "healthcare", "government", "e-commerce", "infrastructure", "education"):
        rows.append([s, "%.2f" % b[s]["rate"], "%.2f – %.2f" % (b[s]["lo"], b[s]["hi"]), "%.2f – %.2f" % (min(sr[s]), max(sr[s]))])
    TBL("mc", "Illustrative exposure rate at Z = 8 (either axis) from synthetic populations [I]. Interval: 95% bootstrap interval, 4,000 resamples of one population of 10,000. Seed range: minimum and maximum over 10 populations.", ["Sector", "Rate (%)", "95% bootstrap interval", "Range over 10 seeds"], rows, [0.25, 0.15, 0.3, 0.3], hl=[3])
    d = MC["healthcare_minus_ecommerce_pp"]
    P("The healthcare and e-commerce rates differ by %.1f percentage points (interval %.1f to %.1f). Because the profiles are assumptions, this difference restates the assumed Y<sub>data</sub> gap and is not a finding about real organisations. Seed-to-seed spread is small because each population has 10,000 members; it measures simulation noise only and says nothing about the uncertainty of the priors, which dominates." % (d["diff"], d["lo"], d["hi"]))
    H2("8.5 Sample size for a planned scan [A]")
    P("A 95% interval for a proportion p with n observations has width about 2 × 1.96 × sqrt(p(1 − p)/n). For a width of 2 percentage points at p = 0.5, n = (2 × 1.96/0.02)² × 0.25 = 9,604 per sector. A Top-10,000 list split evenly across six sectors gives about 1,667 hosts per sector and a width near 4.8 points. A claim of intervals narrower than 2 points for each sector therefore needs roughly six times as many hosts as the list holds, even before the sector labelling is considered. The simulation agrees with the formula within sampling error.")
    cw = MC["ci_width_vs_n"]; rows = [[k, "%.1f" % cw[k]["width_pp"], "%.1f" % cw[k]["binomial_width_pp"]] for k in cw]
    TBL("ci", "Width of the 95% interval in percentage points against organisations per sector, rate near 50% [I, A]. Bootstrap (4,000 resamples) and normal approximation.", ["n per sector", "Bootstrap width", "Normal approximation"], rows, [0.3, 0.35, 0.35])
    FIG("f12", "c12_stability", "Seed stability at Z = 8 and interval width against sample size [I]. The dotted lines mark 1,667 (Top 10,000 over six sectors) and 9,604 (2-point width at p = 0.5).", 0.97)

def close():
    H1("9. Integration, Limitations and Conclusion")
    H2("9.1 Relation to QuantGuard")
    P("Part I measured the cost of hybrid key exchange and Part II the transport effects of hybrid handshakes over QUIC [[partI, partII]]. ChronoCert is the planning layer ahead of them: it says for which traffic hybrid key exchange is urgent (HNDL axis) and how large the certificate chain becomes if authentication is migrated too (Section 6). It reuses the Part II budget values and the Part I sign convention with a stated change of sign.")
    H2("9.2 Limitations and threats to validity")
    BL(["<b>No scan.</b> No empirical certificate data was collected; the Tranco-based study remains [TBD]. Section 8.1 shows that such a study would still measure popular sites, not sector exposure.",
        "<b>Assumed inputs.</b> Y<sub>data</sub>, X, Z and the chain-lifetime prior are assumptions. Changing X by one year changes the count of exposed sectors; Section 8.3 reports how.",
        "<b>Synthetic chains.</b> Sizes exclude SCT, OCSP and CA-issuer extensions, so real chains are larger; they exclude ML-DSA in real deployments because none is public.",
        "<b>Metadata only.</b> The scanner does not see the key exchange. HNDL exposure is conditional on classical key exchange and the tool cannot test that condition.",
        "<b>One machine.</b> Signature timings come from one virtual machine and drifted between runs; they are order-of-magnitude values.",
        "<b>Weakest link by maximum.</b> The maximum lifetime is a conservative rule. It ignores that a CA key may be rotated before its certificate expires and that revocation exists; either would shorten the true exposure window.",
        "<b>Policy facts.</b> The 200-day step of the CA/B schedule and its dates were taken from a page that stated the endpoints; the intermediate steps are recalled and flagged [B] in Appendix B."])
    H2("9.3 Conclusion")
    P("Certificate lifetime answers only the identity question. Separating the identity axis from the HNDL axis shows that a short-lived leaf can pass the first while the data it carries fails the second, and that the longest-lived certificate in the chain, not the leaf, sets the identity result. With assumed sector profiles, five of six sectors are HNDL-exposed at Z = 8, and the count does not change across the band 7–9. Real ML-DSA-65 chains are 17,051 B against 1,677 B for ECDSA-P256, and the two certificates a server sends exceed the QUIC pre-validation budget for every ML-DSA parameter set, so transport limits constrain a chain migration that signature speed does not. What remains is empirical: the scan protocol, with a sample large enough for the intervals one wants, and sector parameters from the organisations concerned.")
    H2("9.4 Data and code availability")
    P("The package, tests, experiment scripts, generated chains and JSON outputs are in the archive delivered with this paper. No public repository or licence was supplied for ChronoCert, and none is claimed here [TBD-1]. All random draws use the fixed seeds stated in Section 8.2.")

def references():
    H1("References")
    for k, n in sorted(CN.items(), key=lambda x: x[1]):
        story.append(Paragraph("[%d] %s" % (n, REFS[k][0]), sRef))

def appA():
    H1p("Appendix A — Reproducibility")
    P("Environment: Python 3.13.18, numpy 2.5.3, scipy 1.18.1, pytest 9.1.1, matplotlib, cryptography 50.0.1 (bundling OpenSSL 4.0.2), system OpenSSL 3.0.13. Commands, run from the project directory:")
    CODE(["python3 -m pytest -q tests                  # 44 passed",
          "python3 exp/gen_chains.py                    # out/chains/<name>/, out/chain_sizes.json",
          "python3 exp/bench_sig.py                     # out/bench_sig_r1.json, r2.json (run twice)",
          "python3 exp/mc.py                            # out/mc.json  (seed 20261205, 4000 resamples)",
          "openssl s_server -accept 14444 -cert leaf.pem -key leaf.key -cert_chain int.pem -quiet &",
          "python3 -m chronocert.cli scan 127.0.0.1:14444 --sector healthcare",
          "python3 figs_cc.py                           # figures",
          "python3 cc_build.py                          # this PDF"])
    P("The archive holds these scripts, the PEM files and the JSON outputs. Chain sizes are deterministic in structure but vary by a few bytes between generations because key material and serial numbers are random; the sizes in {T:chain} are from the archived run.")

def appB():
    H1p("Appendix B — Reference Verification Status")
    P("Tiers: <b>B</b> = a record or page was located or read in this work; <b>R</b> = cited from recall without re-reading in this work; <b>S</b> = the author's own earlier paper. Tier R entries should be checked against the publisher before submission. The reference list was verified for existence of the records by the means stated, not for every detail quoted.")
    rows = []
    for k, n in sorted(CN.items(), key=lambda x: x[1]):
        import re
        t = re.sub(r"<[^>]+>", "", REFS[k][0]).replace("&amp;", "and")
        rows.append(["[%d]" % n, t[:78] + ("…" if len(t) > 78 else ""), REFS[k][1]])
    TBL("refstat", "Verification tier of each reference.", ["#", "Reference (shortened)", "Tier"], rows, [0.07, 0.83, 0.1])

def appC():
    H1p("Appendix C — Reconciliation with the Supplied Planning Figures and Claims")
    P("The task came with twelve draft figures and two prompts. Their content was treated as suggestions. Where a figure or claim conflicts with the definitions or with data computed here, the table gives the discrepancy and what this paper does instead.")
    TBL("recon", "Discrepancies found in the supplied material [A, M].", ["Item", "Supplied", "Finding", "Treatment here"], [
        ["Fig. 1 identity marker", "Endpoint near 11 y", "T + X = 0.25 + 4 = 4.25", "Redrawn at 4.25 ({F:f1})"],
        ["Fig. 2 weakest link", "Intermediate highlighted; rule max(T)", "With the root in the set, the maximum is the root", "Default set excludes the root; root reported separately"],
        ["Fig. 3 sector exposure", "Y<sub>data</sub> alone against a line near 7.7", "X omitted; Z = 8 baseline", "Y<sub>data</sub> + X against Z = 8"],
        ["Four of six sectors exposed", "4 / 6 at Z = 8", "Profiles give 5 / 6; 4 / 6 occurs at no Z in 5–15", "5 / 6 reported ({T:sector}, {F:f9})"],
        ["Fig. 4 inflation", "+3768%, +587%, +407%", "Mixed baselines; real ML-DSA-65: +917 / +495 / +288% (3 certs)", "Measured sizes with stated baselines ({T:chain})"],
        ["Fig. 5 thresholds", "T = 5 and Y = 15 lines", "Thresholds are Z − X per sector; one line for all in excess form", "Excess-form matrix ({F:f5})"],
        ["Fig. 7 Tranco histogram", "Lifetime histogram of Top 10,000", "No scan possible; data source unknown", "Replaced by policy landmarks [C]"],
        ["Fig. 10 sign", "'Positive margin' in the negative region", "Part I used M = X + Y − Z; here m = Z − (life + X)", "Single convention, stated in Section 4"],
        ["Fig. 11 limits", "MTU below the 1,200 B line", "1,200 B Initial &lt; 1,500 B MTU", "Limits redrawn in order"],
        ["CI below 2 pp", "Claimed for Top 10,000 split by sector", "Needs about 9,604 per sector; 1,667 gives about 4.8 pp", "Stated in Section 8.5"],
        ["Rank identical across seeds", "Implied", "Not identical: financial and education tie", "Reported as not identical"],
        ["Latency", "Handshake latency impact", "Not measured here", "Sizes compared with limits only"]], [0.18, 0.2, 0.32, 0.3])

def appD():
    H1p("Appendix D — Figure Provenance")
    TBL("prov", "Origin of every figure. All figures were redrawn for this paper with matplotlib from data in the archive or from the definitions.", ["File no.", "File", "Supplied counterpart", "Data and label"], [
        ["1", "c01_mosca", "Figure_01 Mosca corrected", "Definition, worked example [A]"],
        ["2", "c02_chain", "Figure_02 chain bottleneck", "Definition [A]"],
        ["3", "c03_sector", "Figure_03 sector exposure", "Sector profiles [I]"],
        ["4", "c04_wire", "Figure_04 wire-size inflation", "out/chain_sizes.json [M]"],
        ["5", "c05_risk", "Figure_05 risk matrix", "Profiles and definition [A, I]"],
        ["6", "c06_pipeline", "Figure_06 pipeline", "Code structure [A]"],
        ["7", "c07_landmarks", "Figure_07 Tranco distribution", "Policy values [C]; replaces histogram"],
        ["8", "c08_arch", "Figure_08 architecture", "Code structure [A]"],
        ["9", "c09_sens", "Figure_09 sensitivity Z", "out/mc.json [I]"],
        ["10", "c10_priority", "Figure_10 migration priority", "Profiles [A, I]"],
        ["11", "c11_budget", "Figure_11 handshake budget", "out/chain_sizes.json [M]; limits [C]"],
        ["12", "c12_stability", "Figure_12 seed stability", "out/mc.json [I]"]], [0.12, 0.22, 0.34, 0.32])
    P("In the body the figures appear in order of first mention, so their numbers in the text differ from the file numbers listed here (for example the risk matrix, file 5, is {F:f5} in the text).")

def appE():
    H1p("Appendix E — Open Items for the Author")
    BL(["<b>TBD-1.</b> Public repository and licence for ChronoCert; none was supplied.",
        "<b>TBD-2.</b> Run the Section 8.1 scan with network access; archive the Tranco list ID and date.",
        "<b>TBD-3.</b> Replace the sector profiles by values with sources or by an organisation's own inputs.",
        "<b>TBD-4.</b> Re-check the tier R references against publishers; confirm the CA/B ballot dates for the 200- and 100-day steps.",
        "<b>TBD-5.</b> Decide whether to add embedded SCTs and revocation extensions to the synthetic chains to bring sizes closer to deployed chains.",
        "<b>TBD-6.</b> Choose a measurement for handshake latency if the paper is to make any latency claim; none is made here."])

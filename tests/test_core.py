import json, os, subprocess, time, socket, sys, pathlib
import pytest
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from chronocert.mosca import margin, exposure
from chronocert.classifier import classify, Risk, false_safe_single_axis
from chronocert.sectors import SECTORS, Z_BASELINE
from chronocert import wire_size as W
from chronocert.chain import parse_pem_bundle, analyze_chain
from chronocert.pipeline import report
from chronocert.cli import main
CH = ROOT / "out" / "chains"
def bundle(name, parts=("leaf", "int", "root")): return b"".join((CH / name / (p + ".pem")).read_bytes() for p in parts)

# --- Mosca
def test_margin_sign(): assert margin(25, 4, 8) == -21
def test_hospital_identity_safe(): assert not exposure(0.25, 25, 4, 8).identity_exposed
def test_hospital_hndl_exposed(): assert exposure(0.25, 25, 4, 8).hndl_exposed
def test_hospital_numbers(): e = exposure(0.25, 25, 4, 8); assert e.identity_margin == pytest.approx(3.75) and e.hndl_margin == -21
def test_boundary_is_not_exposed(): assert not exposure(4, 4, 4, 8).identity_exposed and not exposure(4, 4, 4, 8).hndl_exposed
def test_negative_input_rejected():
    with pytest.raises(ValueError): exposure(-1, 1, 1, 8)
@pytest.mark.parametrize("z", [5, 6, 7, 9, 12, 15])
def test_monotone_in_z(z):
    # exposure can only disappear as z grows
    assert exposure(5, 25, 4, z + 1).hndl_exposed <= exposure(5, 25, 4, z).hndl_exposed
@pytest.mark.parametrize("y", [1, 5, 10, 15, 25])
def test_monotone_in_y(y): assert exposure(1, y + 1, 3, 8).hndl_exposed >= exposure(1, y, 3, 8).hndl_exposed
# --- classifier
def test_quadrants():
    assert classify(0.25, 2, 2, 8) is Risk.SAFE
    assert classify(7, 2, 2, 8) is Risk.IDENTITY_ONLY
    assert classify(0.25, 25, 4, 8) is Risk.HNDL_ONLY
    assert classify(7, 25, 4, 8) is Risk.BOTH
def test_false_safe(): assert false_safe_single_axis(0.25, 25, 4, 8) and not false_safe_single_axis(0.25, 2, 2, 8)
def test_sector_count_baseline():
    ex = [s for s in SECTORS.values() if exposure(0.25, s.y_data, s.x_mig, Z_BASELINE).hndl_exposed]
    assert len(ex) == 5 and "e-commerce" not in [s.name for s in ex]
def test_six_sectors(): assert len(SECTORS) == 6
# --- wire size
def test_fips204_sizes():
    assert W.pk_plus_sig("ML-DSA-65") == 5261 and W.chain_pk_sig("ML-DSA-65", 3) == 15783
    assert W.chain_pk_sig("ML-DSA-87", 3) == 21657 and W.pk_plus_sig("ML-DSA-44") == 3732
def test_inflation(): assert W.inflation_percent(200, 100) == pytest.approx(100.0)
def test_limits(): assert W.limits_exceeded(15783)["IW10"] and not W.limits_exceeded(1677)["IW10"]
def test_limits_order(): l = W.limits_exceeded(8000); assert l["MTU"] and l["QUIC_budget_7200"] and not l["IW10"]
# --- chain analysis on generated certificates
def test_chain_lifetimes():
    r = analyze_chain(parse_pem_bundle(bundle("ECDSA-P256")))
    assert [round(i.lifetime_days) for i in r.certs] == [90, 1825, 3650]
def test_weakest_excludes_root_by_default():
    r = analyze_chain(parse_pem_bundle(bundle("ECDSA-P256"))); assert r.weakest.subject == "Example CA" and not r.include_root
def test_weakest_with_root():
    r = analyze_chain(parse_pem_bundle(bundle("ECDSA-P256")), include_root=True); assert r.weakest.subject == "Example Root"
def test_algorithms_detected():
    r = analyze_chain(parse_pem_bundle(bundle("mixed"))); assert [i.algo for i in r.certs] == ["ECDSA-P256", "RSA-2048", "RSA-4096"]
@pytest.mark.parametrize("n", ["ML-DSA-44", "ML-DSA-65", "ML-DSA-87"])
def test_pq_detected(n): assert analyze_chain(parse_pem_bundle(bundle(n))).certs[0].algo == n
def test_wire_bytes_two_certs():
    r = analyze_chain(parse_pem_bundle(bundle("ML-DSA-65"))); assert r.wire_bytes == json.load(open(ROOT / "out" / "chain_sizes.json"))["ML-DSA-65"]["wire2"]
def test_single_cert_chain_not_empty():
    r = analyze_chain(parse_pem_bundle(bundle("ECDSA-P256", ("root",)))); assert r.weakest.subject == "Example Root"
def test_empty_chain():
    with pytest.raises(ValueError): analyze_chain([])
# --- pipeline
def test_report_fields():
    r = report(parse_pem_bundle(bundle("ECDSA-P256")), "healthcare")
    assert r["risk"] == "both" and r["risk_leaf_only"] == "hndl_only" and r["single_axis_false_safe"] is True
    assert "metadata only" in r["scope"] and r["assumptions"]["x_mig"] == 4
def test_report_ecommerce_safe_leaf_only():
    r = report(parse_pem_bundle(bundle("ECDSA-P256")), "e-commerce"); assert r["risk_leaf_only"] == "safe" and r["risk"] == "safe"
def test_report_z_sweep_changes():
    c = parse_pem_bundle(bundle("ECDSA-P256")); assert report(c, "healthcare", 8)["risk"] != report(c, "healthcare", 40)["risk"]
def test_report_unknown_sector():
    with pytest.raises(KeyError): report(parse_pem_bundle(bundle("ECDSA-P256")), "nonsense")
def test_cli_chain(tmp_path, capsys):
    p = tmp_path / "b.pem"; p.write_bytes(bundle("RSA-2048")); assert main(["chain", str(p), "--sector", "government"]) == 0
    assert json.loads(capsys.readouterr().out)["risk"] == "both"
# --- local end-to-end scan against openssl s_server (classical chains only: system OpenSSL 3.0.13 cannot serve ML-DSA)
def _free():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p
@pytest.mark.parametrize("name,algos", [("ECDSA-P256", ["ECDSA-P256", "ECDSA-P256"]), ("RSA-2048", ["RSA-2048", "RSA-2048"]), ("mixed", ["ECDSA-P256", "RSA-2048"])])
def test_live_scan_local(name, algos):
    from chronocert.scanner import scan_host
    port = _free(); d = CH / name
    srv = subprocess.Popen(["openssl", "s_server", "-accept", str(port), "-cert", str(d / "leaf.pem"), "-key", str(d / "leaf.key"), "-cert_chain", str(d / "int.pem"), "-quiet", "-www"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(0.6); certs = scan_host("127.0.0.1", port, servername="example.com")
        r = analyze_chain(certs); assert [i.algo for i in r.certs] == algos and round(r.leaf_days) == 90 and r.weakest.subject == "Example CA"
    finally: srv.kill()
def test_live_scan_refused():
    from chronocert.scanner import scan_host
    with pytest.raises(ConnectionError): scan_host("127.0.0.1", _free(), timeout=5)

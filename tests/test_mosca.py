"""Tests for chronocert.mosca (25 tests)."""

import pytest

from chronocert.mosca import MoscaResult, classify_risk, mosca_margin


# ═══════════════════════════════════════════════════════════
# MoscaResult structure (5 tests)
# ═══════════════════════════════════════════════════════════

def test_01_mosca_result_returns_dataclass():
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    assert isinstance(r, MoscaResult)


def test_02_mosca_result_fields():
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    assert r.T_cert == 0.25
    assert r.Y_data == 25
    assert r.X == 4
    assert r.Z == 8


def test_03_mosca_result_to_dict_keys():
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    d = r.to_dict()
    expected = {
        "T_cert", "Y_data", "X", "Z",
        "identity_margin", "hndl_margin",
        "identity_exposed", "hndl_exposed", "overall_exposed",
        "identity_label", "hndl_label", "overall_label",
    }
    assert set(d.keys()) == expected


def test_04_mosca_result_frozen():
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    with pytest.raises(Exception):  # FrozenInstanceError
        r.T_cert = 1.0


def test_05_mosca_result_repr():
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    s = repr(r)
    assert "MoscaResult" in s
    assert "T_cert" in s


# ═══════════════════════════════════════════════════════════
# Identity axis (5 tests)
# ═══════════════════════════════════════════════════════════

def test_06_identity_safe_when_short_cert():
    # T_cert + X = 0.25 + 4 = 4.25 < 8 → safe
    r = mosca_margin(T_cert=0.25, Y_data=5, X=4, Z=8)
    assert r.identity_exposed is False
    assert r.identity_margin == pytest.approx(3.75)


def test_07_identity_exposed_when_long_cert():
    # T_cert + X = 10 + 4 = 14 > 8 → exposed
    r = mosca_margin(T_cert=10, Y_data=5, X=4, Z=8)
    assert r.identity_exposed is True
    assert r.identity_margin == pytest.approx(-6.0)


def test_08_identity_boundary_at_zero():
    # T_cert + X = 8 → margin = 0 (not exposed, but on the edge)
    r = mosca_margin(T_cert=4, Y_data=5, X=4, Z=8)
    assert r.identity_margin == 0.0
    assert r.identity_exposed is False  # margin < 0 is required


def test_09_identity_just_exposed():
    r = mosca_margin(T_cert=4.01, Y_data=5, X=4, Z=8)
    assert r.identity_exposed is True
    assert r.identity_margin < 0


def test_10_identity_label():
    r_safe = mosca_margin(T_cert=0.25, Y_data=5, X=4, Z=8)
    r_exp = mosca_margin(T_cert=10, Y_data=5, X=4, Z=8)
    assert r_safe.identity_label == "safe"
    assert r_exp.identity_label == "exposed"


# ═══════════════════════════════════════════════════════════
# HNDL axis (5 tests)
# ═══════════════════════════════════════════════════════════

def test_11_hndl_safe_when_short_data():
    # Y_data + X = 3 + 4 = 7 < 8 → safe
    r = mosca_margin(T_cert=0.25, Y_data=3, X=4, Z=8)
    assert r.hndl_exposed is False
    assert r.hndl_margin == pytest.approx(1.0)


def test_12_hndl_exposed_when_long_data():
    # Y_data + X = 25 + 4 = 29 > 8 → exposed
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    assert r.hndl_exposed is True
    assert r.hndl_margin == pytest.approx(-21.0)


def test_13_hndl_boundary_at_zero():
    r = mosca_margin(T_cert=0.25, Y_data=4, X=4, Z=8)
    assert r.hndl_margin == 0.0
    assert r.hndl_exposed is False


def test_14_hndl_just_exposed():
    r = mosca_margin(T_cert=0.25, Y_data=4.01, X=4, Z=8)
    assert r.hndl_exposed is True
    assert r.hndl_margin < 0


def test_15_hndl_label():
    r_safe = mosca_margin(T_cert=0.25, Y_data=3, X=4, Z=8)
    r_exp = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    assert r_safe.hndl_label == "safe"
    assert r_exp.hndl_label == "exposed"


# ═══════════════════════════════════════════════════════════
# Combined overall_label (5 tests)
# ═══════════════════════════════════════════════════════════

def test_16_overall_safe():
    r = mosca_margin(T_cert=0.25, Y_data=3, X=2, Z=10)
    assert r.overall_label == "safe"
    assert r.overall_exposed is False


def test_17_overall_identity_only():
    # long cert, short data
    r = mosca_margin(T_cert=10, Y_data=3, X=4, Z=8)
    assert r.overall_label == "identity-only"
    assert r.overall_exposed is True


def test_18_overall_hndl_only():
    # short cert, long data (hospital case)
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    assert r.overall_label == "hndl-only"
    assert r.overall_exposed is True


def test_19_overall_both():
    # long cert, long data
    r = mosca_margin(T_cert=10, Y_data=25, X=4, Z=8)
    assert r.overall_label == "both"
    assert r.overall_exposed is True


def test_20_overall_exposed_iff_either():
    # Exhaustive
    for T in (0.25, 10):
        for Y in (3, 25):
            r = mosca_margin(T_cert=T, Y_data=Y, X=4, Z=8)
            assert r.overall_exposed == (r.identity_exposed or r.hndl_exposed)


# ═══════════════════════════════════════════════════════════
# classify_risk (5 tests)
# ═══════════════════════════════════════════════════════════

def test_21_classify_safe():
    r = mosca_margin(T_cert=0.25, Y_data=3, X=2, Z=10)
    label = classify_risk(r)
    assert "safe" in label.lower()


def test_22_classify_identity_only():
    r = mosca_margin(T_cert=10, Y_data=3, X=4, Z=8)
    label = classify_risk(r)
    assert "identity" in label.lower()


def test_23_classify_hndl_only():
    r = mosca_margin(T_cert=0.25, Y_data=25, X=4, Z=8)
    label = classify_risk(r)
    assert "hndl" in label.lower()


def test_24_classify_both():
    r = mosca_margin(T_cert=10, Y_data=25, X=4, Z=8)
    label = classify_risk(r)
    assert "urgent" in label.lower() or "both" in label.lower()


def test_25_classify_returns_string():
    for T in (0.25, 10):
        for Y in (3, 25):
            r = mosca_margin(T_cert=T, Y_data=Y, X=4, Z=8)
            label = classify_risk(r)
            assert isinstance(label, str)
            assert len(label) > 0

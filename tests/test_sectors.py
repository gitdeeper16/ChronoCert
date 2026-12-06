"""Tests for chronocert.sectors (15 tests)."""

import pytest

from chronocert.sectors import (
    SECTORS,
    get_sector,
    is_known_sector,
    list_sectors,
)


# ═══════════════════════════════════════════════════════════
# SECTORS dict (5 tests)
# ═══════════════════════════════════════════════════════════

def test_01_sectors_dict_not_empty():
    assert len(SECTORS) > 0


def test_02_all_sectors_have_required_keys():
    for name, profile in SECTORS.items():
        assert "Y_data" in profile, f"{name} missing Y_data"
        assert "X" in profile, f"{name} missing X"
        assert "description" in profile, f"{name} missing description"


def test_03_all_y_data_positive():
    for name, profile in SECTORS.items():
        assert profile["Y_data"] > 0, f"{name}: Y_data must be > 0"


def test_04_all_x_positive():
    for name, profile in SECTORS.items():
        assert profile["X"] > 0, f"{name}: X must be > 0"


def test_05_all_descriptions_non_empty():
    for name, profile in SECTORS.items():
        assert len(profile["description"]) > 0, f"{name}: empty description"


# ═══════════════════════════════════════════════════════════
# Specific sectors (5 tests)
# ═══════════════════════════════════════════════════════════

def test_06_healthcare_long_data():
    s = get_sector("healthcare")
    assert s["Y_data"] == 25.0
    assert s["X"] == 4.0


def test_07_financial_medium_data():
    s = get_sector("financial")
    assert s["Y_data"] == 10.0
    assert s["X"] == 3.0


def test_08_government_long_data():
    s = get_sector("government")
    assert s["Y_data"] == 25.0
    assert s["X"] == 5.0


def test_09_ecommerce_short_data():
    s = get_sector("ecommerce")
    assert s["Y_data"] == 5.0
    assert s["X"] == 2.0


def test_10_infrastructure_long_data():
    s = get_sector("infrastructure")
    assert s["Y_data"] == 15.0
    assert s["X"] == 6.0


# ═══════════════════════════════════════════════════════════
# get_sector behavior (3 tests)
# ═══════════════════════════════════════════════════════════

def test_11_get_sector_unknown_returns_generic():
    s = get_sector("nonexistent")
    assert s == SECTORS["generic"]


def test_12_get_sector_empty_string_returns_generic():
    s = get_sector("")
    assert s == SECTORS["generic"]


def test_13_get_sector_case_sensitive():
    # "Financial" != "financial" → generic
    s = get_sector("Financial")
    assert s == SECTORS["generic"]


# ═══════════════════════════════════════════════════════════
# list_sectors + is_known_sector (2 tests)
# ═══════════════════════════════════════════════════════════

def test_14_list_sectors_returns_all():
    names = list_sectors()
    assert "financial" in names
    assert "healthcare" in names
    assert "generic" in names
    assert len(names) == len(SECTORS)


def test_15_is_known_sector():
    assert is_known_sector("financial") is True
    assert is_known_sector("healthcare") is True
    assert is_known_sector("generic") is False  # generic is default, not "known"
    assert is_known_sector("nonexistent") is False

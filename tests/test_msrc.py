import pandas as pd
import pytest


@pytest.fixture(scope="module")
def monthly():
    return pd.read_csv("data/processed/patch_tuesday_monthly.csv")


@pytest.fixture(scope="module")
def rows():
    return pd.read_parquet("data/interim/msrc_cves.parquet")


def test_one_row_per_month(monthly):
    assert len(monthly) == 130
    assert monthly["month"].is_unique


def test_no_empty_month(monthly):
    assert (monthly["total"] > 0).all()


def test_groups_add_up(monthly):
    parts = monthly[["own", "azure_linux", "advisory", "no_products"]].sum(axis=1)
    assert (parts == monthly["total"]).all()


def test_december_2026_matches_hand_count(monthly):
    row = monthly[monthly["month"] == "2026-12"].iloc[0]
    assert row["own"] == 2010
    assert row["azure_linux"] == 1752
    assert row["advisory"] == 1


def test_no_repeated_cve_in_a_month(rows):
    assert not rows.duplicated(["month", "cve"]).any()


def test_records_without_products_stay_rare(rows):
    assert (rows["group"] == "no_products").sum() <= 50


def test_monthly_total_matches_rows(monthly, rows):
    assert monthly["total"].sum() == len(rows)

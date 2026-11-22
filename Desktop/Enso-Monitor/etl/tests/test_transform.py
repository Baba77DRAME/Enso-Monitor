import pandas as pd
import numpy as np
import pytest
from datetime import date

from etl.transform import clean, add_provenance, SEASON_TO_MONTH


def make_raw(rows: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["SEAS", "YR", "TOTAL", "ANOM"])


def test_transform_single_valid_observation():
    df = make_raw([("DJF", 1950, 25.01, -1.32)])
    result = clean(df)

    assert len(result) == 1
    assert result.iloc[0]["season"] == "DJF"
    assert result.iloc[0]["year"] == 1950
    assert result.iloc[0]["oni"] == pytest.approx(-1.32)
    assert result.iloc[0]["sst_total"] == pytest.approx(25.01)


def test_period_start_conversion():
    df = make_raw([
        ("DJF", 2000, 26.5,  0.5),
        ("JJA", 2000, 27.0,  1.0),
        ("NDJ", 2000, 25.0, -0.5),
        ("MAM", 1990, 26.2, -0.3),
    ])
    result = clean(df)
    dates = {row["season"]: row["period_start"] for _, row in result.iterrows()}

    assert dates["DJF"] == date(2000, 1, 1)
    assert dates["JJA"] == date(2000, 7, 1)
    assert dates["NDJ"] == date(2000, 12, 1)
    assert dates["MAM"] == date(1990, 4, 1)


def test_all_seasons_have_a_month_mapping():
    expected = {"DJF","JFM","FMA","MAM","AMJ","MJJ","JJA","JAS","ASO","SON","OND","NDJ"}
    assert set(SEASON_TO_MONTH.keys()) == expected


def test_numeric_conversion_from_strings():
    df = make_raw([("MAM", 1980, "26.10", "-0.75")])
    result = clean(df)

    assert isinstance(result.iloc[0]["oni"], float)
    assert isinstance(result.iloc[0]["sst_total"], float)
    assert result.iloc[0]["oni"] == pytest.approx(-0.75)
    assert result.iloc[0]["sst_total"] == pytest.approx(26.10)


def test_duplicate_detection():
    df = make_raw([
        ("DJF", 2010, 26.0, 0.3),
        ("DJF", 2010, 26.0, 0.3),
    ])
    result = clean(df)
    assert len(result) == 1


def test_missing_value_sentinel_removed():
    df = make_raw([
        ("DJF", 2010, 26.0, -999.0),
        ("SON", 2010, 26.0,   0.8),
    ])
    result = clean(df)
    assert len(result) == 1
    assert result.iloc[0]["season"] == "SON"


def test_invalid_season_removed():
    df = make_raw([
        ("XYZ", 2010, 26.0, 0.5),
        ("MAM", 2010, 26.0, 0.5),
    ])
    result = clean(df)
    assert len(result) == 1
    assert result.iloc[0]["season"] == "MAM"


def test_missing_year_removed():
    df = make_raw([
        ("MAM", None, 26.0, 0.5),
        ("SON", 2010, 26.0, 0.8),
    ])
    result = clean(df)
    assert len(result) == 1
    assert result.iloc[0]["season"] == "SON"


def test_provenance_added():
    df = make_raw([("JJA", 2005, 27.0, 1.2)])
    df_clean = clean(df)
    provenance = {
        "source": "NOAA CPC - ONI v6",
        "source_url": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
        "extraction_date": "2026-11-05T00:00:00+00:00",
    }
    result = add_provenance(df_clean, provenance)

    assert result.iloc[0]["source"] == "NOAA CPC - ONI v6"
    assert "source_url" in result.columns
    assert "extraction_date" in result.columns


def test_functional_etl_parse_raw_noaa_text_to_internal_format():
    from etl.transform import parse_raw

    raw_text = (
        "SEAS  YR TOTAL ANOM\n"
        " DJF 1997 28.11  2.09\n"
        " JFM 1997 28.33  2.21\n"
    )

    df_raw = parse_raw(raw_text)
    df_clean = clean(df_raw)

    assert len(df_clean) == 2
    assert list(df_clean.columns[:4]) == ["season", "year", "sst_total", "oni"]
    assert "period_start" in df_clean.columns

    row = df_clean.iloc[0]
    assert row["season"] == "DJF"
    assert row["year"] == 1997
    assert row["oni"] == pytest.approx(2.09)
    assert row["sst_total"] == pytest.approx(28.11)
    assert row["period_start"] == date(1997, 1, 1)

    row2 = df_clean.iloc[1]
    assert row2["season"] == "JFM"
    assert row2["period_start"] == date(1997, 2, 1)


def test_functional_etl_negative_oni_la_nina_preserved():
    from etl.transform import parse_raw

    raw_text = (
        "SEAS  YR TOTAL ANOM\n"
        " DJF 1988 25.90 -1.85\n"
    )

    df_raw = parse_raw(raw_text)
    df_clean = clean(df_raw)

    oni_value = df_clean.iloc[0]["oni"]
    assert oni_value < 0, "Une valeur ONI La Niña doit rester négative"
    assert oni_value == pytest.approx(-1.85)


def test_functional_etl_output_types_are_correct():
    from etl.transform import parse_raw

    raw_text = (
        "SEAS  YR TOTAL ANOM\n"
        " ASO 2023 27.50  1.60\n"
    )

    df_raw = parse_raw(raw_text)
    df_clean = clean(df_raw)
    row = df_clean.iloc[0]

    assert isinstance(row["period_start"], date)
    assert isinstance(float(row["oni"]), float)
    assert isinstance(float(row["sst_total"]), float)

import io
import logging
import numpy as np
import pandas as pd
from datetime import date

logger = logging.getLogger(__name__)

SEASON_TO_MONTH = {
    "DJF": 1,
    "JFM": 2,
    "FMA": 3,
    "MAM": 4,
    "AMJ": 5,
    "MJJ": 6,
    "JJA": 7,
    "JAS": 8,
    "ASO": 9,
    "SON": 10,
    "OND": 11,
    "NDJ": 12,
}

VALID_SEASONS = set(SEASON_TO_MONTH.keys())
MISSING_VALUE = -999.0


def parse_raw(raw_text: str) -> pd.DataFrame:
    df = pd.read_csv(io.StringIO(raw_text), sep=r"\s+")
    logger.info(f"Lignes brutes lues : {len(df)}")
    return df


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df.columns = ["season", "year", "sst_total", "oni"]

    before = len(df)
    df = df[df["season"].isin(VALID_SEASONS)]
    dropped = before - len(df)
    if dropped:
        logger.warning(f"{dropped} lignes supprimées : saison invalide")

    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int64")
    df["sst_total"] = pd.to_numeric(df["sst_total"], errors="coerce")
    df["oni"] = pd.to_numeric(df["oni"], errors="coerce")

    df["sst_total"] = df["sst_total"].replace(MISSING_VALUE, np.nan)
    df["oni"] = df["oni"].replace(MISSING_VALUE, np.nan)

    before = len(df)
    df = df.dropna(subset=["year", "oni"])
    dropped = before - len(df)
    if dropped:
        logger.warning(f"{dropped} lignes supprimées : year ou oni manquant")

    df["period_start"] = df.apply(
        lambda row: date(int(row["year"]), SEASON_TO_MONTH[row["season"]], 1),
        axis=1,
    )

    before = len(df)
    df = df.drop_duplicates(subset=["season", "year"])
    dropped = before - len(df)
    if dropped:
        logger.warning(f"{dropped} doublons supprimés")

    df = df.sort_values("period_start").reset_index(drop=True)

    logger.info(f"Données nettoyées : {len(df)} observations valides")
    return df


def add_provenance(df: pd.DataFrame, provenance: dict) -> pd.DataFrame:
    df = df.copy()
    df["source"] = provenance["source"]
    df["source_url"] = provenance["source_url"]
    df["extraction_date"] = provenance["extraction_date"]
    return df

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "InvoiceNo",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
}


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing))}"
        )

    cleaned = df.copy()
    cleaned = cleaned.dropna(subset=["CustomerID"])
    cleaned = cleaned[
        (cleaned["Quantity"] > 0)
        & (cleaned["UnitPrice"] > 0)
        & ~cleaned["InvoiceNo"].astype(str).str.startswith("C")
    ].drop_duplicates()

    cleaned["InvoiceDate"] = pd.to_datetime(
        cleaned["InvoiceDate"],
        errors="coerce",
    )
    cleaned = cleaned.dropna(subset=["InvoiceDate"])
    cleaned["Revenue"] = cleaned["Quantity"] * cleaned["UnitPrice"]
    cleaned["CustomerID"] = cleaned["CustomerID"].astype(int)

    return cleaned.reset_index(drop=True)


def load_clean_transactions(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    return df

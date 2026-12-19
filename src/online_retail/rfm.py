import pandas as pd


def _segment_name(recency: int, frequency: int) -> str:
    if recency >= 4 and frequency >= 4:
        return "Champions"
    if recency >= 3 and frequency >= 4:
        return "Loyal Customers"
    if recency >= 4 and frequency >= 2:
        return "Potential Loyalists"
    if recency == 3 and frequency >= 2:
        return "Customers Needing Attention"
    if recency == 2 and frequency >= 2:
        return "At Risk"
    if recency <= 2:
        return "Lost"
    return "Customers Needing Attention"


def build_rfm(
    transactions: pd.DataFrame,
    snapshot_date: pd.Timestamp | None = None,
) -> pd.DataFrame:
    required = {"CustomerID", "InvoiceNo", "InvoiceDate", "Revenue"}
    missing = required.difference(transactions.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    df = transactions.copy()
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
    df = df.dropna(subset=["InvoiceDate"])

    if snapshot_date is None:
        snapshot_date = df["InvoiceDate"].max()
    else:
        snapshot_date = pd.to_datetime(snapshot_date)

    rfm = (
        df.groupby("CustomerID")
        .agg(
            Recency=("InvoiceDate", lambda values: (snapshot_date - values.max()).days),
            Frequency=("InvoiceNo", "nunique"),
            Monetary=("Revenue", "sum"),
        )
        .reset_index()
    )
    rfm["Monetary"] = rfm["Monetary"].round(2)
    return rfm


def _score_series(values: pd.Series, higher_is_better: bool = True) -> pd.Series:
    if values.nunique() == 1:
        return pd.Series(3, index=values.index, dtype="int64")

    try:
        ranked = pd.qcut(values.rank(method="first"), q=5, labels=False)
    except ValueError:
        ranked = pd.Series(2, index=values.index, dtype="int64")

    scores = ranked.astype("int64") + 1
    return scores if higher_is_better else 6 - scores


def assign_segments(rfm: pd.DataFrame) -> pd.DataFrame:
    result = rfm.copy()
    result["RecencyScore"] = _score_series(result["Recency"], higher_is_better=False)
    result["FrequencyScore"] = _score_series(result["Frequency"])
    result["MonetaryScore"] = _score_series(result["Monetary"])

    result["Segment"] = result.apply(
        lambda row: _segment_name(
            int(row["RecencyScore"]),
            int(row["FrequencyScore"]),
        ),
        axis=1,
    )
    return result

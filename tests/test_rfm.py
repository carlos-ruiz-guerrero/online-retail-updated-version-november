import pandas as pd

from online_retail.rfm import assign_segments, build_rfm


def test_build_rfm_uses_latest_snapshot_date():
    df = pd.DataFrame(
        {
            "CustomerID": [1, 1, 2],
            "InvoiceNo": ["A", "A", "B"],
            "InvoiceDate": pd.to_datetime(
                ["2024-01-01", "2024-01-10", "2024-01-05"]
            ),
            "Revenue": [20.0, 30.0, 10.0],
        }
    )

    rfm = build_rfm(df)

    assert rfm.set_index("CustomerID").loc[1, "Recency"] == 0
    assert rfm.set_index("CustomerID").loc[1, "Frequency"] == 1
    assert rfm.set_index("CustomerID").loc[1, "Monetary"] == 50


def test_assign_segments_adds_scores_and_segment():
    rfm = pd.DataFrame(
        {
            "CustomerID": [1, 2, 3],
            "Recency": [1, 30, 100],
            "Frequency": [10, 3, 1],
            "Monetary": [1000, 300, 50],
        }
    )

    segmented = assign_segments(rfm)

    assert set(["RecencyScore", "FrequencyScore", "MonetaryScore", "Segment"]).issubset(
        segmented.columns
    )

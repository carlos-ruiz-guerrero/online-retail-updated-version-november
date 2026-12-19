import pandas as pd
import pytest

from online_retail.data import clean_transactions


def test_clean_transactions_removes_invalid_records():
    df = pd.DataFrame(
        {
            "InvoiceNo": ["100", "101", "C102", "103", "103"],
            "Quantity": [2, 1, 1, -1, 1],
            "InvoiceDate": ["2024-01-01"] * 5,
            "UnitPrice": [10, 0, 5, 5, 0],
            "CustomerID": [1, 2, 3, 4, 5],
        }
    )

    cleaned = clean_transactions(df)

    assert len(cleaned) == 1
    assert cleaned.iloc[0]["Revenue"] == 20
    assert cleaned.iloc[0]["CustomerID"] == 1


def test_clean_transactions_requires_schema():
    with pytest.raises(ValueError, match="Missing required columns"):
        clean_transactions(pd.DataFrame({"InvoiceNo": ["100"]}))

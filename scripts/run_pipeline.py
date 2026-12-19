from pathlib import Path
import sys

from ucimlrepo import fetch_ucirepo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from online_retail.data import clean_transactions
from online_retail.rfm import assign_segments, build_rfm


DATA_DIR = ROOT / "data" / "processed"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    print("Downloading dataset...")
    dataset = fetch_ucirepo(id=352)
    raw = dataset.data.original.copy()
    print(f"Raw records: {len(raw):,}")

    cleaned = clean_transactions(raw)
    transactions_path = DATA_DIR / "online_retail_clean.csv"
    cleaned.to_csv(transactions_path, index=False)
    print(f"Clean records: {len(cleaned):,}")

    rfm = build_rfm(cleaned)
    rfm = assign_segments(rfm)
    rfm_path = DATA_DIR / "customer_rfm.csv"
    rfm.to_csv(rfm_path, index=False)
    print(f"Customer records: {len(rfm):,}")
    print(f"Saved: {transactions_path}")
    print(f"Saved: {rfm_path}")


if __name__ == "__main__":
    main()

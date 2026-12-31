"""Educational, read-only OHLCV CSV analysis. No exchange or order execution."""
import argparse, csv, json, math
from pathlib import Path


def analyze_csv(path: str, close_column: str = "close", window: int = 5) -> dict:
    if window < 2:
        raise ValueError("window must be >= 2")
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    closes = [float(row[close_column]) for row in rows if row.get(close_column)]
    if len(closes) < window:
        raise ValueError(f"Need at least {window} closing prices")
    returns = [(b / a) - 1 for a, b in zip(closes, closes[1:]) if a > 0]
    mean = sum(returns) / len(returns) if returns else 0.0
    variance = sum((x - mean) ** 2 for x in returns) / len(returns) if returns else 0.0
    return {"observations": len(closes), "latest_close": closes[-1],
            "sma": sum(closes[-window:]) / window,
            "mean_period_return_pct": mean * 100,
            "period_return_volatility_pct": math.sqrt(variance) * 100,
            "mode": "historical educational analysis only; not a trading signal"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    p.add_argument("--close-column", default="close")
    p.add_argument("--window", type=int, default=5)
    a = p.parse_args()
    print(json.dumps(analyze_csv(a.csv, a.close_column, a.window), indent=2))


if __name__ == "__main__":
    main()

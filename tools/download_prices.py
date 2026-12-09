"""Download a fresh comparison copy of the frozen Yahoo Finance price windows."""

import argparse
from pathlib import Path

import pandas as pd
import yfinance as yf


def download(tickers, start, end, interval, field):
    frame = yf.download(list(tickers), start=start, end=end, interval=interval,
                        auto_adjust=False, progress=False, threads=False)
    if frame.empty or field not in frame:
        raise ValueError(f"Yahoo returned no {field} for {', '.join(tickers)}.")
    prices = frame[field].reindex(columns=tickers).sort_index()
    prices.index = pd.DatetimeIndex(prices.index).tz_localize(None)
    prices.index.name = "Date"
    frequency = "MS" if interval == "1mo" else "D"
    expected = pd.date_range(start, end, freq=frequency, inclusive="left")
    if not prices.index.equals(expected) or not (prices.gt(0) & prices.lt(float("inf"))).all().all():
        raise ValueError(f"Yahoo returned incomplete or invalid prices for {', '.join(tickers)}.")
    return prices


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path)
    output = parser.parse_args().output_dir
    output.mkdir(parents=True, exist_ok=False)
    core = ("QQQ", "XLE", "EWZ", "LQD", "TLT", "FBMPX")
    monthly = download((*core, "COST"), "2021-10-01", "2026-10-01", "1mo", "Adj Close")
    daily = download(("COST",), "2026-10-28", "2026-10-29", "1d", "Close")
    for name, frame in (
        ("prices.csv", monthly[list(core)]),
        ("cost_monthly_adjusted_close.csv", monthly[["COST"]]),
        ("cost_dcf_close.csv", daily),
    ):
        frame.to_csv(output / name, date_format="%Y-%m-%d", float_format="%.10f")


if __name__ == "__main__":
    main()

"""Taiwan convertible bonds: issuer returns across matched offering milestones."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
import pandas as pd

BUY, SELL = 0.00107, 0.00407

WINDOWS = {"book_window", "bid_window"}


def endpoints(calendar, event):
    window = event.kind in WINDOWS
    buy = calendar.searchsorted(event.date) + (0 if window else 1)
    sell = calendar.searchsorted(event.end, side="right" if window else "left")
    return buy, sell


def measure(market, events):
    calendar = pd.DatetimeIndex(market["cal"])
    lookup = {ticker: j for j, ticker in enumerate(market["ids"])}
    rows = []
    for event in events.drop_duplicates().itertuples():
        if not pd.Timestamp("2016-01-01") <= event.date <= event.end <= calendar[-1]:
            continue
        buy, sell = endpoints(calendar, event)
        j = lookup.get(event.stock_id)
        if j is None or not 0 <= buy < sell < len(calendar):
            continue
        if not market["can_buy_close"][buy, j] or not market["can_sell_open"][sell, j]:
            continue

        # Freeze the benchmark venue at entry, including transfer cases.
        venue = market["venue"][buy, j]
        if venue < 0:
            continue
        start = market["market_close"][buy, venue]
        end = market["market_open"][sell, venue]
        if not (np.isfinite(start) and np.isfinite(end) and min(start, end) > 0):
            continue
        cost = market["closing_price"][buy, j] * (1 + BUY)
        proceeds = market["entry_price"][sell, j] * (1 - SELL)
        net = proceeds / cost - 1
        excess = net - (end / start - 1)
        rows.append((event.kind, sell - buy, net, excess, net > 0))
    return pd.DataFrame(rows, columns=["stage", "sessions", "net", "excess", "win"])


def run(folder):
    events = pd.read_csv(folder / "events.csv", dtype={"stock_id": str},
                         parse_dates=["date", "end"])
    with np.load(folder / "market.npz", allow_pickle=False) as data:
        trades = measure(dict(data), events)
    if trades.empty:
        raise ValueError("No matched events with valid entry and exit prices.")
    return trades.groupby("stage", as_index=False).agg(
        cases=("net", "size"), median_sessions=("sessions", "median"),
        mean_net=("net", "mean"), median_net=("net", "median"),
        median_excess=("excess", "median"), win_rate=("win", "mean"),
    )

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="Directory with prepared research inputs")
    folder = parser.parse_args().data
    if folder is None:
        from demo import example
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as tmp:
            print("Synthetic demo. These are not historical results.")
            example(Path(tmp))
            result = run(Path(tmp))
    else:
        result = run(folder)
    print(result.round(6).to_string(index=False))


if __name__ == "__main__":
    main()


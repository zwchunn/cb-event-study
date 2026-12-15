"""Small artificial offering calendar for an offline smoke test."""
import numpy as np
import pandas as pd


def example(folder):
    days = pd.bdate_range("2024-01-02", periods=30)
    price = np.linspace(100, 108, len(days))[:, None]
    ok = np.ones_like(price, dtype=bool)
    index = np.full((len(days), 2), 100.0)
    np.savez(folder / "market.npz", cal=days.values, ids=["MOCK"],
             venue=np.zeros_like(price, dtype=int), market_open=index,
             market_close=index, closing_price=price, entry_price=price + 0.1,
             can_buy_close=ok, can_sell_open=ok)
    rows = [("effective_book", 0, 7), ("book_window", 7, 9),
            ("book_issue", 9, 18), ("effective_issue", 0, 18)]
    pd.DataFrame([("MOCK", days[i], days[j], k) for k, i, j in rows],
                 columns=["stock_id", "date", "end", "kind"]).to_csv(
        folder / "events.csv", index=False)


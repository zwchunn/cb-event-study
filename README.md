# Taiwan convertible bonds and issuer stock returns

**Which offering milestones coincide with stronger returns in the underlying shares?**

![Median net excess returns by event window](performance.svg)

## Research design

Match ten event windows across board announcements, filings, effectiveness, bookbuilding, auctions and issuance. For transitions buy at the close one trading session after the aligned start date and sell at the open on the aligned endpoint. For bookbuilding and bidding windows buy the first close and sell at the first open after the window ends.

Only pairs with valid prices and executable endpoints are included. Each observation has equal weight. Subtract the corresponding listed or OTC index return measured over the same interval. The venue is fixed at entry.

## Historical event study

The source windows span January 2016 through November 2026 with varying coverage. The 636 matched effective-to-issue observations returned a median 2.16% net and a median 1.46% above the index. The 565 bookbuilding windows had median excess return of -0.19%.

Actual milestone dates are used retrospectively. These figures describe matched events, not portfolio performance. Windows overlap, must not be added together and do not establish that future dates were known. There is no shared capital cap.

## Private input contract

- `events.csv` contains stock_id, date, end and kind. Supply matched issuer milestones from corporate disclosures, regulatory filings and underwriting calendars. Exact duplicate rows are removed.
- Event codes are board_file, file_effective, effective_book, book_window, book_issue, effective_bid, bid_window, bid_open, open_issue and effective_issue. The book_issue and bid_open windows start at the closing date of the respective process.
- `market.npz` contains cal, ids, entry_price (adjusted stock open), closing_price, can_buy_close, can_sell_open, venue, market_open and market_close. The market arrays have two columns for listed and OTC indices. Venue codes are 0 for listed, 1 for OTC and -1 when missing.

## Run locally

Python 3.12 with NumPy and pandas. From this directory:

```bash
python -m pip install -r requirements.txt
python backtest.py
python -m unittest -v
python backtest.py --data /path/to/prepared_inputs
```

The first run generates a small synthetic fixture offline. Only the last command needs local historical inputs. The repository includes aggregate historical results, not licensed TEJ observations. See `demo.py` for concrete array shapes and column names. Calendar dates are sorted trading days, price matrices are session by security, ids and delisting dates are per security, and missing delisting dates use NumPy NaT.

Full costs are 0.057% commission and 0.05% slippage per side, plus 0.30% sell tax. Daily data cannot establish actual auction fills. All displayed results are research simulations.

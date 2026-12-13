import pandas as pd
import yfinance as yf

def get_stock_data(tickers, period="1y", interval="1d"):
    tickers = list(set(t.strip().upper() for t in tickers if t.strip()))

    if not tickers:
        raise ValueError("Enter at least one ticker symbol.")

    data = yf.download(
        tickers,
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=False
    )

    if data.empty:
        raise ValueError("No stock data found. Check ticker symbols.")

    if isinstance(data.columns, pd.MultiIndex):
        prices = data["Close"]
    else:
        prices = data[["Close"]]
        prices.columns = [tickers[0]]

    # Clean and organize data
    prices = prices.dropna(how="all").sort_index()
    prices.columns = prices.columns.str.upper()

    return prices
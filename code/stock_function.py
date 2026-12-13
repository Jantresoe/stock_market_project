import numpy as np
import pandas as pd


def calculate_roi(buy_price: float, current_price: float):
    if buy_price <= 0:
        raise ValueError("Buy price must be greater than zero.")
    return round((current_price - buy_price) / buy_price * 100, 2)


def calculate_dividend_income(shares: float, annual_dividend_per_share: float):
    if shares < 0 or annual_dividend_per_share < 0:
        raise ValueError("Shares and dividend cannot be negative.")
    return round(shares * annual_dividend_per_share, 2)


def calculate_dividend_yield(stock_price: float, annual_dividend_per_share: float):
    if stock_price <= 0:
        raise ValueError("Stock price must be greater than zero.")
    if annual_dividend_per_share < 0:
        raise ValueError("Dividend cannot be negative.")
    return round(annual_dividend_per_share / stock_price * 100, 2)


def calculate_volatility(prices: pd.Series, trading_days: int = 252):
    returns = prices.dropna().pct_change().dropna()
    if len(returns) < 2:
        return float("nan")
    return round(returns.std() * np.sqrt(trading_days) * 100, 2)


def calculate_max_drawdown(prices: pd.Series):
    prices = prices.dropna()
    if prices.empty:
        return float("nan")
    drawdown = prices / prices.cummax() - 1
    return round(drawdown.min() * 100, 2)


def calculate_moving_average(prices: pd.Series, days: int = 50) -> pd.Series:
    if days <= 0:
        raise ValueError("Moving-average window must be positive.")
    return prices.rolling(window=days, min_periods=days).mean()


def calculate_portfolio_value(holdings: dict):
    total = 0.0
    for ticker, holding in holdings.items():
        shares = holding["shares"]
        price = holding["price"]
        if shares < 0 or price < 0:
            raise ValueError(f"Shares and price for {ticker} cannot be negative.")
        total += shares * price
    return round(total, 2)


def compare_companies(price_data: pd.DataFrame):
    rows = []
    for ticker in price_data.columns:
        prices = price_data[ticker].dropna()
        if len(prices) < 2:
            continue
        rows.append({
            "Company": ticker,
            "Starting Price ($)": round(float(prices.iloc[0]), 2),
            "Latest Price ($)": round(float(prices.iloc[-1]), 2),
            "Return (%)": calculate_roi(float(prices.iloc[0]), float(prices.iloc[-1])),
            "Volatility (%)": calculate_volatility(prices),
            "Maximum Drawdown (%)": calculate_max_drawdown(prices),
        })
    if not rows:
        return pd.DataFrame(columns=[
            "Company", "Starting Price ($)", "Latest Price ($)",
            "Return (%)", "Volatility (%)", "Maximum Drawdown (%)"
        ])
    return pd.DataFrame(rows).sort_values("Return (%)", ascending=False).reset_index(drop=True)


def explain_stock(ticker: str, roi: float, volatility: float, drawdown: float):
    if roi > 0:
        performance = f"{ticker} rose {roi:.2f}% over the selected period."
    elif roi < 0:
        performance = f"{ticker} fell {abs(roi):.2f}% over the selected period."
    else:
        performance = f"{ticker} finished near its starting price for the selected period."

    if pd.isna(volatility):
        risk = "There is not enough price history to estimate volatility."
    elif volatility < 15:
        risk = "Its annualized historical price volatility was relatively low."
    elif volatility < 30:
        risk = "Its annualized historical price volatility was moderate."
    else:
        risk = "Its annualized historical price volatility was high."

    decline = (
        f"The largest peak-to-trough decline in this period was {abs(drawdown):.2f}%."
        if not pd.isna(drawdown)
        else "There is not enough price history to calculate a drawdown."
    )
    return " ".join([performance, risk, decline,
                     "These are historical measures, not predictions or investment advice."])

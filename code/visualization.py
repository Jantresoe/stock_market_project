import matplotlib.pyplot as plt
import pandas as pd


def plot_company_performance(price_data: pd.DataFrame):
    data = price_data.ffill().dropna(how="all")
    data = data / data.iloc[0] * 100

    ax = data.plot(figsize=(12, 6))

    ax.axhline(100, linestyle="--", alpha=0.6)
    ax.set_title("Company Performance Comparison")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth of $100 investment")
    ax.grid(True)
    ax.legend(title="Ticker")

    plt.tight_layout()
    return ax

def plot_stock_with_moving_average(prices: pd.Series, ticker: str, moving_average):
    chart = pd.DataFrame({
        "Closing price": prices,
        f"{moving_average}-day moving average": prices.rolling(
            window=moving_average, min_periods=moving_average
        ).mean(),
    })
    ax = chart.plot(figsize=(12, 6), linewidth=1.8)
    ax.set_title(f"{ticker} Price and {moving_average}-Day Moving Average")
    ax.set_xlabel("Date")
    ax.set_ylabel("Adjusted price ($)")
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    return ax

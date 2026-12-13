import sys
from pathlib import Path

import streamlit as st
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent / "code"))

from data_collection import get_stock_data
from stock_function import (
    compare_companies, explain_stock, calculate_dividend_income,
    calculate_dividend_yield, calculate_moving_average
)
from options_function import (
    options_contract_cost, options_break_even, options_profit_loss
)
from visualization import plot_company_performance

st.set_page_config(page_title="Simple Investing Dashboard", layout="wide")
st.title("Simple Investing Dashboard")
st.caption("Turn market data into understandable historical performance and risk information.")

with st.sidebar:
    st.header("Market data")
    ticker_text = st.text_input("Company ticker symbols", "AAPL, MSFT, GOOGL")
    period = st.selectbox("Historical period", ["6mo", "1y", "2y", "5y"], index=1)
    run_analysis = st.button("Analyze companies", type="primary")

if "prices" not in st.session_state:
    st.session_state.prices = None
    st.session_state.tickers = []

if run_analysis:
    tickers = [item.strip().upper() for item in ticker_text.split(",") if item.strip()]
    try:
        with st.spinner("Downloading market data..."):
            st.session_state.prices = get_stock_data(tickers, period=period)
            st.session_state.tickers = tickers
    except Exception as error:
        st.error(f"Could not retrieve stock data: {error}")

prices = st.session_state.prices

if prices is not None and not prices.empty:
    st.subheader("Company performance")
    st.caption("Each company starts at 100, so percentage performance can be compared even when share prices differ.")
    ax = plot_company_performance(prices)
    st.pyplot(ax.figure)
    plt.close(ax.figure)

    report = compare_companies(prices)
    st.subheader("Performance and historical risk")
    st.dataframe(report, use_container_width=True, hide_index=True)

    st.subheader("Plain-English explanations")
    for _, row in report.iterrows():
        with st.expander(row["Company"]):
            st.write(explain_stock(
                row["Company"], row["Return (%)"],
                row["Volatility (%)"], row["Maximum Drawdown (%)"]
            ))

    available = list(prices.columns)
    selected = st.selectbox("Choose a company for detailed analysis", available)
    series = prices[selected].dropna()
    st.metric("Latest adjusted closing price", f"${series.iloc[-1]:,.2f}")
    window = st.slider("Moving-average days", min_value=5, max_value=100, value=20)
    moving_avg = calculate_moving_average(series, window)
    detail_chart = (series.rename("Adjusted close").to_frame()
                    .assign(**{f"{window}-day average": moving_avg}))
    st.line_chart(detail_chart)

    st.subheader("Dividend income calculator")
    col1, col2 = st.columns(2)
    with col1:
        shares = st.number_input("Shares owned", min_value=0.0, value=10.0, step=1.0)
    with col2:
        dividend = st.number_input("Annual dividend per share ($)", min_value=0.0, value=1.0, step=0.1)
    annual_income = calculate_dividend_income(shares, dividend)
    st.metric("Estimated annual dividend income", f"${annual_income:,.2f}")
    if series.iloc[-1] > 0:
        st.caption(f"Illustrative dividend yield at the latest price: {calculate_dividend_yield(series.iloc[-1], dividend):.2f}%")

else:
    st.info("Enter ticker symbols in the sidebar and select **Analyze companies** to begin.")
    st.write("Example tickers: AAPL (Apple), MSFT (Microsoft), GOOGL (Alphabet).")

st.divider()
st.subheader("Options contract calculator")
st.caption("For a purchased call or put held until expiration. Standard contracts usually represent 100 shares.")
c1, c2, c3 = st.columns(3)
with c1:
    option_type = st.selectbox("Option type", ["call", "put"])
    strike = st.number_input("Strike price ($)", min_value=0.01, value=100.0)
with c2:
    premium = st.number_input("Premium per share ($)", min_value=0.0, value=3.0)
    contracts = st.number_input("Number of contracts", min_value=1, value=1, step=1)
with c3:
    expiration_price = st.number_input("Assumed stock price at expiration ($)", min_value=0.0, value=110.0)
    multiplier = st.number_input("Shares per contract", min_value=1, value=100, step=1)

try:
    cost = options_contract_cost(premium, contracts, multiplier)
    breakeven = options_break_even(strike, premium, option_type)
    pnl = options_profit_loss(strike, premium, expiration_price, option_type, contracts, multiplier)
    a, b, c = st.columns(3)
    a.metric("Premium paid / maximum loss", f"${cost:,.2f}")
    b.metric("Break-even at expiration", f"${breakeven:,.2f}")
    c.metric("Estimated expiration profit/loss", f"${pnl:,.2f}")
    if pnl > 0:
        st.success("At the assumed expiration price, this purchased option would have a profit.")
    elif pnl < 0:
        st.warning("At the assumed expiration price, this purchased option would have a loss.")
    else:
        st.info("At the assumed expiration price, this purchased option would break even.")
except ValueError as error:
    st.error(str(error))

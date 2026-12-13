import pandas as pd
import pytest

from stock_function import (
    calculate_roi, calculate_dividend_income, calculate_dividend_yield,
    calculate_volatility, calculate_max_drawdown, calculate_portfolio_value,
    compare_companies
)
from options_function import (
    options_contract_cost, options_break_even, options_profit_loss
)


def test_stock_roi():
    assert calculate_roi(100, 110) == 10.0


def test_dividends():
    assert calculate_dividend_income(10, 2.5) == 25.0
    assert calculate_dividend_yield(100, 2.5) == 2.5


def test_portfolio_value():
    assert calculate_portfolio_value({"AAPL": {"shares": 2, "price": 100}}) == 200.0


def test_options_call():
    assert options_contract_cost(3, 1) == 300.0
    assert options_break_even(100, 3, "call") == 103.0
    assert options_profit_loss(100, 3, 110, "call") == 700.0


def test_options_put():
    assert options_break_even(100, 3, "put") == 97.0
    assert options_profit_loss(100, 3, 90, "put") == 700.0


def test_max_drawdown():
    prices = pd.Series([100, 120, 90, 110])
    assert calculate_max_drawdown(prices) == -25.0


def test_compare_companies():
    prices = pd.DataFrame({
        "AAA": [100, 105, 110],
        "BBB": [100, 95, 90]
    })
    result = compare_companies(prices)
    assert result.iloc[0]["Company"] == "AAA"
    assert result.iloc[0]["Return (%)"] == 10.0


def test_invalid_roi():
    with pytest.raises(ValueError):
        calculate_roi(0, 100)
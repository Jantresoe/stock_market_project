def options_contract_cost(premium: float, contracts: int = 1, multiplier: int = 100) -> float:
    if premium < 0 or contracts <= 0 or multiplier <= 0:
        raise ValueError("Premium cannot be negative; contracts and multiplier must be positive.")
    return round(premium * contracts * multiplier, 2)


def options_break_even(strike_price: float, premium: float, option_type: str) -> float:
    if strike_price <= 0 or premium < 0:
        raise ValueError("Strike must be positive and premium cannot be negative.")
    option_type = option_type.lower()
    if option_type == "call":
        return round(strike_price + premium, 2)
    if option_type == "put":
        return round(strike_price - premium, 2)
    raise ValueError("Option type must be 'call' or 'put'.")


def options_profit_loss(
    strike_price: float,
    premium: float,
    stock_price_at_expiration: float,
    option_type: str,
    contracts: int = 1,
    multiplier: int = 100,
) -> float:
    if strike_price <= 0 or premium < 0 or stock_price_at_expiration < 0:
        raise ValueError("Strike must be positive; premium and stock price cannot be negative.")
    if contracts <= 0 or multiplier <= 0:
        raise ValueError("Contracts and multiplier must be positive.")

    option_type = option_type.lower()
    if option_type == "call":
        intrinsic_value = max(stock_price_at_expiration - strike_price, 0)
    elif option_type == "put":
        intrinsic_value = max(strike_price - stock_price_at_expiration, 0)
    else:
        raise ValueError("Option type must be 'call' or 'put'.")

    return round((intrinsic_value - premium) * contracts * multiplier, 2)


def options_risk_summary(premium: float, contracts: int = 1, multiplier: int = 100) -> dict:
    max_loss = options_contract_cost(premium, contracts, multiplier)
    return {
        "maximum_loss": max_loss,
        "explanation": (
            f"For a purchased option, the maximum loss is the premium paid: "
            f"${max_loss:,.2f}, assuming it is held to expiration."
        ),
    }
"""Annualized return under the intrinsic-value convergence convention."""

from math import isfinite


def implied_annual_return(value_per_share, price, cost_of_equity, horizon_years=5):
    """Assume price converges to intrinsic value over the horizon while
    intrinsic value grows at the cost of equity. Rates are decimals.
    """
    if not all(isfinite(number) for number in (value_per_share, price, cost_of_equity, horizon_years)):
        raise ValueError("Implied-return inputs must be finite.")
    if value_per_share <= 0 or price <= 0 or horizon_years <= 0:
        raise ValueError("Value, price and horizon must be positive.")
    if cost_of_equity <= -1:
        raise ValueError("Cost of equity must exceed -100%.")
    if value_per_share == price:
        return cost_of_equity
    return (1 + cost_of_equity) * (value_per_share / price) ** (1 / horizon_years) - 1

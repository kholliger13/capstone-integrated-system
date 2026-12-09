"""Measure fixed-portfolio return headroom and frozen COST price distances."""

from math import fsum

from investment.satellite import CAP, OBJECTIVE


def return_cushion(portfolio):
    """Return the surplus and uniform cut that brings this mix to the objective."""
    surplus = portfolio["return"] - OBJECTIVE
    return surplus, surplus / fsum(portfolio["weights"].values())


def decision_cushions(portfolios, entries, grid):
    base = entries["scenarios"]["base"]["full"]
    close = entries["market_price"]
    prices = {key: base[key]["highest_cent"] for key in ("hurdle", "optimizer")}
    return {
        "returns": {mode: return_cushion(portfolio) for mode, portfolio in portfolios.items()},
        "prices": {key: (price, (close - price) / close) for key, price in prices.items()},
        "entry_cells": [
            (row["margin"], growth)
            for row in grid["rows"]
            for growth, cell in zip(grid["growths"], row["cells"], strict=True)
            if cell.get("cost_weight") == CAP
        ],
    }

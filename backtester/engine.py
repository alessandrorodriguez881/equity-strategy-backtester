"""Vectorised backtest engine with transaction costs."""
from __future__ import annotations

import pandas as pd


def run_backtest(prices: pd.DataFrame, weights: pd.DataFrame, cost_bps: float = 10.0) -> pd.DataFrame:
    """Simulate a daily-rebalanced portfolio.

    - Asset returns on day t are earned with the weights decided at the close of day t-1.
    - Costs: `cost_bps` basis points charged on turnover (sum of absolute weight changes).

    Returns a DataFrame with columns: gross_return, cost, net_return, equity, turnover.
    """
    weights = weights.reindex(prices.index).fillna(0.0)
    asset_returns = prices.pct_change().fillna(0.0)
    held = weights.shift(1).fillna(0.0)  # no look-ahead
    gross = (held * asset_returns).sum(axis=1)
    turnover = held.diff().abs().sum(axis=1).fillna(held.abs().sum(axis=1))
    cost = turnover * cost_bps / 10_000
    net = gross - cost
    return pd.DataFrame({
        "gross_return": gross,
        "cost": cost,
        "net_return": net,
        "equity": (1 + net).cumprod(),
        "turnover": turnover,
    })

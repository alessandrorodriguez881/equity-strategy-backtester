"""Strategies return TARGET WEIGHTS per date (rows = dates, columns = assets).

Weights computed with information available at the close of day t are only
applied from day t+1 by the engine, so there is no look-ahead bias.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def buy_and_hold(prices: pd.DataFrame) -> pd.DataFrame:
    """Equal weight in every asset that has a price, rebalanced monthly."""
    available = prices.notna().astype(float)
    weights = available.div(available.sum(axis=1), axis=0).fillna(0.0)
    return _monthly(weights)


def sma_crossover(prices: pd.DataFrame, fast: int = 50, slow: int = 200) -> pd.DataFrame:
    """Hold an asset (equal weight) only while its fast moving average is above its slow one."""
    fast_ma = prices.rolling(fast).mean()
    slow_ma = prices.rolling(slow).mean()
    signal = (fast_ma > slow_ma).astype(float)
    n_assets = prices.shape[1]
    return signal / n_assets  # un-invested share stays in cash


def momentum_top_n(prices: pd.DataFrame, lookback: int = 252, skip: int = 21, top_n: int = 3) -> pd.DataFrame:
    """Every month, hold the top-N assets by 12-1 month momentum (equal weight)."""
    momentum = prices.shift(skip) / prices.shift(lookback) - 1
    ranks = momentum.rank(axis=1, ascending=False)
    selected = (ranks <= top_n) & momentum.notna()
    weights = selected.astype(float).div(selected.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    return _monthly(weights)


def _monthly(weights: pd.DataFrame) -> pd.DataFrame:
    """Keep the weights decided on each month's last trading day, hold them until the next month end."""
    month_end = weights.index.to_series().groupby(weights.index.to_period("M")).transform("max")
    is_rebalance = weights.index == month_end.values
    monthly = weights.where(pd.Series(is_rebalance, index=weights.index), other=np.nan)
    return monthly.ffill().fillna(0.0)


STRATEGIES = {
    "buy_and_hold": buy_and_hold,
    "sma_50_200": sma_crossover,
    "momentum_top3": momentum_top_n,
}

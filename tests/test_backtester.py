import numpy as np
import pandas as pd
import pytest

from backtester.data import synthetic_prices
from backtester.engine import run_backtest
from backtester.metrics import cagr, max_drawdown, sharpe
from backtester.strategies import buy_and_hold, momentum_top_n, sma_crossover


def test_no_lookahead():
    """A weight set on day t must not earn day t's return."""
    idx = pd.bdate_range("2020-01-01", periods=4)
    prices = pd.DataFrame({"A": [100, 110, 121, 121]}, index=idx)
    weights = pd.DataFrame({"A": [0, 1, 1, 1]}, index=idx, dtype=float)
    res = run_backtest(prices, weights, cost_bps=0)
    # Invested from the close of day 1, so the +10% of day 1 is NOT earned, day 2's +10% is.
    assert res["gross_return"].tolist() == pytest.approx([0, 0, 0.10, 0])


def test_full_investment_matches_asset():
    prices = synthetic_prices(n_assets=1, n_days=300)
    weights = pd.DataFrame(1.0, index=prices.index, columns=prices.columns)
    res = run_backtest(prices, weights, cost_bps=0)
    expected = prices.iloc[-1, 0] / prices.iloc[0, 0]  # invested from the close of day 0
    assert res["equity"].iloc[-1] == pytest.approx(expected)


def test_costs_reduce_returns():
    prices = synthetic_prices()
    w = momentum_top_n(prices)
    assert run_backtest(prices, w, 50)["equity"].iloc[-1] < run_backtest(prices, w, 0)["equity"].iloc[-1]


@pytest.mark.parametrize("strategy", [buy_and_hold, sma_crossover, momentum_top_n])
def test_weights_are_valid(strategy):
    w = strategy(synthetic_prices())
    assert (w >= 0).all().all()
    assert (w.sum(axis=1) <= 1 + 1e-9).all()


def test_metrics_known_values():
    flat = pd.Series([0.0] * 252)
    assert cagr(flat) == pytest.approx(0)
    assert max_drawdown(pd.Series([0.10, -0.50, 0.0])) == pytest.approx(-0.5)
    assert np.isnan(sharpe(flat))

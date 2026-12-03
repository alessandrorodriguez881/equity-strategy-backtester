"""Standard performance metrics from a series of daily returns."""
from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def cagr(returns: pd.Series) -> float:
    equity = (1 + returns).prod()
    years = len(returns) / TRADING_DAYS
    return equity ** (1 / years) - 1 if years > 0 else np.nan


def annual_volatility(returns: pd.Series) -> float:
    return returns.std() * np.sqrt(TRADING_DAYS)


def sharpe(returns: pd.Series, risk_free: float = 0.0) -> float:
    excess = returns - risk_free / TRADING_DAYS
    vol = excess.std()
    return excess.mean() / vol * np.sqrt(TRADING_DAYS) if vol > 0 else np.nan


def max_drawdown(returns: pd.Series) -> float:
    equity = (1 + returns).cumprod()
    return (equity / equity.cummax() - 1).min()


def summary(returns: pd.Series, risk_free: float = 0.0) -> dict:
    mdd = max_drawdown(returns)
    growth = cagr(returns)
    return {
        "CAGR": growth,
        "Volatility": annual_volatility(returns),
        "Sharpe": sharpe(returns, risk_free),
        "Max drawdown": mdd,
        "Calmar": growth / abs(mdd) if mdd < 0 else np.nan,
        "% positive days": (returns > 0).mean(),
    }

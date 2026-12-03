"""Price data loading (Yahoo Finance via yfinance) with a local CSV cache."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

UNIVERSES = {
    # Large Spanish companies (Bolsa de Madrid tickers on Yahoo Finance)
    "ibex": {
        "tickers": ["SAN.MC", "BBVA.MC", "ITX.MC", "IBE.MC", "TEF.MC", "REP.MC", "AMS.MC",
                    "FER.MC", "CABK.MC", "ACS.MC", "AENA.MC", "ELE.MC", "NTGY.MC", "GRF.MC", "MAP.MC"],
        "benchmark": "^IBEX",
    },
    # US sector ETFs (S&P 500 sectors)
    "us_sectors": {
        "tickers": ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU", "XLRE", "XLC"],
        "benchmark": "SPY",
    },
}

CACHE_DIR = Path(__file__).resolve().parent.parent / "data"


def load_prices(tickers: list[str], start: str, end: str | None = None, use_cache: bool = True) -> pd.DataFrame:
    """Return a DataFrame of daily adjusted close prices (columns = tickers)."""
    CACHE_DIR.mkdir(exist_ok=True)
    key = f"{'_'.join(sorted(t.replace('^', '') for t in tickers))}_{start}_{end or 'today'}"
    cache_file = CACHE_DIR / f"{hashlib.md5(key.encode()).hexdigest()[:12]}.csv"
    if use_cache and cache_file.exists():
        return pd.read_csv(cache_file, index_col=0, parse_dates=True)

    import yfinance as yf  # imported lazily so tests run offline

    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    prices = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]].rename(columns={"Close": tickers[0]})
    prices = prices.dropna(how="all").ffill()
    prices.to_csv(cache_file)
    return prices


def synthetic_prices(n_assets: int = 5, n_days: int = 1500, seed: int = 0) -> pd.DataFrame:
    """Random-walk prices for offline tests and demos."""
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2018-01-01", periods=n_days)
    drifts = rng.normal(0.0003, 0.0002, n_assets)
    rets = rng.normal(drifts, 0.015, size=(n_days, n_assets))
    prices = 100 * np.exp(np.cumsum(rets, axis=0))
    return pd.DataFrame(prices, index=dates, columns=[f"ASSET{i}" for i in range(n_assets)])

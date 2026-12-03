"""Command-line entry point.

Examples:
    python main.py --universe ibex --start 2015-01-01
    python main.py --universe us_sectors --start 2012-01-01 --cost-bps 5
    python main.py --demo            # offline, synthetic data
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from backtester.data import UNIVERSES, load_prices, synthetic_prices
from backtester.engine import run_backtest
from backtester.metrics import summary
from backtester.report import save_report
from backtester.strategies import STRATEGIES


def main() -> None:
    parser = argparse.ArgumentParser(description="Backtest simple rule-based equity strategies.")
    parser.add_argument("--universe", choices=list(UNIVERSES), default="ibex")
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default=None)
    parser.add_argument("--cost-bps", type=float, default=10.0, help="Transaction cost per unit of turnover, in basis points")
    parser.add_argument("--signal-strategy", choices=list(STRATEGIES), default="momentum_top3",
                        help="Strategy whose latest target weights are reported as 'today's signals'")
    parser.add_argument("--demo", action="store_true", help="Use synthetic prices (no internet needed)")
    parser.add_argument("--out", default="results")
    args = parser.parse_args()

    if args.demo:
        prices, benchmark, label = synthetic_prices(), None, "Synthetic demo"
    else:
        uni = UNIVERSES[args.universe]
        data = load_prices(uni["tickers"] + [uni["benchmark"]], args.start, args.end)
        benchmark = data[uni["benchmark"]].pct_change().fillna(0.0)
        prices = data[uni["tickers"]].dropna(axis=1, how="all")
        label = f"{args.universe} universe, {prices.index[0]:%Y-%m-%d} to {prices.index[-1]:%Y-%m-%d}"

    results, rows = {}, {}
    for name, strategy in STRATEGIES.items():
        res = run_backtest(prices, strategy(prices), cost_bps=args.cost_bps)
        results[name] = res
        rows[name] = summary(res["net_return"])
    if benchmark is not None:
        bench = pd.DataFrame({"net_return": benchmark, "equity": (1 + benchmark).cumprod()})
        results["benchmark"] = bench
        rows["benchmark"] = summary(benchmark)

    table = pd.DataFrame(rows).T
    signals = STRATEGIES[args.signal_strategy](prices).iloc[-1]
    out_dir = Path(args.out) / ("demo" if args.demo else args.universe)
    report = save_report(results, table, signals, out_dir, f"Strategy backtest — {label}")

    with pd.option_context("display.float_format", "{:.3f}".format):
        print(table)
    print(f"\nLatest '{args.signal_strategy}' signals:\n{signals[signals > 0].round(3)}")
    print(f"\nReport written to {report}")


if __name__ == "__main__":
    main()

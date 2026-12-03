# Equity strategy backtester

A small, transparent Python backtester for rule-based equity strategies. It tests them on real market data, compares them with a benchmark and prints the latest target weights ("signals").

**In one line:** momentum beat buy-and-hold on Spanish large caps (Sharpe 0.91 vs 0.71, 2015–2026), but trailed the S&P 500 on US sector ETFs (0.73 vs 0.89, 2016–2026).

> Educational project, not investment advice. It sends no orders: it only outputs target weights.

## Results
Net of 10 bp transaction costs. Run on 8 October 2026.

### Spanish large caps, 2015–2026

| Strategy | CAGR | Volatility | Sharpe | Max drawdown |
|---|---|---|---|---|
| Buy & hold | 12.0% | 18.6% | 0.71 | −41.3% |
| SMA 50/200 | 7.8% | 10.3% | 0.78 | −22.9% |
| **Momentum top-3** | **17.3%** | 19.8% | **0.91** | −31.3% |
| IBEX 35 (price index) | 5.2% | 19.0% | 0.36 | −48.5% |

![Spain: equity and drawdown](results/ibex/equity_drawdown.png)

### US sector ETFs, 2016–2026

| Strategy | CAGR | Volatility | Sharpe | Max drawdown |
|---|---|---|---|---|
| Buy & hold | 13.0% | 16.5% | 0.82 | −36.3% |
| SMA 50/200 | 6.1% | 11.4% | 0.58 | −30.7% |
| Momentum top-3 | 12.0% | 17.6% | 0.73 | −31.5% |
| **S&P 500 ETF (SPY)** | **15.2%** | 17.7% | **0.89** | −33.7% |

![US sectors: equity and drawdown](results/us_sectors/equity_drawdown.png)

The strategy that won in Spain lost to a passive index in the US. That is the main lesson: never trust a single backtest.

## What it does
- Downloads daily adjusted prices from Yahoo Finance (`yfinance`) and caches them locally.
- Runs three strategies:
  - **Buy & hold:** equal weight, rebalanced monthly.
  - **SMA 50/200 crossover:** holds an asset only while its 50-day moving average is above its 200-day average.
  - **Momentum top-3:** each month, holds the 3 assets with the best 12-1 month return.
- Applies **transaction costs** (10 bp per unit of turnover by default).
- Avoids **look-ahead bias**: weights decided at the close of day *t* are applied from day *t+1*.
- Reports CAGR, volatility, Sharpe ratio, maximum drawdown and Calmar ratio, with an equity and drawdown chart.
- Prints the latest target weights of the chosen strategy.

## Quick start
```bash
pip install -r requirements.txt
python main.py --universe ibex --start 2015-01-01        # 15 large Spanish companies vs the IBEX 35
python main.py --universe us_sectors --start 2016-01-01  # 11 US sector ETFs vs SPY
python main.py --demo                                    # offline, with synthetic data
python -m pytest -q                                      # unit tests
```
Each run writes `results/<universe>/REPORT.md`, `metrics.csv` and `equity_drawdown.png`.

## Limitations
- **Survivorship bias:** the Spanish universe is today's large companies, which flatters past performance.
- **Benchmark mismatch:** the IBEX 35 index excludes dividends, while the strategies use dividend-adjusted prices, so the gap against that index is overstated.
- Small universes, no taxes, a simple cost model and one data source (Yahoo Finance). The parameters were not tuned out of sample.

## What I learned
- How look-ahead bias and transaction costs change backtest results.
- Why a strategy that looks great in one market can lose to a passive index in another.
- To compare risk-adjusted results (Sharpe ratio, drawdown), not only returns.

## Project structure
```
backtester/   data.py · strategies.py · engine.py · metrics.py · report.py
tests/        unit tests: look-ahead, costs, metrics, valid weights
main.py       command-line entry point
results/      reports and charts of the runs above
```

## Author
Alessandro Lair, Business Administration and Data Science student at CUNEF Universidad, Madrid · [LinkedIn](https://www.linkedin.com/in/alessandro-lair)

MIT License.

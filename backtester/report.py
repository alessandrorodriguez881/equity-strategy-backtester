"""Charts and a Markdown report."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def save_report(results: dict[str, pd.DataFrame], table: pd.DataFrame, signals: pd.Series,
                out_dir: Path, title: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 7), sharex=True, gridspec_kw={"height_ratios": [3, 1.3]})
    for name, res in results.items():
        ax1.plot(res.index, res["equity"], label=name, linewidth=1.4)
        dd = res["equity"] / res["equity"].cummax() - 1
        ax2.plot(dd.index, dd * 100, linewidth=1)
    ax1.set_title(title)
    ax1.set_ylabel("Growth of 1")
    ax1.legend(frameon=False)
    ax1.grid(alpha=0.3)
    ax2.set_ylabel("Drawdown (%)")
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    chart = out_dir / "equity_drawdown.png"
    fig.savefig(chart, dpi=150)
    plt.close(fig)

    table.to_csv(out_dir / "metrics.csv")
    fmt = table.copy()
    for col in ["CAGR", "Volatility", "Max drawdown", "% positive days"]:
        fmt[col] = (fmt[col] * 100).map("{:.1f}%".format)
    for col in ["Sharpe", "Calmar"]:
        fmt[col] = fmt[col].map("{:.2f}".format)

    lines = [
        f"# {title}",
        "",
        "Educational backtest — past performance does not predict future results. Not investment advice.",
        "",
        "## Performance (net of transaction costs)",
        "",
        fmt.to_markdown(),
        "",
        "![Equity and drawdown](equity_drawdown.png)",
        "",
        "## Latest signals (target weights at the last close)",
        "",
        signals[signals > 0].sort_values(ascending=False).map("{:.1%}".format).to_frame("weight").to_markdown()
        if (signals > 0).any() else "_No positions — the strategy is fully in cash._",
        "",
    ]
    report = out_dir / "REPORT.md"
    report.write_text("\n".join(lines), encoding="utf-8")
    return report

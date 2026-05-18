"""Backtest runner — thin wrapper around vectorbt's Portfolio.from_signals."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd
import vectorbt as vbt

from openquant.strategy.base import Strategy


@dataclass
class BacktestResult:
    total_return: float
    sharpe: float
    max_drawdown: float
    win_rate: float
    n_trades: int
    portfolio: Any  # vectorbt Portfolio — full access for users who want to dig in

    def summary(self) -> str:
        return (
            f"Total Return: {self.total_return:.2%}\n"
            f"Sharpe Ratio: {self.sharpe:.2f}\n"
            f"Max Drawdown: {self.max_drawdown:.2%}\n"
            f"Win Rate:     {self.win_rate:.2%}\n"
            f"# Trades:     {self.n_trades}"
        )

    def to_dict(self) -> dict[str, float | int]:
        return {
            "total_return": float(self.total_return),
            "sharpe": float(self.sharpe),
            "max_drawdown": float(self.max_drawdown),
            "win_rate": float(self.win_rate),
            "n_trades": int(self.n_trades),
        }


def run_backtest(
    strategy: Strategy,
    ohlcv: pd.DataFrame,
    init_cash: float = 10_000,
    fees: float = 0.001,
    slippage: float = 0.0,
) -> BacktestResult:
    """Run ``strategy`` on ``ohlcv`` and return a structured result."""
    entries, exits = strategy.generate_signals(ohlcv)
    portfolio = vbt.Portfolio.from_signals(
        close=ohlcv["close"],
        entries=entries.fillna(False),
        exits=exits.fillna(False),
        init_cash=init_cash,
        fees=fees,
        slippage=slippage,
    )

    trades = portfolio.trades
    win_rate = float(trades.win_rate()) if trades.count() > 0 else 0.0

    return BacktestResult(
        total_return=float(portfolio.total_return()),
        sharpe=float(portfolio.sharpe_ratio()),
        max_drawdown=float(portfolio.max_drawdown()),
        win_rate=win_rate,
        n_trades=int(trades.count()),
        portfolio=portfolio,
    )

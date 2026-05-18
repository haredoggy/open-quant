"""Smoke tests — no network required."""

from __future__ import annotations

import numpy as np
import pandas as pd

from openquant.backtest.runner import run_backtest
from openquant.strategy import Strategy


class AlwaysIn(Strategy):
    """Buy on bar 1, never exit — used to sanity-check the backtest plumbing."""

    def generate_signals(self, ohlcv):
        entries = pd.Series(False, index=ohlcv.index)
        exits = pd.Series(False, index=ohlcv.index)
        entries.iloc[1] = True
        return entries, exits


def _synthetic_ohlcv(n: int = 500) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    returns = rng.normal(loc=0.0005, scale=0.01, size=n)
    close = 100 * np.exp(np.cumsum(returns))
    idx = pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame(
        {
            "open": close,
            "high": close * 1.001,
            "low": close * 0.999,
            "close": close,
            "volume": rng.uniform(1, 100, size=n),
        },
        index=idx,
    )


def test_strategy_subclass_default_name() -> None:
    assert AlwaysIn.name == "AlwaysIn"


def test_run_backtest_returns_structured_result() -> None:
    ohlcv = _synthetic_ohlcv()
    result = run_backtest(AlwaysIn(), ohlcv, init_cash=10_000, fees=0.0)
    assert result.n_trades >= 1
    d = result.to_dict()
    assert {"total_return", "sharpe", "max_drawdown", "win_rate", "n_trades"} <= d.keys()

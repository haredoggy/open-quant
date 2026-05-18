"""Classic EMA crossover: go long when fast EMA crosses above slow EMA, exit on the reverse cross.

Indicators are computed inline with pandas. M2 will introduce reusable indicator wrappers.
"""

from __future__ import annotations

import pandas as pd

from openquant.strategy import Strategy


def ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(span=length, adjust=False).mean()


class EMACrossover(Strategy):
    def __init__(self, fast: int = 12, slow: int = 26) -> None:
        if fast >= slow:
            raise ValueError("fast EMA length must be less than slow EMA length")
        self.fast = fast
        self.slow = slow

    def generate_signals(self, ohlcv: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        close = ohlcv["close"]
        fast = ema(close, self.fast)
        slow = ema(close, self.slow)

        crossed_up = (fast > slow) & (fast.shift(1) <= slow.shift(1))
        crossed_down = (fast < slow) & (fast.shift(1) >= slow.shift(1))

        return crossed_up.fillna(False), crossed_down.fillna(False)


strategy = EMACrossover()

"""Strategy base class."""

from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Strategy(ABC):
    """Minimal strategy interface.

    Subclasses implement :meth:`generate_signals` returning two boolean Series
    aligned to the OHLCV index: one for entries, one for exits.
    """

    name: str = ""

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not cls.name:
            cls.name = cls.__name__

    @abstractmethod
    def generate_signals(self, ohlcv: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        """Return ``(entries, exits)`` boolean Series indexed like ``ohlcv``."""

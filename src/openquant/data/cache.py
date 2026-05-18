"""Local parquet cache for OHLCV data."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

from openquant.data.ccxt_source import fetch_ohlcv


def _default_cache_dir() -> Path:
    override = os.environ.get("OPENQUANT_CACHE_DIR")
    if override:
        return Path(override)
    return Path.home() / ".openquant" / "cache"


def cache_key(exchange: str, symbol: str, timeframe: str, since: str | None) -> str:
    safe_symbol = symbol.replace("/", "-")
    return f"{exchange}_{safe_symbol}_{timeframe}_{since or 'recent'}.parquet"


def load_or_fetch(
    exchange: str,
    symbol: str,
    timeframe: str,
    since: str | None = None,
    cache_dir: Path | None = None,
    refresh: bool = False,
) -> pd.DataFrame:
    """Return cached OHLCV if present, otherwise fetch and persist."""
    cache_dir = cache_dir or _default_cache_dir()
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / cache_key(exchange, symbol, timeframe, since)

    if path.exists() and not refresh:
        return pd.read_parquet(path)

    df = fetch_ohlcv(exchange, symbol, timeframe, since=since)
    df.to_parquet(path)
    return df

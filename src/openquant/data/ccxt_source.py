"""Fetch OHLCV bars from any ccxt-supported exchange, with pagination."""

from __future__ import annotations

from datetime import datetime, timezone

import ccxt
import pandas as pd

OHLCV_COLUMNS = ["timestamp", "open", "high", "low", "close", "volume"]


def _to_ms(iso_date: str) -> int:
    return int(datetime.fromisoformat(iso_date).replace(tzinfo=timezone.utc).timestamp() * 1000)


def fetch_ohlcv(
    exchange_id: str,
    symbol: str,
    timeframe: str = "1h",
    since: str | None = None,
    limit: int | None = None,
    page_size: int = 1000,
) -> pd.DataFrame:
    """Fetch paginated OHLCV bars and return a UTC-indexed DataFrame.

    Args:
        exchange_id: ccxt exchange id, e.g. ``"binance"``, ``"okx"``, ``"bybit"``.
        symbol: trading pair in ccxt format, e.g. ``"BTC/USDT"``.
        timeframe: e.g. ``"1m"``, ``"5m"``, ``"1h"``, ``"4h"``, ``"1d"``.
        since: ISO date string ``"YYYY-MM-DD"``; if None, fetches the most recent ``page_size`` bars.
        limit: optional cap on total bars returned.
        page_size: bars per ccxt call (most exchanges cap around 1000).
    """
    exchange_cls = getattr(ccxt, exchange_id, None)
    if exchange_cls is None:
        raise ValueError(f"Unknown ccxt exchange: {exchange_id}")

    exchange = exchange_cls({"enableRateLimit": True})
    timeframe_ms = exchange.parse_timeframe(timeframe) * 1000
    now_ms = exchange.milliseconds()
    cursor_ms = _to_ms(since) if since else now_ms - timeframe_ms * page_size

    all_bars: list[list] = []
    while True:
        bars = exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=cursor_ms, limit=page_size)
        if not bars:
            break
        all_bars.extend(bars)
        last_ts = bars[-1][0]
        cursor_ms = last_ts + timeframe_ms
        if limit is not None and len(all_bars) >= limit:
            all_bars = all_bars[:limit]
            break
        if cursor_ms >= now_ms:
            break
        if len(bars) < page_size:
            break

    df = pd.DataFrame(all_bars, columns=OHLCV_COLUMNS)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.drop_duplicates(subset="timestamp").set_index("timestamp").sort_index()
    return df

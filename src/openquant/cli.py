"""OpenQuant CLI entry point."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import typer

from openquant import __version__
from openquant.backtest.runner import run_backtest
from openquant.data.cache import load_or_fetch
from openquant.strategy.base import Strategy

app = typer.Typer(
    help="OpenQuant: agent-native quant trading toolkit.",
    no_args_is_help=True,
    add_completion=False,
)


def _load_strategy(strategy_path: str) -> Strategy:
    path = Path(strategy_path).expanduser().resolve()
    if not path.exists():
        raise typer.BadParameter(f"Strategy file not found: {path}")

    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise typer.BadParameter(f"Could not import strategy file: {path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    strategy = getattr(module, "strategy", None)
    if strategy is None:
        raise typer.BadParameter(
            f"{path.name} must define a top-level `strategy` instance "
            f"(an instance of openquant.Strategy)."
        )
    if not isinstance(strategy, Strategy):
        raise typer.BadParameter(
            f"`strategy` in {path.name} must be an instance of openquant.Strategy, "
            f"got {type(strategy).__name__}."
        )
    return strategy


@app.command()
def backtest(
    strategy_path: str = typer.Argument(..., help="Path to a strategy .py file."),
    symbol: str = typer.Option("BTC/USDT", "--symbol", "-s", help="Trading pair."),
    timeframe: str = typer.Option("1h", "--timeframe", "-t", help="OHLCV timeframe."),
    exchange: str = typer.Option("binance", "--exchange", "-e", help="ccxt exchange id."),
    since: str = typer.Option("2024-01-01", "--since", help="Start date (ISO YYYY-MM-DD)."),
    cash: float = typer.Option(10_000.0, "--cash", help="Initial cash."),
    fees: float = typer.Option(0.001, "--fees", help="Per-trade fee (fraction, 0.001 = 10 bps)."),
    refresh: bool = typer.Option(False, "--refresh", help="Force re-fetch of cached OHLCV."),
) -> None:
    """Backtest a strategy against historical OHLCV data."""
    typer.echo(f"Loading strategy from {strategy_path}...")
    strategy = _load_strategy(strategy_path)

    typer.echo(f"Fetching {exchange} {symbol} {timeframe} since {since}...")
    ohlcv = load_or_fetch(exchange, symbol, timeframe, since=since, refresh=refresh)
    if ohlcv.empty:
        typer.secho("No OHLCV data returned. Check your symbol / exchange / since.", fg="red")
        raise typer.Exit(code=1)
    typer.echo(f"Got {len(ohlcv)} bars from {ohlcv.index[0]} to {ohlcv.index[-1]}")

    typer.echo("Running backtest...")
    result = run_backtest(strategy, ohlcv, init_cash=cash, fees=fees)
    typer.echo("\n" + result.summary())


@app.command()
def version() -> None:
    """Print the installed openquant version."""
    typer.echo(__version__)


if __name__ == "__main__":
    app()

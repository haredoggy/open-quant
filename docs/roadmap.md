# Roadmap

OpenQuant grows in runnable increments. Each milestone ships something a user can clone and use end-to-end.

## M1 — Backtest engine (current)

- [x] `ccxt` OHLCV ingestion with local parquet cache
- [x] `Strategy` base class
- [x] `vectorbt`-backed `run_backtest()` returning Sharpe / MaxDD / WinRate
- [x] `openquant backtest <strategy.py>` CLI
- [x] EMA-crossover example strategy
- [x] Synthetic-data smoke tests (no network)

## M2 — Strategy & indicator library

- [ ] First-class indicator wrappers (EMA, RSI, MACD, Bollinger, ATR) on top of `pandas-ta`
- [ ] Signal primitives (crossover, threshold, breakout) so strategies stay declarative
- [ ] Risk module: fixed-fractional sizing, max position, stop-loss / take-profit
- [ ] Second example: RSI mean-reversion
- [ ] Parameter sweep / grid search helper (vectorbt makes this cheap)

## M3 — MCP server

- [ ] `openquant mcp` launches a stdio MCP server
- [ ] Tools: `list_exchanges`, `fetch_ohlcv`, `list_strategies`, `run_backtest`, `optimize`
- [ ] Docs for adding to Claude Code / Cursor MCP config
- [ ] Auth-token gating for the HTTP transport variant

## M4 — Live & paper trading

- [ ] `PaperTrader` that streams bars and simulates fills
- [ ] Binance testnet adapter (REST + websocket)
- [ ] Position / risk controls in the live loop
- [ ] Webhook + Telegram alert sinks
- [ ] Audit log of every order / fill / signal

## Later (post-v1)

- US stocks via Alpaca adapter
- Multi-agent workflow scaffolding (research / strategy / execution agents as separate processes)
- Vector store for strategy knowledge base
- CI/CD templates for deploying live bots

# OpenQuant

> Agent-native quant trading toolkit. Clone, install, run a backtest in 5 minutes.

OpenQuant is an open-source starter template for solo quant traders and AI-agent developers. It gives you a clean Python pipeline (**data → indicator → signal → strategy → backtest → live**) with a first-class MCP surface so any LLM agent (Claude Code, Cursor, Codex) can drive the engine directly.

Inspired by the closed-source QuantDinger architecture, but **fully open and runnable**.

## Quickstart

```bash
git clone https://github.com/qntrade/openquant
cd openquant
pip install -e .

openquant backtest examples/strategies/ema_crossover.py \
    --symbol BTC/USDT \
    --timeframe 1h \
    --since 2024-01-01
```

Expected output:

```
Loading strategy from examples/strategies/ema_crossover.py...
Fetching binance BTC/USDT 1h since 2024-01-01...
Got 11231 bars from 2024-01-01 00:00:00+00:00 to 2025-...
Running backtest...

Total Return: 42.18%
Sharpe Ratio: 1.65
Max Drawdown: 18.32%
Win Rate:     58.40%
# Trades:     47
```

## Architecture (v0.1)

```
+----------------------------------------------------------+
|  Agent layer (MCP)                       coming in M3    |
+----------------------------------------------------------+
+------------+  +------------+  +------------+  +----------+
|   data/    |->| indicators |->|  strategy/ |->| backtest |
|   (ccxt)   |  |(pandas-ta) |  |   (base)   |  |  (vbt)   |
+------------+  +------------+  +------------+  +----------+
                                                     |
                                          +----------v---------+
                                          |  execution/        |
                                          |  paper + testnet   |  coming in M4
                                          +--------------------+
```

## Roadmap

- [x] **M1** Data layer + vectorbt-backed backtest engine + CLI
- [ ] **M2** Indicator/signal/strategy abstractions + example library
- [ ] **M3** MCP server — drive the engine from any AI agent
- [ ] **M4** Paper trader + Binance testnet live execution

## Writing your own strategy

Drop a `.py` file anywhere with a top-level `strategy` instance:

```python
# my_strategy.py
import pandas as pd
from openquant.strategy import Strategy


def rsi(close: pd.Series, length: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / length, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / length, adjust=False).mean()
    rs = gain / loss
    return 100 - 100 / (1 + rs)


class RSIMeanReversion(Strategy):
    def generate_signals(self, ohlcv):
        r = rsi(ohlcv["close"], length=14)
        return r < 30, r > 70


strategy = RSIMeanReversion()
```

> M2 will ship reusable indicator wrappers so strategies don't need to inline math.

Then:

```bash
openquant backtest my_strategy.py --symbol ETH/USDT
```

## Caching

Fetched OHLCV is cached to `~/.openquant/cache/` as parquet. Re-runs are instant. Pass `--refresh` to force a fresh fetch.

## License

MIT — see [LICENSE](LICENSE).

"""Configuration for funding-rate research.

Strategy-specific knobs (RSI, EMA, Hurst) have been removed. What remains:
cost assumptions, position-sizing convention used by the backtest harness,
and data/logging paths.

IS/OOS date convention carried from the price-signal project:
  IS  : 2024-01-01 to 2024-12-31  (tune on this only)
  OOS : 2025-01-01 onward          (one shot, no re-tuning after seeing results)
"""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    # ---- Trading universe (placeholder — update for funding-rate instruments) ----
    symbols: tuple = ("BTC/USD", "ETH/USD")

    # ---- Backtest conventions ----
    starting_equity_usd: float = 100.0
    max_position_pct: float = 0.20       # fraction of equity per position
    bar_timeframe_minutes: int = 60      # hourly bars

    # ---- Execution cost assumptions ----
    taker_fee_pct: float = 0.0025        # 0.25% taker fee
    maker_fee_pct: float = 0.0015        # 0.15% maker fee
    slippage_bps: float = 5.0            # 5 bps backtest slippage

    # ---- Logging ----
    db_path: Path = Path("research.db")


CONFIG = Config()

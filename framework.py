"""Base classes for signal research.

Extracted from the Alpaca price-signal project. Copy and subclass Signal/Strategy
for each new signal hypothesis. The four price-only implementations (RSI,
TrendFollowDualEMA, RegimeSwitchingFractal R/S and DFA) are not included here —
they were falsified; see that project's README for results.
"""
from dataclasses import dataclass
from typing import Literal, Optional

import pandas as pd


Action = Literal["buy", "sell", "hold"]


@dataclass
class Signal:
    action: Action
    reason: str
    stop_price: Optional[float] = None
    take_profit_price: Optional[float] = None


class Strategy:
    """Abstract base. Subclass and implement decide()."""
    name: str = "abstract"

    def decide(self, bars: pd.DataFrame, position: Optional[dict]) -> Signal:
        raise NotImplementedError

    def params(self) -> dict:
        return {}

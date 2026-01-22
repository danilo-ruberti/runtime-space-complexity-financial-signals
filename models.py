"""
Models module defining core data structures and strategy interface.

This module contains:
- MarketDataPoint: Frozen dataclass representing a single market data point
- Strategy: Abstract base class for trading strategies
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MarketDataPoint:
    """
    Immutable dataclass representing a single market data point.
    
    Attributes:
        timestamp: DateTime of the market data point
        symbol: Stock symbol (e.g., 'AAPL')
        price: Closing price at this timestamp
    
    Space Complexity: O(1) per instance
    Immutability ensures thread-safety and prevents accidental mutations.
    """
    timestamp: datetime
    symbol: str
    price: float


class Strategy(ABC):
    """
    Abstract base class for trading strategies.
    
    All strategies must implement generate_signals which takes a single
    market data point and returns a list of trading signals.
    """
    
    @abstractmethod
    def generate_signals(self, tick: MarketDataPoint) -> list:
        """
        Generate trading signals based on the current market data point.
        
        Args:
            tick: Current market data point
            
        Returns:
            List of trading signals (e.g., ['BUY'], ['SELL'], ['HOLD'])
        """
        pass
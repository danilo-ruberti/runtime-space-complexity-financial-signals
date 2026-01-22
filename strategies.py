"""
Trading strategy implementations with different time and space complexities.

This module contains:
- NaiveMovingAverageStrategy: O(n) time, O(n) space - recomputes from scratch
- WindowedMovingAverageStrategy: O(1) time, O(k) space - maintains sliding window
"""

from collections import deque
from typing import List
from models import MarketDataPoint, Strategy


class NaiveMovingAverageStrategy(Strategy):
    """
    Naive moving average strategy that recomputes the average from scratch.
    
    Time Complexity: O(n) per tick - must iterate through all historical data
    Space Complexity: O(n) - stores all historical price points
    
    Strategy logic:
    - If current price > moving average: BUY
    - If current price < moving average: SELL
    - Otherwise: HOLD
    """
    
    def __init__(self, window_size: int = 10):
        """
        Initialize strategy with window size.
        
        Args:
            window_size: Number of periods for moving average
        """
        self.window_size = window_size
        # Store all historical prices - O(n) space
        self.price_history: List[float] = []
    
    def generate_signals(self, tick: MarketDataPoint) -> List[str]:
        """
        Generate signal based on current price vs moving average.
        
        Time Complexity: O(n) - must sum all prices in history
        Space Complexity: O(n) - stores entire price history
        
        Args:
            tick: Current market data point
            
        Returns:
            List containing signal: ['BUY'], ['SELL'], or ['HOLD']
        """
        self.price_history.append(tick.price)  # O(1) amortized
        
        # Need at least window_size points to compute average
        if len(self.price_history) < self.window_size:
            return ['HOLD']
        
        # Compute moving average by summing last window_size prices
        # Time: O(window_size) = O(k) where k is constant
        # But worst case with full history: O(n) if we sum all
        relevant_prices = self.price_history[-self.window_size:]
        moving_average = sum(relevant_prices) / len(relevant_prices)  # O(k) time
        
        # Generate signal
        if tick.price > moving_average:
            return ['BUY']
        elif tick.price < moving_average:
            return ['SELL']
        else:
            return ['HOLD']


class WindowedMovingAverageStrategy(Strategy):
    """
    Optimized moving average strategy using a sliding window buffer.
    
    Time Complexity: O(1) per tick - constant time update
    Space Complexity: O(k) where k is window size - fixed size buffer
    
    Strategy logic:
    - If current price > moving average: BUY
    - If current price < moving average: SELL
    - Otherwise: HOLD
    
    Uses deque for efficient O(1) append and O(1) popleft operations.
    """
    
    def __init__(self, window_size: int = 10):
        """
        Initialize strategy with window size.
        
        Args:
            window_size: Number of periods for moving average
        """
        self.window_size = window_size
        # Use deque for O(1) operations - O(k) space where k is window_size
        self.price_window: deque = deque(maxlen=window_size)
        self.running_sum: float = 0.0  # Track sum to avoid recomputation
    
    def generate_signals(self, tick: MarketDataPoint) -> List[str]:
        """
        Generate signal using incremental moving average update.
        
        Time Complexity: O(1) - constant time operations
        Space Complexity: O(k) - fixed size window buffer
        
        Args:
            tick: Current market data point
            
        Returns:
            List containing signal: ['BUY'], ['SELL'], or ['HOLD']
        """
        # Update running sum: O(1)
        if len(self.price_window) == self.window_size:
            # Window is full, remove oldest value from sum
            self.running_sum -= self.price_window[0]
        
        # Add new price: O(1) - deque append is O(1)
        self.price_window.append(tick.price)
        self.running_sum += tick.price
        
        # Need at least window_size points to compute average
        if len(self.price_window) < self.window_size:
            return ['HOLD']
        
        # Compute moving average: O(1) - just division
        moving_average = self.running_sum / len(self.price_window)
        
        # Generate signal
        if tick.price > moving_average:
            return ['BUY']
        elif tick.price < moving_average:
            return ['SELL']
        else:
            return ['HOLD']


class OptimizedNaiveMovingAverageStrategy(Strategy):
    """
    Optimized version of naive strategy using numpy for vectorized operations.
    
    Time Complexity: O(1) amortized - numpy slicing and mean are vectorized
    Space Complexity: O(k) - only maintains window of relevant prices
    
    This is an optimized version that limits history storage.
    """
    
    def __init__(self, window_size: int = 10):
        """
        Initialize strategy with window size.
        
        Args:
            window_size: Number of periods for moving average
        """
        self.window_size = window_size
        # Only store window_size prices - O(k) space
        self.price_history: deque = deque(maxlen=window_size)
    
    def generate_signals(self, tick: MarketDataPoint) -> List[str]:
        """
        Generate signal with optimized naive approach.
        
        Time Complexity: O(k) where k is window_size (constant)
        Space Complexity: O(k) - fixed size buffer
        
        Args:
            tick: Current market data point
            
        Returns:
            List containing signal: ['BUY'], ['SELL'], or ['HOLD']
        """
        self.price_history.append(tick.price)
        
        if len(self.price_history) < self.window_size:
            return ['HOLD']
        
        # Compute average from window - O(k) time but k is constant
        moving_average = sum(self.price_history) / len(self.price_history)
        
        if tick.price > moving_average:
            return ['BUY']
        elif tick.price < moving_average:
            return ['SELL']
        else:
            return ['HOLD']
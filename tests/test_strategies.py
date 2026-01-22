"""
Unit tests for trading strategy implementations.

Tests:
- Strategy correctness
- Signal generation logic
- Performance requirements
"""

import unittest
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models import MarketDataPoint
from strategies import (
    NaiveMovingAverageStrategy,
    WindowedMovingAverageStrategy,
    OptimizedNaiveMovingAverageStrategy
)


class TestStrategies(unittest.TestCase):
    """Test cases for trading strategies."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.window_size = 5
        self.symbol = "TEST"
        
        # Create test data
        self.test_data = [
            MarketDataPoint(datetime(2024, 1, i), self.symbol, float(i))
            for i in range(1, 21)  # 20 data points
        ]
    
    def test_naive_strategy_initial_hold(self):
        """Test naive strategy returns HOLD when window not full."""
        strategy = NaiveMovingAverageStrategy(window_size=self.window_size)
        
        # First few ticks should return HOLD
        for i in range(self.window_size - 1):
            signal = strategy.generate_signals(self.test_data[i])
            self.assertEqual(signal, ['HOLD'])
    
    def test_naive_strategy_signal_generation(self):
        """Test naive strategy generates correct signals."""
        strategy = NaiveMovingAverageStrategy(window_size=self.window_size)
        
        # Process enough data to fill window
        for tick in self.test_data[:self.window_size]:
            strategy.generate_signals(tick)
        
        # Current price > average should return BUY
        high_price_tick = MarketDataPoint(
            datetime(2024, 1, 10), self.symbol, 100.0
        )
        signal = strategy.generate_signals(high_price_tick)
        self.assertEqual(signal, ['BUY'])
        
        # Current price < average should return SELL
        low_price_tick = MarketDataPoint(
            datetime(2024, 1, 11), self.symbol, 1.0
        )
        signal = strategy.generate_signals(low_price_tick)
        self.assertEqual(signal, ['SELL'])
    
    def test_windowed_strategy_initial_hold(self):
        """Test windowed strategy returns HOLD when window not full."""
        strategy = WindowedMovingAverageStrategy(window_size=self.window_size)
        
        # First few ticks should return HOLD
        for i in range(self.window_size - 1):
            signal = strategy.generate_signals(self.test_data[i])
            self.assertEqual(signal, ['HOLD'])
    
    def test_windowed_strategy_signal_generation(self):
        """Test windowed strategy generates correct signals."""
        strategy = WindowedMovingAverageStrategy(window_size=self.window_size)
        
        # Process enough data to fill window
        for tick in self.test_data[:self.window_size]:
            strategy.generate_signals(tick)
        
        # Current price > average should return BUY
        high_price_tick = MarketDataPoint(
            datetime(2024, 1, 10), self.symbol, 100.0
        )
        signal = strategy.generate_signals(high_price_tick)
        self.assertEqual(signal, ['BUY'])
        
        # Current price < average should return SELL
        low_price_tick = MarketDataPoint(
            datetime(2024, 1, 11), self.symbol, 1.0
        )
        signal = strategy.generate_signals(low_price_tick)
        self.assertEqual(signal, ['SELL'])
    
    def test_windowed_strategy_fixed_size(self):
        """Test windowed strategy maintains fixed window size."""
        strategy = WindowedMovingAverageStrategy(window_size=self.window_size)
        
        # Process many ticks
        for tick in self.test_data:
            strategy.generate_signals(tick)
        
        # Window should not exceed window_size
        self.assertEqual(len(strategy.price_window), self.window_size)
    
    def test_strategies_consistency(self):
        """Test both strategies produce same signals for same data."""
        naive = NaiveMovingAverageStrategy(window_size=self.window_size)
        windowed = WindowedMovingAverageStrategy(window_size=self.window_size)
        
        naive_signals = []
        windowed_signals = []
        
        for tick in self.test_data:
            naive_signal = naive.generate_signals(tick)
            windowed_signal = windowed.generate_signals(tick)
            naive_signals.append(naive_signal)
            windowed_signals.append(windowed_signal)
        
        # After window is full, signals should match
        for i in range(self.window_size, len(naive_signals)):
            self.assertEqual(
                naive_signals[i],
                windowed_signals[i],
                f"Signals differ at index {i}"
            )
    
    def test_optimized_strategy_performance(self):
        """Test optimized strategy meets performance requirements."""
        strategy = OptimizedNaiveMovingAverageStrategy(window_size=self.window_size)
        
        # Create 100k test ticks
        large_dataset = [
            MarketDataPoint(datetime(2024, 1, i % 365), "TEST", float(i))
            for i in range(100000)
        ]
        
        import time
        start = time.time()
        
        for tick in large_dataset:
            strategy.generate_signals(tick)
        
        elapsed = time.time() - start
        
        # Should complete in under 1 second
        self.assertLess(elapsed, 1.0, f"Optimized strategy took {elapsed:.2f}s (should be <1s)")
        
        # Window size should be limited
        self.assertEqual(len(strategy.price_history), self.window_size)


class TestPerformanceRequirements(unittest.TestCase):
    """Test performance requirements from assignment."""
    
    def test_optimized_strategy_100k_ticks(self):
        """Test optimized strategy runs under 1 second for 100k ticks."""
        strategy = OptimizedNaiveMovingAverageStrategy(window_size=10)
        
        # Create 100k test ticks
        test_data = [
            MarketDataPoint(
                datetime(2024, 1, i % 365),
                "TEST",
                float(i % 1000)
            )
            for i in range(100000)
        ]
        
        import time
        start = time.time()
        
        for tick in test_data:
            strategy.generate_signals(tick)
        
        elapsed = time.time() - start
        
        # Must complete in under 1 second
        self.assertLess(elapsed, 1.0, f"Strategy took {elapsed:.2f}s, must be <1s")
        print(f"\nOptimized strategy processed 100k ticks in {elapsed:.4f}s")
    
    def test_memory_usage_100k_ticks(self):
        """Test memory usage is reasonable for 100k ticks."""
        import tracemalloc
        
        strategy = OptimizedNaiveMovingAverageStrategy(window_size=10)
        
        test_data = [
            MarketDataPoint(
                datetime(2024, 1, i % 365),
                "TEST",
                float(i % 1000)
            )
            for i in range(100000)
        ]
        
        tracemalloc.start()
        
        for tick in test_data:
            strategy.generate_signals(tick)
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        peak_mb = peak / (1024 * 1024)
        
        # Should use less than 100MB
        self.assertLess(
            peak_mb,
            100.0,
            f"Strategy used {peak_mb:.2f}MB, should be <100MB"
        )
        print(f"\nMemory usage: {peak_mb:.2f}MB (peak)")


if __name__ == '__main__':
    unittest.main()
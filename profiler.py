"""
Profiling module for measuring runtime and memory usage of trading strategies.

This module uses:
- timeit for runtime measurement
- cProfile for detailed profiling
- memory_profiler for memory usage tracking
"""

import cProfile
import io
import pstats
import timeit
import tracemalloc
from typing import Dict, List, Tuple
from models import MarketDataPoint, Strategy


class StrategyProfiler:
    """
    Profiler for measuring strategy performance metrics.
    
    Measures:
    - Total execution time
    - Peak memory usage
    - Detailed function-level profiling
    """
    
    def __init__(self):
        """Initialize the profiler."""
        self.results: Dict[str, Dict] = {}
    
    def profile_strategy(
        self,
        strategy: Strategy,
        data: List[MarketDataPoint],
        strategy_name: str,
        num_runs: int = 3
    ) -> Dict:
        """
        Profile a strategy with given data.
        
        Time Complexity: O(n * runs) where n is data size
        Space Complexity: O(n) for data storage + strategy state
        
        Args:
            strategy: Strategy instance to profile
            data: List of market data points to process
            strategy_name: Name of the strategy for reporting
            num_runs: Number of runs for averaging
            
        Returns:
            Dictionary containing profiling results
        """
        print(f"\nProfiling {strategy_name} with {len(data)} data points...")
        
        # Function to execute strategy on all data
        def run_strategy():
            signals = []
            for tick in data:
                signal = strategy.generate_signals(tick)
                signals.append(signal)
            return signals
        
        # Measure runtime using timeit
        # Time Complexity: Executes strategy num_runs times
        timer = timeit.Timer(run_strategy)
        times = timer.repeat(repeat=num_runs, number=1)
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        
        # Measure memory using tracemalloc
        # Space Complexity: Tracks memory allocation during execution
        tracemalloc.start()
        run_strategy()
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # Convert bytes to MB
        peak_mb = peak / (1024 * 1024)
        current_mb = current / (1024 * 1024)
        
        # Detailed profiling with cProfile
        profiler = cProfile.Profile()
        profiler.enable()
        signals = run_strategy()
        profiler.disable()
        
        # Get profiling statistics
        stats_buffer = io.StringIO()
        stats = pstats.Stats(profiler, stream=stats_buffer)
        stats.sort_stats('cumulative')
        stats.print_stats(20)  # Top 20 functions
        profile_output = stats_buffer.getvalue()
        
        results = {
            'strategy_name': strategy_name,
            'data_size': len(data),
            'avg_time_seconds': avg_time,
            'min_time_seconds': min_time,
            'max_time_seconds': max_time,
            'peak_memory_mb': peak_mb,
            'current_memory_mb': current_mb,
            'profile_stats': profile_output,
            'num_signals': len(signals)
        }
        
        self.results[strategy_name] = results
        
        print(f"  Average time: {avg_time:.4f}s")
        print(f"  Peak memory: {peak_mb:.2f} MB")
        
        return results
    
    def profile_multiple_sizes(
        self,
        strategy_class,
        full_data: List[MarketDataPoint],
        strategy_name: str,
        sizes: List[int] = [1000, 10000, 100000]
    ) -> List[Dict]:
        """
        Profile strategy across multiple input sizes.
        
        Time Complexity: O(sum(sizes)) - processes each size
        Space Complexity: O(max(sizes)) - processes largest dataset
        
        Args:
            strategy_class: Strategy class to instantiate
            full_data: Full dataset to slice
            strategy_name: Name of the strategy
            sizes: List of data sizes to test
            
        Returns:
            List of profiling results for each size
        """
        all_results = []
        
        for size in sizes:
            if size > len(full_data):
                print(f"Warning: Requested size {size} exceeds available data {len(full_data)}")
                continue
            
            # Create subset of data - O(size) time and space
            subset = full_data[:size]
            
            # Create fresh strategy instance for each run
            strategy = strategy_class()
            
            # Profile this size
            result = self.profile_strategy(strategy, subset, f"{strategy_name}_{size}", num_runs=3)
            all_results.append(result)
        
        return all_results
    
    def get_results(self) -> Dict:
        """Get all profiling results."""
        return self.results
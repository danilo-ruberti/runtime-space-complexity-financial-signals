"""
Main module orchestrating data ingestion, strategy execution, and profiling.

This script:
1. Loads market data from CSV
2. Creates multiple strategy instances
3. Profiles strategies across different input sizes
4. Generates reports and visualizations
"""

import os
from data_loader import load_market_data, create_market_data_csv
from models import MarketDataPoint
from strategies import (
    NaiveMovingAverageStrategy,
    WindowedMovingAverageStrategy,
    OptimizedNaiveMovingAverageStrategy
)
from profiler import StrategyProfiler
from reporting import ComplexityReporter


def main():
    """
    Main execution function that orchestrates the entire analysis pipeline.
    
    Pipeline:
    1. Load/convert market data
    2. Initialize profiler and reporter
    3. Profile all strategies at multiple sizes
    4. Generate visualizations and report
    """
    print("=" * 70)
    print("Runtime & Space Complexity Analysis for Financial Signal Processing")
    print("=" * 70)
    
    # Step 1: Load market data
    print("\n[1/5] Loading market data...")
    
    # Check if market_data.csv exists, otherwise create it
    if not os.path.exists("market_data.csv"):
        print("Creating market_data.csv from AAPL_daily_history.csv...")
        create_market_data_csv("AAPL_daily_history.csv", "market_data.csv", "AAPL")
    
    # Load the market data
    data = load_market_data("market_data.csv")
    print(f"Loaded {len(data)} market data points")
    
    # Step 2: Initialize profiler and reporter
    print("\n[2/5] Initializing profiler and reporter...")
    profiler = StrategyProfiler()
    reporter = ComplexityReporter()
    
    # Step 3: Define test sizes
    test_sizes = [1000, 10000]
    
    # Adjust if data is smaller than requested
    if len(data) < 100000:
        max_size = len(data)
        test_sizes = [s for s in test_sizes if s <= max_size]
        print(f"Note: Adjusting test sizes based on available data ({max_size} points)")
    
    if len(data) >= 100000:
        test_sizes.append(100000)
    
    print(f"Testing at sizes: {test_sizes}")
    
    # Step 4: Profile all strategies
    print("\n[3/5] Profiling strategies...")
    
    strategies = [
        (NaiveMovingAverageStrategy, "NaiveMovingAverage"),
        (WindowedMovingAverageStrategy, "WindowedMovingAverage"),
        (OptimizedNaiveMovingAverageStrategy, "OptimizedNaiveMovingAverage")
    ]
    
    all_results = []
    
    for strategy_class, strategy_name in strategies:
        print(f"\n--- Profiling {strategy_name} ---")
        results = profiler.profile_multiple_sizes(
            strategy_class,
            data,
            strategy_name,
            sizes=test_sizes
        )
        all_results.extend(results)
    
    # Step 5: Generate reports and visualizations
    print("\n[4/5] Generating visualizations")
    reporter.add_results(all_results)
    reporter.plot_runtime_scaling("runtime_scaling.png")
    reporter.plot_memory_scaling("memory_scaling.png")
    
    print("\n[5/5] Generating complexity report...")
    reporter.generate_markdown_report("complexity_report.md")
    
    # Print summary
    print("\n" + "=" * 70)
    print("Analysis Complete!")
    print("=" * 70)
    print("\nGenerated files:")
    print("  - complexity_report.md")
    print("  - runtime_scaling.png")
    print("  - memory_scaling.png")
    print("\nSummary of results:")
    
    # Print summary table
    print("\nStrategy Performance Summary:")
    print("-" * 70)
    print(f"{'Strategy':<30} {'Size':<10} {'Time (s)':<12} {'Memory (MB)':<12}")
    print("-" * 70)
    
    for result in sorted(all_results, key=lambda x: (x['strategy_name'], x['data_size'])):
        strategy = result['strategy_name'].split('_')[0]
        size = result['data_size']
        time = result['avg_time_seconds']
        memory = result['peak_memory_mb']
        print(f"{strategy:<30} {size:<10,} {time:<12.6f} {memory:<12.2f}")
    
    print("-" * 70)


if __name__ == "__main__":
    main()
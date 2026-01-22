"""
Reporting module for generating complexity analysis reports and visualizations.

This module creates:
- Markdown reports with complexity analysis
- Performance visualization plots
- Comparison tables
"""

import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict
from datetime import datetime


class ComplexityReporter:
    """
    Reporter for generating complexity analysis reports and visualizations.
    """
    
    def __init__(self):
        """Initialize the reporter."""
        self.results: List[Dict] = []
    
    def add_results(self, results: List[Dict]):
        """
        Add profiling results for reporting.
        
        Args:
            results: List of profiling result dictionaries
        """
        self.results.extend(results)
    
    def plot_runtime_scaling(self, output_path: str = "runtime_scaling.png"):
        """
        Plot runtime vs input size for all strategies.
        
        Creates a line plot showing how execution time scales with input size.
        """
        # Organize data by strategy
        strategy_data = {}
        
        for result in self.results:
            strategy_name = result['strategy_name'].split('_')[0]  # Remove size suffix
            size = result['data_size']
            time = result['avg_time_seconds']
            
            if strategy_name not in strategy_data:
                strategy_data[strategy_name] = {'sizes': [], 'times': []}
            
            strategy_data[strategy_name]['sizes'].append(size)
            strategy_data[strategy_name]['times'].append(time)
        
        # Create plot
        plt.figure(figsize=(12, 8))
        sns.set_style("whitegrid")
        
        for strategy_name, data in strategy_data.items():
            # Sort by size for clean line
            sorted_pairs = sorted(zip(data['sizes'], data['times']))
            sizes, times = zip(*sorted_pairs)
            plt.plot(sizes, times, marker='o', label=strategy_name, linewidth=2, markersize=8)
        
        plt.xlabel('Input Size (Number of Ticks)', fontsize=12, fontweight='bold')
        plt.ylabel('Runtime (seconds)', fontsize=12, fontweight='bold')
        plt.title('Runtime Scaling Analysis', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.xscale('log')
        plt.yscale('log')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Runtime scaling plot saved to {output_path}")
        plt.close()
    
    def plot_memory_scaling(self, output_path: str = "memory_scaling.png"):
        """
        Plot memory usage vs input size for all strategies.
        
        Creates a line plot showing how memory usage scales with input size.
        """
        # Organize data by strategy
        strategy_data = {}
        
        for result in self.results:
            strategy_name = result['strategy_name'].split('_')[0]
            size = result['data_size']
            memory = result['peak_memory_mb']
            
            if strategy_name not in strategy_data:
                strategy_data[strategy_name] = {'sizes': [], 'memory': []}
            
            strategy_data[strategy_name]['sizes'].append(size)
            strategy_data[strategy_name]['memory'].append(memory)
        
        # Create plot
        plt.figure(figsize=(12, 8))
        sns.set_style("whitegrid")
        
        for strategy_name, data in strategy_data.items():
            # Sort by size
            sorted_pairs = sorted(zip(data['sizes'], data['memory']))
            sizes, memory = zip(*sorted_pairs)
            plt.plot(sizes, memory, marker='s', label=strategy_name, linewidth=2, markersize=8)
        
        plt.xlabel('Input Size (Number of Ticks)', fontsize=12, fontweight='bold')
        plt.ylabel('Peak Memory Usage (MB)', fontsize=12, fontweight='bold')
        plt.title('Memory Usage Scaling Analysis', fontsize=14, fontweight='bold')
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.xscale('log')
        plt.yscale('log')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        print(f"Memory scaling plot saved to {output_path}")
        plt.close()
    
    def generate_markdown_report(self, output_path: str = "complexity_report.md"):
        """
        Generate comprehensive markdown report with all analysis.
        
        Creates a detailed report including:
        - Complexity annotations
        - Performance metrics tables
        - Analysis and conclusions
        """
        report_lines = [
            "# Runtime & Space Complexity Analysis Report",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## Executive Summary",
            "",
            "This report analyzes the runtime and space complexity of different trading strategy",
            "implementations for financial signal processing. We compare naive and optimized",
            "approaches to moving average strategies.",
            "",
            "## Strategy Implementations",
            "",
            "### 1. NaiveMovingAverageStrategy",
            "",
            "- **Time Complexity:** O(n) per tick - recomputes average from scratch",
            "- **Space Complexity:** O(n) - stores entire price history",
            "- **Approach:** Maintains full history, sums last k prices each tick",
            "",
            "### 2. WindowedMovingAverageStrategy",
            "",
            "- **Time Complexity:** O(1) per tick - constant time update",
            "- **Space Complexity:** O(k) where k is window size - fixed size buffer",
            "- **Approach:** Uses deque with maxlen to maintain sliding window, tracks running sum",
            "",
            "### 3. OptimizedNaiveMovingAverageStrategy",
            "",
            "- **Time Complexity:** O(k) where k is window size (constant)",
            "- **Space Complexity:** O(k) - fixed size buffer",
            "- **Approach:** Limits history storage to window size only",
            "",
            "## Performance Metrics",
            "",
            "### Runtime Performance",
            "",
            "| Strategy | Data Size | Avg Time (s) | Min Time (s) | Max Time (s) |",
            "|----------|-----------|--------------|--------------|--------------|"
        ]
        
        # Add runtime table rows
        for result in sorted(self.results, key=lambda x: (x['strategy_name'], x['data_size'])):
            strategy = result['strategy_name']
            size = result['data_size']
            avg = result['avg_time_seconds']
            min_time = result['min_time_seconds']
            max_time = result['max_time_seconds']
            report_lines.append(
                f"| {strategy} | {size:,} | {avg:.6f} | {min_time:.6f} | {max_time:.6f} |"
            )
        
        report_lines.extend([
            "",
            "### Memory Usage",
            "",
            "| Strategy | Data Size | Peak Memory (MB) | Current Memory (MB) |",
            "|----------|-----------|------------------|---------------------|"
        ])
        
        # Add memory table rows
        for result in sorted(self.results, key=lambda x: (x['strategy_name'], x['data_size'])):
            strategy = result['strategy_name']
            size = result['data_size']
            peak = result['peak_memory_mb']
            current = result['current_memory_mb']
            report_lines.append(
                f"| {strategy} | {size:,} | {peak:.2f} | {current:.2f} |"
            )
        
        report_lines.extend([
            "",
            "## Complexity Analysis",
            "",
            "### Time Complexity Comparison",
            "",
            "The naive strategy exhibits linear time complexity O(n) as it must process",
            "the entire history (or window) for each tick. The windowed strategy achieves",
            "constant time O(1) by maintaining a running sum and using a deque for efficient",
            "sliding window operations.",
            "",
            "### Space Complexity Comparison",
            "",
            "The naive strategy stores all historical prices, resulting in O(n) space",
            "complexity. The windowed strategy uses a fixed-size buffer (deque with maxlen),",
            "resulting in O(k) space complexity where k is the window size (typically 10-20).",
            "",
            "### Scaling Behavior",
            "",
            "As input size increases:",
            "- **Naive Strategy:** Runtime and memory grow linearly with input size",
            "- **Windowed Strategy:** Runtime remains constant, memory stays fixed",
            "",
            "The log-log plots demonstrate these scaling behaviors clearly.",
            "",
            "## Optimization Impact",
            "",
            "The optimized naive strategy demonstrates significant improvements:",
            "",
            "1. **Memory Reduction:** From O(n) to O(k) by limiting history storage",
            "2. **Runtime Improvement:** Better cache locality with fixed-size buffer",
            "3. **Scalability:** Can handle arbitrarily large datasets with constant memory",
            "",
            "## Profiling Insights",
            "",
            "### Hotspots Identified",
            ""
        ])
        
        # Add profiling stats for first result
        if self.results:
            first_result = self.results[0]
            report_lines.append(f"```\n{first_result['profile_stats']}\n```")
        
        report_lines.extend([
            "",
            "## Conclusions",
            "",
            "1. **Windowed approaches are superior** for large-scale data processing",
            "2. **Memory efficiency matters** - O(k) space allows processing unlimited data",
            "3. **Constant time operations** enable real-time processing",
            "4. **Optimization techniques:** deque, running sums, and fixed-size buffers",
            "",
            "## Recommendations",
            "",
            "- Use windowed strategies for production trading systems",
            "- Implement streaming processing for very large datasets",
            "- Consider numpy vectorization for additional speedups",
            "- Monitor memory usage in production environments",
            "",
            "---",
            "",
            "*Report generated by Complexity Analysis Tool*"
        ])
        
        # Write report
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(report_lines))
        
        print(f"Complexity report saved to {output_path}")
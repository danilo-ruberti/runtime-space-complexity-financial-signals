# Runtime & Space Complexity in Financial Signal Processing

This project implements and analyzes trading strategies with different time and space complexities, demonstrating how algorithmic design choices affect performance in financial systems.

## Overview

The module ingests market data from CSV files and applies multiple trading strategies:
- **NaiveMovingAverageStrategy**: O(n) time, O(n) space - recomputes from scratch
- **WindowedMovingAverageStrategy**: O(1) time, O(k) space - maintains sliding window
- **OptimizedNaiveMovingAverageStrategy**: O(k) time, O(k) space - optimized version

## Project Structure

```
.
├── data_loader.py          # CSV parsing and MarketDataPoint creation
├── models.py               # MarketDataPoint dataclass and Strategy ABC
├── strategies.py           # Strategy implementations
├── profiler.py             # Runtime and memory measurement tools
├── reporting.py            # Markdown report and plot generation
├── main.py                 # Main orchestration script
├── tests/                  # Unit tests
│   ├── __init__.py
│   └── test_strategies.py
├── complexity_report.md    # Generated complexity analysis report
├── runtime_scaling.png     # Generated runtime scaling plot
├── memory_scaling.png      # Generated memory scaling plot
├── market_data.csv         # Market data (created if not present)
└── README.md               # This file
```

## Setup

### Prerequisites

- Python 3.8+
- pip

### Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Dependencies

- `matplotlib` - For generating plots
- `seaborn` - For enhanced visualizations

Standard library modules used:
- `csv` - CSV parsing
- `dataclasses` - Data structures
- `abc` - Abstract base classes
- `collections.deque` - Efficient sliding windows
- `timeit` - Runtime measurement
- `cProfile` - Detailed profiling
- `tracemalloc` - Memory tracking

## Usage

### Running the Analysis

Run the main script to perform complete analysis:

```bash
python main.py
```

This will:
1. Load market data from `market_data.csv` (or create it from `AAPL_daily_history.csv`)
2. Profile all strategies at multiple input sizes (1,000, 10,000, 100,000 ticks)
3. Generate performance visualizations
4. Create complexity analysis report

### Running Tests

Execute unit tests:

```bash
python -m pytest tests/
```

Or using unittest:

```bash
python -m unittest tests.test_strategies
```

### Using Individual Modules

#### Loading Data

```python
from data_loader import load_market_data

data = load_market_data("market_data.csv")
```

#### Running a Strategy

```python
from strategies import WindowedMovingAverageStrategy
from data_loader import load_market_data

data = load_market_data("market_data.csv")
strategy = WindowedMovingAverageStrategy(window_size=10)

for tick in data:
    signal = strategy.generate_signals(tick)
    print(f"Signal: {signal}")
```

#### Profiling a Strategy

```python
from profiler import StrategyProfiler
from strategies import WindowedMovingAverageStrategy
from data_loader import load_market_data

data = load_market_data("market_data.csv")
profiler = StrategyProfiler()
strategy = WindowedMovingAverageStrategy(window_size=10)

results = profiler.profile_strategy(strategy, data, "WindowedStrategy")
print(results)
```

## Module Descriptions

### data_loader.py

Handles CSV file parsing and conversion to `MarketDataPoint` objects. Supports both standard format (`timestamp, symbol, price`) and yfinance format (`Date, Close, ...`).

**Key Functions:**
- `load_market_data(csv_path)`: Loads CSV and returns list of MarketDataPoint
- `create_market_data_csv(source_path, output_path, symbol)`: Converts yfinance CSV to standard format

### models.py

Defines core data structures:
- `MarketDataPoint`: Frozen dataclass representing a single market data point
- `Strategy`: Abstract base class for trading strategies

### strategies.py

Implements trading strategies with different complexities:
- `NaiveMovingAverageStrategy`: O(n) time, O(n) space
- `WindowedMovingAverageStrategy`: O(1) time, O(k) space
- `OptimizedNaiveMovingAverageStrategy`: O(k) time, O(k) space

### profiler.py

Provides profiling capabilities using:
- `timeit` for runtime measurement
- `cProfile` for detailed profiling
- `tracemalloc` for memory tracking

**Key Classes:**
- `StrategyProfiler`: Measures runtime and memory usage

### reporting.py

Generates analysis reports and visualizations:
- Runtime vs. input size plots
- Memory usage vs. input size plots
- Comprehensive markdown reports

**Key Classes:**
- `ComplexityReporter`: Generates reports and plots

### main.py

Orchestrates the complete analysis pipeline:
1. Data loading
2. Strategy profiling
3. Report generation

## Complexity Analysis

### NaiveMovingAverageStrategy

- **Time Complexity:** O(n) per tick - must sum last k prices from full history
- **Space Complexity:** O(n) - stores entire price history

### WindowedMovingAverageStrategy

- **Time Complexity:** O(1) per tick - constant time update with running sum
- **Space Complexity:** O(k) - fixed size deque buffer (k = window size)

### OptimizedNaiveMovingAverageStrategy

- **Time Complexity:** O(k) per tick - sums window of size k (k is constant)
- **Space Complexity:** O(k) - fixed size buffer

## Results

After running the analysis, you'll find:

- **complexity_report.md**: Detailed analysis with tables, metrics, and conclusions
- **runtime_scaling.png**: Log-log plot showing how runtime scales with input size
- **memory_scaling.png**: Log-log plot showing how memory scales with input size

## Testing

The test suite validates:
- Strategy correctness
- Signal generation logic
- Performance requirements (optimized strategy must run <1s for 100k ticks)
- Memory usage requirements (<100MB for 100k ticks)

Run tests:
```bash
python -m unittest tests.test_strategies
```

## Optimization Techniques

This project demonstrates several optimization techniques:

1. **Fixed-size buffers**: Using `deque` with `maxlen` for O(1) space
2. **Running sums**: Tracking sum incrementally to avoid recomputation
3. **Data structure choice**: `deque` provides O(1) append and popleft operations
4. **Immutability**: Frozen dataclasses for thread safety

## Author

Created for the Runtime & Space Complexity assignment in Financial Signal Processing.

## License

This project is for educational purposes.
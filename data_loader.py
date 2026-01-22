"""
Data loader module for parsing CSV files and creating MarketDataPoint objects.

This module handles:
- CSV file parsing using built-in csv module
- Conversion to MarketDataPoint instances
- Space complexity analysis of full dataset storage
"""

import csv
from datetime import datetime
from typing import List
from models import MarketDataPoint


def load_market_data(csv_path: str) -> List[MarketDataPoint]:
    """
    Load market data from CSV file and convert to MarketDataPoint objects.
    
    Expected CSV format: timestamp, symbol, price
    Alternative format: Date, Close (with symbol parameter)
    
    Time Complexity: O(n) where n is the number of rows
    Space Complexity: O(n) to store all MarketDataPoint objects in memory
    
    Args:
        csv_path: Path to the CSV file
        
    Returns:
        List of MarketDataPoint objects
        
    Raises:
        FileNotFoundError: If the CSV file doesn't exist
        ValueError: If CSV format is invalid
    """
    data_points = []
    
    try:
        with open(csv_path, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            # Check if we have the standard format (timestamp, symbol, price)
            # or the alternative format (Date, Close, ...)
            first_row = next(reader, None)
            if first_row is None:
                raise ValueError("CSV file is empty")
            
            file.seek(0)  # Reset to beginning
            reader = csv.DictReader(file)
            
            if 'timestamp' in first_row and 'symbol' in first_row and 'price' in first_row:
                # Standard format: timestamp, symbol, price
                for row in reader:
                    try:
                        timestamp = datetime.fromisoformat(row['timestamp'].replace('Z', '+00:00'))
                        symbol = row['symbol']
                        price = float(row['price'])
                        data_points.append(MarketDataPoint(timestamp, symbol, price))
                    except (ValueError, KeyError) as e:
                        print(f"Warning: Skipping invalid row: {row}, Error: {e}")
                        continue
                        
            elif 'Date' in first_row and 'Close' in first_row:
                # Alternative format: Date, Close (yfinance format)
                symbol = csv_path.split('/')[-1].split('_')[0] if '_' in csv_path else 'UNKNOWN'
                for row in reader:
                    try:
                        # Parse timestamp (handle timezone info if present)
                        date_str = row['Date']
                        # Handle yfinance format: "1980-12-12 00:00:00-05:00"
                        if ' ' in date_str:
                            # Split date and time, remove timezone offset
                            parts = date_str.split(' ')
                            date_part = parts[0]
                            time_part = parts[1] if len(parts) > 1 else "00:00:00"
                            # Remove timezone offset
                            if '-' in time_part and time_part.count('-') > 1:
                                time_part = time_part.split('-')[0]
                            elif '+' in time_part:
                                time_part = time_part.split('+')[0]
                            # Try parsing
                            try:
                                timestamp = datetime.fromisoformat(f"{date_part} {time_part}")
                            except ValueError:
                                # Fallback: parse just the date
                                timestamp = datetime.strptime(date_part, "%Y-%m-%d")
                        else:
                            timestamp = datetime.strptime(date_str, "%Y-%m-%d")
                        price = float(row['Close'])
                        data_points.append(MarketDataPoint(timestamp, symbol, price))
                    except (ValueError, KeyError) as e:
                        print(f"Warning: Skipping invalid row: {row}, Error: {e}")
                        continue
            else:
                raise ValueError(f"Unsupported CSV format. Expected columns: timestamp/symbol/price or Date/Close")
                
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    print(f"Loaded {len(data_points)} market data points from {csv_path}")
    return data_points


def create_market_data_csv(source_path: str, output_path: str = "market_data.csv", symbol: str = "AAPL"):
    """
    Convert yfinance CSV format to standard market_data.csv format.
    
    Args:
        source_path: Path to source CSV (e.g., AAPL_daily_history.csv)
        output_path: Path for output CSV
        symbol: Stock symbol to use (will override any symbol from CSV)
    """
    # Load data - load_market_data will handle both formats
    data_points = load_market_data(source_path)
    
    # Update symbol to use the provided parameter
    if data_points:
        data_points = [
            MarketDataPoint(point.timestamp, symbol, point.price)
            for point in data_points
        ]
    
    with open(output_path, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['timestamp', 'symbol', 'price'])
        for point in data_points:
            writer.writerow([point.timestamp.isoformat(), point.symbol, point.price])
    
    print(f"Created {output_path} with {len(data_points)} rows")
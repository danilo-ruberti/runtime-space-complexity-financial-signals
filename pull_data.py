import yfinance as yf

aapl = yf.Ticker("AAPL")

df = aapl.history(
    start="1980-12-12",
    end=None,
    interval="1d"
)

df.to_csv("AAPL_daily_history.csv")

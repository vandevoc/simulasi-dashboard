import pandas as pd
from analysis.data_loader import get_data
from analysis.indicators import add_indicators
from analysis.signals import generate_signals

def screen_stocks(tickers: list, period: str = "6mo") -> pd.DataFrame:
    results = []

    for ticker in tickers:
        try:
            df = get_data(ticker, period)
            df = add_indicators(df)
            df = generate_signals(df)
            latest_signal = df["Signal"].iloc[-1]
            if latest_signal == "Buy":
                results.append({
                    "Ticker": ticker,
                    "Close": df["Close"].iloc[-1],
                    "RSI": df["RSI"].iloc[-1],
                    "MACD": df["MACD"].iloc[-1],
                    "MA20": df["MA20"].iloc[-1],
                    "MA50": df["MA50"].iloc[-1]
                })
        except Exception as e:
            print(f"❌ Error {ticker}: {e}")

    return pd.DataFrame(results)
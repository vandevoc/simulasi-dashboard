import pandas as pd
import os

def log_signals_to_csv(df: pd.DataFrame, filename: str = "data/sinyal_saham.csv") -> None:
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    df_filtered = df[df["Signal"].isin(["Buy", "Sell"])].copy()
    df_filtered["Date"] = df_filtered.index
    cols = ["Date", "Close", "MA20", "MA50", "RSI", "MACD", "MACD_signal", "Signal"]
    df_filtered[cols].to_csv(
        filename, index=False, mode="a", header=not os.path.exists(filename)
    )
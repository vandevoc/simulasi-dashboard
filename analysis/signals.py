import pandas as pd


def generate_signals(df: pd.DataFrame) -> pd.DataFrame:
    df["Signal"] = "Hold"
    df.loc[
        (df["MA20"] > df["MA50"]) &
        (df["RSI"] < 70) &
        (df["MACD"] > df["MACD_signal"]),
        "Signal"
    ] = "Buy"

    df.loc[
        (df["MA20"] < df["MA50"]) &
        (df["RSI"] > 30) &
        (df["MACD"] < df["MACD_signal"]),
        "Signal"
    ] = "Sell"

    return df
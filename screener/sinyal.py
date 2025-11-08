import pandas as pd

def generate_signal(df: pd.DataFrame) -> str:
    if df.empty:
        return "Hold"

    latest = df.iloc[-1]
    required_cols = ["RSI", "MACD", "MACD_signal", "Close", "MA20", "MA50"]

    missing = []
    for col in required_cols:
        if col not in latest.index:
            missing.append(col)
        else:
            val = latest[col]
            if isinstance(val, pd.Series):
                val = val.squeeze()
            if pd.isna(val):
                missing.append(col)

    if missing:
        print(f"❌ Kolom hilang atau NaN: {missing}")
        return "Hold"

    try:
        rsi = float(latest["RSI"])
        macd = float(latest["MACD"])
        macd_signal = float(latest["MACD_signal"])
        close = float(latest["Close"])
        ma20 = float(latest["MA20"])
        ma50 = float(latest["MA50"])
    except Exception as e:
        print(f"❌ Gagal konversi nilai indikator: {e}")
        return "Hold"

    # Logika sinyal
    if rsi < 30 and macd > macd_signal and close > ma20 and ma20 > ma50:
        return "Buy"
    elif rsi > 70 and macd < macd_signal and close < ma20:
        return "Sell"
    else:
        return "Hold"
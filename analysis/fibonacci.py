import pandas as pd

def calculate_fibonacci_levels(close_series: pd.Series) -> dict:
    if isinstance(close_series, pd.DataFrame):
        close_series = close_series.squeeze()

    if close_series.empty or not pd.api.types.is_numeric_dtype(close_series):
        return {}

    max_price = close_series.max()
    min_price = close_series.min()
    diff = max_price - min_price

    levels = {
        "0.0%": round(max_price, 2),
        "23.6%": round(max_price - 0.236 * diff, 2),
        "38.2%": round(max_price - 0.382 * diff, 2),
        "50.0%": round(max_price - 0.500 * diff, 2),
        "61.8%": round(max_price - 0.618 * diff, 2),
        "100.0%": round(min_price, 2),
    }

    return levels
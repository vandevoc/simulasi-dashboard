import yfinance as yf

def get_data(ticker: str, period: str = "1y"):
    return yf.download(ticker, period=period)
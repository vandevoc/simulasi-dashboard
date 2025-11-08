import yfinance as yf
from analysis.indicators import add_indicators
from screener.sinyal import generate_signal

def scan_saham_list(kode_list):
    hasil_scan = []
    for kode in kode_list:
        try:
            df = yf.download(kode, period="1mo")
            if not df.empty:
                df = df.reset_index()
                df = add_indicators(df)
                sinyal = generate_signal(df)
                hasil_scan.append((kode, sinyal))
        except Exception as e:
            hasil_scan.append((kode, f"Error: {e}"))
    return hasil_scan
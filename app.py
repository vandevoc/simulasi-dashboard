import streamlit as st
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
import time

from analysis.indicators import add_indicators
from analysis.fibonacci import calculate_fibonacci_levels
from screener.sinyal import generate_signal
from external.tradingview_scraper import scrape_tradingview_signal

# 🔁 Auto-refresh setiap 5 menit
REFRESH_INTERVAL = 300
if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()
elapsed = time.time() - st.session_state.last_refresh
if elapsed > REFRESH_INTERVAL:
    st.session_state.last_refresh = time.time()
    st.experimental_rerun()

# 🔍 Fungsi ambil sinyal terakhir
def get_last_signal(log_path: str, kode_saham: str) -> str:
    try:
        df_log = pd.read_csv(log_path)
        df_log = df_log[df_log["Kode"] == kode_saham]
        if not df_log.empty:
            return df_log["Sinyal"].iloc[-1]
    except Exception:
        pass
    return "Hold"

# 🌐 Fungsi ambil sinyal eksternal dari TradingView
def get_external_signal(kode_saham: str) -> str:
    symbol_map = {
        "PGAS.JK": "IDX-PGAS",
        "BBRI.JK": "IDX-BBRI",
        "TLKM.JK": "IDX-TLKM",
        "BUMI.JK": "IDX-BUMI",
        "ASII.JK": "IDX-ASII",
        "BMRI.JK": "IDX-BMRI",
        "BBCA.JK": "IDX-BBCA",
        "ANTM.JK": "IDX-ANTM",
        "MDKA.JK": "IDX-MDKA",
        "UNVR.JK": "IDX-UNVR"
    }
    symbol = symbol_map.get(kode_saham)
    if symbol:
        return scrape_tradingview_signal(symbol)
    return "Hold"

# 🔍 Scan otomatis 10 saham IDX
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

# 🎯 UI Awal
st.set_page_config(page_title="Dashboard Saham", layout="wide")
st.title("📈 Dashboard Analisis Saham Rudy")
st.caption(f"⏱️ Terakhir refresh: {time.strftime('%H:%M:%S')}")
st.caption("🔁 Auto-refresh aktif setiap 5 menit")

# 📥 Input
kode_saham = st.text_input("Masukkan kode saham (misal: BBCA.JK)", "BBCA.JK")
periode = st.selectbox("Periode data", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)

# 💰 Harga Komoditas dan Crypto
st.subheader("💰 Harga Komoditas dan Crypto")
try:
    emas = yf.Ticker("XAUUSD=X").history(period="1d")
    btc = yf.Ticker("BTC-USD").history(period="1d")

    if not emas.empty and "Close" in emas.columns:
        harga_emas = round(emas["Close"].iloc[-1], 2)
        st.markdown(f"- **Harga Emas (USD/oz)**: `{harga_emas}`")
    else:
        st.warning("❌ Data emas tidak tersedia")

    if not btc.empty and "Close" in btc.columns:
        harga_btc = round(btc["Close"].iloc[-1], 2)
        st.markdown(f"- **Harga Bitcoin (USD)**: `{harga_btc}`")
    else:
        st.warning("❌ Data BTC tidak tersedia")
except Exception as e:
    st.warning(f"Gagal mengambil data emas atau BTC: {e}")

kode_saham_list = [
    "BBRI.JK", "TLKM.JK", "BUMI.JK", "PGAS.JK", "ASII.JK",
    "BMRI.JK", "BBCA.JK", "ANTM.JK", "MDKA.JK", "UNVR.JK"
]


# 📊 Perbandingan Sinyal Dashboard vs TradingView
st.subheader("📊 Perbandingan Sinyal Dashboard vs TradingView")

data_perbandingan = []
for kode in kode_saham_list:
    try:
        df = yf.download(kode, period="1mo")
        if not df.empty:
            df = df.reset_index()
            df = add_indicators(df)
            sinyal_dashboard = generate_signal(df)
            sinyal_eksternal = get_external_signal(kode)
            status = "✅ Cocok" if sinyal_dashboard == sinyal_eksternal else "⚠️ Beda"

            # ✅ Ambil data terakhir dengan validasi
            try:
                tanggal = pd.to_datetime(df["Date"].iloc[-1]).strftime("%Y-%m-%d")
            except Exception:
                tanggal = "-"
            try:
                harga_open = float(df["Open"].iloc[-1])
            except Exception:
                harga_open = "-"
            try:
                harga_close = float(df["Close"].iloc[-1])
            except Exception:
                harga_close = "-"

            data_perbandingan.append({
                "Kode": kode,
                "Tanggal": tanggal,
                "Open": round(harga_open, 2) if isinstance(harga_open, float) else harga_open,
                "Close": round(harga_close, 2) if isinstance(harga_close, float) else harga_close,
                "Sinyal Dashboard": sinyal_dashboard,
                "Sinyal TradingView": sinyal_eksternal,
                "Status": status
            })
    except Exception as e:
        data_perbandingan.append({
            "Kode": kode,
            "Tanggal": "-",
            "Open": "-",
            "Close": "-",
            "Sinyal Dashboard": f"Error: {e}",
            "Sinyal TradingView": "-",
            "Status": "❌ Error"
        })

df_perbandingan = pd.DataFrame(data_perbandingan)
st.dataframe(df_perbandingan)

# 📊 Analisis Saham Utama
if kode_saham:
    df = yf.download(kode_saham, period=periode)
    if not df.empty:
        df = df.reset_index()
        df = add_indicators(df)

        st.subheader("📉 Grafik Harga dan Moving Average")
        fig, ax = plt.subplots(figsize=(12, 5))
        ax.plot(df["Date"], df["Close"], label="Harga", color="blue")
        ax.plot(df["Date"], df["MA20"], label="MA20", color="orange")
        ax.plot(df["Date"], df["MA50"], label="MA50", color="green")

        fibo_levels = calculate_fibonacci_levels(df["Close"])
        for label, level in fibo_levels.items():
            ax.axhline(float(level), linestyle="--", alpha=0.4, label=f"Fibo {label}")
        ax.legend()
        st.pyplot(fig)

        if "MACD" in df.columns and "MACD_signal" in df.columns:
            st.subheader("📈 Grafik MACD dan Signal Line")
            fig_macd, ax_macd = plt.subplots(figsize=(12, 3))
            ax_macd.plot(df["Date"], df["MACD"], label="MACD", color="purple")
            ax_macd.plot(df["Date"], df["MACD_signal"], label="Signal", color="red")
            ax_macd.axhline(0, linestyle="--", color="gray", alpha=0.5)
            ax_macd.legend()
            st.pyplot(fig_macd)

        # 📌 Sinyal Otomatis
        st.subheader("📌 Sinyal Otomatis")
        st.write("📌 Debug indikator terakhir:")
        st.dataframe(df[["Date", "RSI", "MACD", "MACD_signal", "Close", "MA20", "MA50"]].tail(1))

        log_path = "sinyal_saham.csv"
        sinyal_sebelumnya = get_last_signal(log_path, kode_saham)

        try:
            sinyal = generate_signal(df)
            if sinyal != sinyal_sebelumnya and sinyal in ["Buy", "Sell"]:
                st.success(f"🚨 ALERT: Sinyal berubah dari `{sinyal_sebelumnya}` ke `{sinyal}`")
            else:
                st.info(f"Sinyal tetap: `{sinyal}`")

            st.markdown(f"**Sinyal saat ini: `{sinyal}`**")
            if sinyal == "Hold":
                st.info("📌 Sinyal masih netral karena indikator belum menunjukkan arah kuat.")
        except Exception as e:
            st.warning(f"Gagal menghasilkan sinyal: {e}")
            sinyal = "Hold"

        # 📝 Logging ke CSV
        df_sinyal = pd.DataFrame({
            "Kode": [kode_saham],
            "Tanggal": [df["Date"].iloc[-1]],
            "Sinyal": [sinyal]
        })

        try:
            existing_log = pd.read_csv(log_path)
            header_flag = False if not existing_log.empty else True
        except FileNotFoundError:
            header_flag = True
        except Exception as e:
            st.warning(f"Gagal membaca log: {e}")
            header_flag = True

        df_sinyal.to_csv(log_path, mode="a", index=False, header=header_flag)

        # 📁 Viewer Log
        st.subheader("📁 Log Sinyal Terkini")
        try:
            log_df = pd.read_csv(log_path)
            log_df["Tanggal"] = pd.to_datetime(log_df["Tanggal"]).dt.strftime("%Y-%m-%d")
            st.table(log_df.tail(10))
        except Exception as e:
            st.warning(f"Gagal membaca log: {e}")
    else:
        st.warning("Data tidak ditemukan. Coba kode saham lain.")
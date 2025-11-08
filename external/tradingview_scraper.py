import requests
from bs4 import BeautifulSoup

def scrape_tradingview_signal(symbol="IDX-PGAS") -> str:
    url = f"https://www.tradingview.com/symbols/{symbol}/technicals/"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        # Cari div dengan class yang mengandung sinyal
        signal_classes = {
            "strong-buy": "Strong Buy",
            "buy": "Buy",
            "neutral": "Neutral",
            "sell": "Sell",
            "strong-sell": "Strong Sell"
        }

        for div in soup.find_all("div"):
            class_list = div.get("class", [])
            for cls in class_list:
                for key in signal_classes:
                    if key in cls:
                        return signal_classes[key]

        return "Hold"
    except Exception as e:
        return f"Error: {e}"
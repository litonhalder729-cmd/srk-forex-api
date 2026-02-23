
from flask import Flask, jsonify
import requests
import pandas as pd
import ta

API_KEY = "YOUR_API_KEY_HERE"   # 🔐 Put your TwelveData API key here
SYMBOL = "EUR/USD"
INTERVAL = "1min"

app = Flask(__name__)

def get_signal():
    url = f"https://api.twelvedata.com/time_series?symbol={SYMBOL}&interval={INTERVAL}&outputsize=100&apikey={API_KEY}"
    r = requests.get(url).json()

    if "values" not in r:
        return "API ERROR"

    df = pd.DataFrame(r["values"])
    df = df.iloc[::-1]
    df["close"] = df["close"].astype(float)

    df["ema"] = ta.trend.ema_indicator(df["close"], window=20)
    df["rsi"] = ta.momentum.rsi(df["close"], window=14)

    latest_rsi = df["rsi"].iloc[-1]

    if latest_rsi < 30:
        return "CALL"
    elif latest_rsi > 70:
        return "PUT"
    else:
        return "NO TRADE"

@app.route("/")
def home():
    return "SRK Forex API Running 🚀"

@app.route("/signal")
def signal():
    return jsonify({"signal": get_signal()})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

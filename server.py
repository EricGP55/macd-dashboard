from flask import Flask, jsonify, render_template
import yfinance as yf
import ta
import pandas as pd

app = Flask(__name__)

COMPANIES = [
    { 'symbol': 'AAPL', 'name': 'Apple Inc.' },
    { 'symbol': 'MSFT', 'name': 'Microsoft Corporation' },
    { 'symbol': 'GOOGL', 'name': 'Alphabet Inc.' },
    { 'symbol': 'AMZN', 'name': 'Amazon.com, Inc.' },
    { 'symbol': 'TSLA', 'name': 'Tesla, Inc.' },
    { 'symbol': 'NVDA', 'name': 'NVIDIA Corporation' },
    { 'symbol': 'META', 'name': 'Meta Platforms, Inc.' },
    { 'symbol': 'BRK-B', 'name': 'Berkshire Hathaway Inc.' },
    { 'symbol': 'JPM', 'name': 'JPMorgan Chase & Co.' },
    { 'symbol': 'V', 'name': 'Visa Inc.' },
    { 'symbol': 'UNH', 'name': 'UnitedHealth Group' },
    { 'symbol': 'PG', 'name': 'Procter & Gamble Co.' },
    { 'symbol': 'DIS', 'name': 'The Walt Disney Company' },
    { 'symbol': 'NFLX', 'name': 'Netflix, Inc.' },
    { 'symbol': 'KO', 'name': 'Coca-Cola Company' },
    { 'symbol': 'PFE', 'name': 'Pfizer Inc.' },
    { 'symbol': 'PEP', 'name': 'PepsiCo, Inc.' },
    { 'symbol': 'CSCO', 'name': 'Cisco Systems, Inc.' },
    { 'symbol': 'ORCL', 'name': 'Oracle Corporation' },
    { 'symbol': 'INTC', 'name': 'Intel Corporation' },
]

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/macd")
def get_macd():
    results = []
    for c in COMPANIES:
        try:
            # Descargar últimos 3 meses de datos diarios
            df = yf.download(c['symbol'], period="3mo", interval="1d", auto_adjust=True)

            if df.empty:
                print(f"No hay datos para {c['symbol']}")
                continue

            # Asegurarse de que la columna Close sea 1D
            close_prices = df['Close'].squeeze()

            # Calcular MACD 6-13-9
            macd_indicator = ta.trend.MACD(
                close=close_prices,
                window_slow=13,
                window_fast=6,
                window_sign=3
            )

            last_index = df.index[-1]
            results.append({
                "symbol": c["symbol"],
                "name": c["name"],
                "timestamp": str(last_index),
                "value": {
                    "macd": macd_indicator.macd().iloc[-1],
                    "signal": macd_indicator.macd_signal().iloc[-1],
                    "histogram": macd_indicator.macd_diff().iloc[-1]
                }
            })

        except Exception as e:
            print(f"Error con {c['symbol']}: {e}")

    return jsonify({ "status": "OK", "results": results })

if __name__ == "__main__":
    app.run(debug=True, port=5001)

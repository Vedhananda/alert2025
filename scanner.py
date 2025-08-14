import requests
import pandas as pd
import time
import numpy as np
from datetime import datetime
import os
import telegram

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
bot = telegram.Bot(token=TELEGRAM_TOKEN)

def get_klines(symbol, interval="1d", limit=250):
    url = "https://api.binance.com/api/v3/klines"
    params = {"symbol": symbol, "interval": interval, "limit": limit}
    data = requests.get(url, params=params).json()
    df = pd.DataFrame(data, columns=[
        "time","open","high","low","close","volume","close_time",
        "quote_asset_vol","trades","taker_buy_base","taker_buy_quote","ignore"
    ])
    df[["open","high","low","close","volume"]] = df[["open","high","low","close","volume"]].astype(float)
    return df

def scan():
    all_pairs = requests.get("https://api.binance.com/api/v3/ticker/price").json()
    usdt_pairs = [p['symbol'] for p in all_pairs if p['symbol'].endswith("USDT")]

    for symbol in usdt_pairs:
        df = get_klines(symbol)
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        day20 = df.iloc[-20]

        sma50 = df["close"].rolling(50).mean().iloc[-1]
        sma200 = df["close"].rolling(200).mean().iloc[-1]

        cond1 = latest["close"] > day20["high"]
        cond2 = prev["volume"] < latest["volume"]
        cond3 = latest["volume"] > (10 / 100)
        cond4 = latest["close"] > prev["high"]
        cond5 = latest["close"] > 20
        cond6 = latest["volume"] > abs(latest["close"])
        cond7 = latest["close"] > sma50
        cond8 = sma50 > sma200
        cond9 = latest["volume"] > 100000

        if all([cond1,cond2,cond3,cond4,cond5,cond6,cond7,cond8,cond9]):
            msg = f"📈 Alert: {symbol}\nClose: {latest['close']}\nVolume: {latest['volume']}"
            bot.send_message(chat_id=CHAT_ID, text=msg)
            print(f"[{datetime.now()}] Sent alert for {symbol}")

while True:
    try:
        scan()
        time.sleep(3600)
    except Exception as e:
        print("Error:", e)
        time.sleep(60)

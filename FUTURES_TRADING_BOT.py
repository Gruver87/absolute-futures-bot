# -*- coding: utf-8 -*-
# FUTURES_TRADING_BOT.py - Фьючерсный торговый бот
# 🔐 DABRANSKI ULADZIMIR PETROVICH | 14.07.1987 | GRODNO

import time
import requests
import hmac
import hashlib
import threading
from datetime import datetime
from flask import Flask, jsonify, render_template_string, request

# ============================================================
# КОНФИГУРАЦИЯ
# ============================================================

MEXC_API_KEY = "ваш_api_key_здесь"
MEXC_API_SECRET = "ваш_api_secret_здесь"
TELEGRAM_TOKEN = "ваш_telegram_token"
TELEGRAM_CHAT_ID = "ваш_chat_id"

COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]

# Параметры фьючерсной торговли
LEVERAGE = 5                    # Плечо 5x
TRADE_SIZE = 10                 # $10 на сделку
MAX_POSITIONS = 3
STOP_LOSS = 3.5
TAKE_PROFIT = 7.0
TRAILING_ACTIVATE = 3.0
TRAILING_DISTANCE = 2.0

balance = 0.0
positions = []
signals = {}
auto_pilot = True
running = True

def sign(p):
    return hmac.new(MEXC_API_SECRET.encode(), p.encode(), hashlib.sha256).hexdigest()

def get_futures_balance():
    try:
        t = int(time.time()*1000)
        sig = sign(f"timestamp={t}")
        r = requests.get(f"https://api.mexc.com/api/v3/futures/account?timestamp={t}&signature={sig}",
                         headers={"X-MEXC-APIKEY": MEXC_API_KEY}, timeout=10)
        if r.status_code == 200:
            return float(r.json().get("free", 0))
    except: pass
    return 0

def get_price(s):
    try:
        r = requests.get(f"https://api.mexc.com/api/v3/ticker/price?symbol={s}", timeout=5)
        if r.status_code == 200:
            return float(r.json().get("price", 0))
    except: pass
    return 0

def futures_open_long(symbol, amount_usd, leverage):
    try:
        price = get_price(symbol)
        if price <= 0: return False
        qty = round((amount_usd * leverage) / price, 6)
        t = int(time.time()*1000)
        params = f"symbol={symbol}&side=BUY&type=MARKET&quantity={qty}&leverage={leverage}&timestamp={t}"
        sig = sign(params)
        r = requests.post(f"https://api.mexc.com/api/v3/futures/order?{params}&signature={sig}",
                          headers={"X-MEXC-APIKEY": MEXC_API_KEY}, timeout=10)
        return r.status_code == 200
    except: return False

def futures_open_short(symbol, amount_usd, leverage):
    try:
        price = get_price(symbol)
        if price <= 0: return False
        qty = round((amount_usd * leverage) / price, 6)
        t = int(time.time()*1000)
        params = f"symbol={symbol}&side=SELL&type=MARKET&quantity={qty}&leverage={leverage}&timestamp={t}"
        sig = sign(params)
        r = requests.post(f"https://api.mexc.com/api/v3/futures/order?{params}&signature={sig}",
                          headers={"X-MEXC-APIKEY": MEXC_API_KEY}, timeout=10)
        return r.status_code == 200
    except: return False

# ... (остальная логика аналогична спот-боту, но для фьючерсов)

print("⚡ ФЬЮЧЕРСНЫЙ ТОРГОВЫЙ БОТ ЗАПУЩЕН")
print(f"💰 Баланс: ${get_futures_balance():.2f}")
print(f"⚡ Плечо: {LEVERAGE}x")

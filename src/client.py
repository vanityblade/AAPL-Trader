import requests
from src.config import BASE_URL, DATA_URL, API_KEY, SECRET_KEY


class AlpacaClient:
    def __init__(self, endpoint=None, api_key=None, secret_key=None):
        self._base = (endpoint or BASE_URL).rstrip("/")
        self._data = DATA_URL
        self._headers = {
            "APCA-API-KEY-ID": api_key or API_KEY,
            "APCA-API-SECRET-KEY": secret_key or SECRET_KEY,
        }

    def _get(self, url, params=None):
        r = requests.get(url, headers=self._headers, params=params)
        r.raise_for_status()
        return r.json()

    def _post(self, url, body):
        r = requests.post(url, headers=self._headers, json=body)
        r.raise_for_status()
        return r.json()

    def get_account(self):
        return self._get(f"{self._base}/account")

    def get_position(self, symbol):
        return self._get(f"{self._base}/positions/{symbol}")

    def place_order(self, symbol, qty, side, order_type="market", time_in_force="day"):
        return self._post(f"{self._base}/orders", {
            "symbol": symbol,
            "qty": str(qty),
            "side": side,
            "type": order_type,
            "time_in_force": time_in_force,
        })

    def get_latest_trade(self, symbol):
        data = self._get(f"{self._data}/stocks/{symbol}/trades/latest", params={"feed": "iex"})
        return data.get("trade", {})

    def is_market_open(self):
        clock = self._get(f"{self._base}/clock")
        return clock.get("is_open", False)

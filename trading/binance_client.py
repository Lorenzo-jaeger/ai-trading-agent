"""
Binance Client — REST API
Suporta: Testnet e Produção
"""
import hmac
import hashlib
import time
from urllib.parse import urlencode

import httpx
from loguru import logger
from app.config import settings


class BinanceClient:
    def __init__(self):
        if settings.binance_testnet:
            self.base_url = "https://testnet.binance.vision/api"
            logger.warning("⚠️  TESTNET ativo — usando dinheiro fictício")
        else:
            self.base_url = "https://api.binance.com/api"
            logger.warning("🔴 PRODUÇÃO ativa — DINHEIRO REAL em uso!")

        self.api_key = settings.binance_api_key
        self.secret_key = settings.binance_secret_key

    def _sign(self, params: dict) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.secret_key.encode(),
            query_string.encode(),
            hashlib.sha256,
        ).hexdigest()

    def _headers(self) -> dict:
        return {"X-MBX-APIKEY": self.api_key}

    async def get_price(self, symbol: str) -> float:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(
                f"{self.base_url}/v3/ticker/price",
                params={"symbol": symbol},
            )
            r.raise_for_status()
            return float(r.json()["price"])

    async def get_klines(self, symbol: str, interval: str = "15m", limit: int = 100) -> list:
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(
                f"{self.base_url}/v3/klines",
                params={"symbol": symbol, "interval": interval, "limit": limit},
            )
            r.raise_for_status()
            return r.json()

    async def get_balance(self, asset: str = "USDT") -> float:
        params = {"timestamp": int(time.time() * 1000)}
        params["signature"] = self._sign(params)

        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.get(
                f"{self.base_url}/v3/account",
                params=params,
                headers=self._headers(),
            )
            r.raise_for_status()
            balances = r.json()["balances"]
            for b in balances:
                if b["asset"] == asset:
                    return float(b["free"])
        return 0.0

    async def create_order(self, symbol: str, side: str, quantity: float) -> dict:
        """
        Envia ordem real (só se TRADING_MODE != paper).
        """
        if settings.trading_mode == "paper":
            logger.info(f"📝 [PAPER] {side} {quantity:.6f} {symbol} — sem execução real")
            return {"status": "PAPER", "side": side, "quantity": quantity}

        params = {
            "symbol": symbol,
            "side": side,       # BUY ou SELL
            "type": "MARKET",
            "quantity": quantity,
            "timestamp": int(time.time() * 1000),
        }
        params["signature"] = self._sign(params)

        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(
                f"{self.base_url}/v3/order",
                params=params,
                headers=self._headers(),
            )
            r.raise_for_status()
            result = r.json()
            logger.info(f"✅ Ordem executada: {result}")
            return result

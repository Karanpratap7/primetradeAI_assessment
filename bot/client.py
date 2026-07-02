"""Binance Futures Testnet API client."""

import hashlib
import hmac
import logging
import os
import time
from typing import Any
from urllib.parse import urlencode

import httpx

logger = logging.getLogger("trading_bot.client")

DEFAULT_BASE_URL = "https://testnet.binancefuture.com"
REQUEST_TIMEOUT = 30.0


class BinanceAPIError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, message: str, status_code: int | None = None, code: int | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.code = code


class BinanceNetworkError(Exception):
    """Raised on network-level failures."""


class BinanceFuturesClient:
    """Thin wrapper around Binance USDT-M Futures REST API (testnet)."""

    def __init__(
        self,
        api_key: str | None = None,
        api_secret: str | None = None,
        base_url: str | None = None,
    ):
        self.api_key = api_key or os.getenv("BINANCE_API_KEY", "")
        self.api_secret = api_secret or os.getenv("BINANCE_API_SECRET", "")
        self.base_url = (base_url or os.getenv("BINANCE_BASE_URL", DEFAULT_BASE_URL)).rstrip("/")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials missing. Set BINANCE_API_KEY and BINANCE_API_SECRET "
                "environment variables or pass them to the client."
            )

    def _sign(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        signed: bool = False,
    ) -> dict[str, Any]:
        params = dict(params or {})

        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = 5000
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{endpoint}"
        headers = {"X-MBX-APIKEY": self.api_key}

        logger.info("API request | %s %s | params=%s", method, endpoint, self._redact_params(params))

        try:
            with httpx.Client(timeout=REQUEST_TIMEOUT) as client:
                response = client.request(method, url, params=params, headers=headers)
        except httpx.TimeoutException as exc:
            logger.error("Network timeout | %s %s", method, endpoint)
            raise BinanceNetworkError("Request timed out. Check your network connection.") from exc
        except httpx.RequestError as exc:
            logger.error("Network error | %s %s | %s", method, endpoint, exc)
            raise BinanceNetworkError(f"Network error: {exc}") from exc

        logger.info("API response | status=%s | body=%s", response.status_code, response.text)

        try:
            payload: dict[str, Any] = response.json()
        except ValueError as exc:
            logger.error("Invalid JSON response | status=%s | body=%s", response.status_code, response.text)
            raise BinanceAPIError(
                f"Invalid JSON response (HTTP {response.status_code}).",
                status_code=response.status_code,
            ) from exc

        if response.status_code >= 400 or "code" in payload and payload.get("code", 0) < 0:
            code = payload.get("code")
            msg = payload.get("msg", "Unknown API error")
            logger.error("API error | code=%s | msg=%s", code, msg)
            raise BinanceAPIError(f"Binance API error [{code}]: {msg}", response.status_code, code)

        return payload

    @staticmethod
    def _redact_params(params: dict[str, Any]) -> dict[str, Any]:
        redacted = dict(params)
        if "signature" in redacted:
            redacted["signature"] = "***"
        return redacted

    def place_order(self, order_params: dict[str, Any]) -> dict[str, Any]:
        """Place a new futures order."""
        return self._request("POST", "/fapi/v1/order", params=order_params, signed=True)

    def get_exchange_info(self, symbol: str | None = None) -> dict[str, Any]:
        """Fetch exchange info, optionally filtered by symbol."""
        params: dict[str, Any] = {}
        if symbol:
            params["symbol"] = symbol
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params)

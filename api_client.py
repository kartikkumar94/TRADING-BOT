import os
import time
import hmac
import hashlib
import logging
from urllib.parse import urlencode
import requests
from requests.exceptions import RequestException

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler("bot.log"), logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

class BinanceFuturesClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise ValueError("API Key and Secret must be provided.")
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _generate_signature(self, query_string: str) -> str:
        """Generates HMAC SHA256 signature for Binance API endpoints."""
        return hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

    def _dispatch_request(self, method: str, endpoint: str, params: dict) -> dict:
        """Handles request execution, signing, and error handling."""
        params['timestamp'] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = self._generate_signature(query_string)
        
        # Append signature to payload
        payload = f"{query_string}&signature={signature}"
        url = f"{self.BASE_URL}{endpoint}"

        try:
            logger.debug(f"Sending {method} request to {url}")
            response = self.session.request(method, url, data=payload)
            response.raise_for_status()
            return response.json()
        except RequestException as e:
            logger.error(f"HTTP Request failed: {e}")
            if response is not None:
                logger.error(f"Binance Error Response: {response.text}")
            raise Exception(f"API Request Error: {e}")

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
        """Places an order on the Binance Futures Testnet."""
        endpoint = "/fapi/v1/order"
        
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": quantity
        }

        if order_type.upper() == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = "GTC" # Good Till Canceled is required for limit orders

        logger.info(f"Placing {order_type} {side} order for {quantity} {symbol}...")
        
        return self._dispatch_request("POST", endpoint, params)
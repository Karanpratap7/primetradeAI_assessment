"""Order placement logic."""

import logging
from typing import Any

from bot.client import BinanceFuturesClient
from bot.validators import OrderRequest

logger = logging.getLogger("trading_bot.orders")


def build_order_params(request: OrderRequest) -> dict[str, str]:
    """Convert a validated OrderRequest into Binance API parameters."""
    params: dict[str, str] = {
        "symbol": request.symbol,
        "side": request.side,
        "type": request.order_type,
        "quantity": request.quantity,
    }

    if request.order_type == "LIMIT":
        params["price"] = request.price  # type: ignore[assignment]
        params["timeInForce"] = request.time_in_force

    if request.order_type == "STOP_MARKET":
        params["stopPrice"] = request.stop_price  # type: ignore[assignment]

    return params


def place_order(client: BinanceFuturesClient, request: OrderRequest) -> dict[str, Any]:
    """Place an order on Binance Futures Testnet."""
    params = build_order_params(request)
    logger.info(
        "Placing order | symbol=%s side=%s type=%s quantity=%s",
        request.symbol,
        request.side,
        request.order_type,
        request.quantity,
    )
    response = client.place_order(params)
    logger.info(
        "Order placed | orderId=%s status=%s executedQty=%s avgPrice=%s",
        response.get("orderId"),
        response.get("status"),
        response.get("executedQty"),
        response.get("avgPrice"),
    )
    return response


def format_order_summary(request: OrderRequest) -> str:
    """Human-readable summary of the order request."""
    lines = [
        "Order Request Summary",
        "---------------------",
        f"  Symbol   : {request.symbol}",
        f"  Side     : {request.side}",
        f"  Type     : {request.order_type}",
        f"  Quantity : {request.quantity}",
    ]
    if request.price:
        lines.append(f"  Price    : {request.price}")
    if request.stop_price:
        lines.append(f"  Stop     : {request.stop_price}")
    if request.order_type == "LIMIT":
        lines.append(f"  TIF      : {request.time_in_force}")
    return "\n".join(lines)


def format_order_response(response: dict[str, Any]) -> str:
    """Human-readable summary of the order response."""
    lines = [
        "Order Response",
        "--------------",
        f"  Order ID     : {response.get('orderId', 'N/A')}",
        f"  Status       : {response.get('status', 'N/A')}",
        f"  Executed Qty : {response.get('executedQty', 'N/A')}",
        f"  Avg Price    : {response.get('avgPrice') or 'N/A'}",
        f"  Symbol       : {response.get('symbol', 'N/A')}",
        f"  Side         : {response.get('side', 'N/A')}",
        f"  Type         : {response.get('type', 'N/A')}",
    ]
    return "\n".join(lines)

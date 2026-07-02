"""Input validation for order parameters."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Literal

OrderSide = Literal["BUY", "SELL"]
OrderType = Literal["MARKET", "LIMIT", "STOP_MARKET"]
TimeInForce = Literal["GTC", "IOC", "FOK"]


class ValidationError(ValueError):
    """Raised when user input fails validation."""


@dataclass(frozen=True)
class OrderRequest:
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: str
    price: str | None = None
    stop_price: str | None = None
    time_in_force: TimeInForce = "GTC"


def _normalize_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not normalized:
        raise ValidationError("Symbol cannot be empty.")
    if not normalized.isalnum():
        raise ValidationError(f"Invalid symbol: {symbol!r}. Use format like BTCUSDT.")
    return normalized


def _normalize_side(side: str) -> OrderSide:
    normalized = side.strip().upper()
    if normalized not in ("BUY", "SELL"):
        raise ValidationError(f"Invalid side: {side!r}. Must be BUY or SELL.")
    return normalized  # type: ignore[return-value]


def _normalize_order_type(order_type: str) -> OrderType:
    normalized = order_type.strip().upper()
    allowed = ("MARKET", "LIMIT", "STOP_MARKET")
    if normalized not in allowed:
        raise ValidationError(
            f"Invalid order type: {order_type!r}. Must be one of: {', '.join(allowed)}."
        )
    return normalized  # type: ignore[return-value]


def _normalize_positive_decimal(value: str, field_name: str) -> str:
    try:
        decimal_value = Decimal(value.strip())
    except (InvalidOperation, AttributeError) as exc:
        raise ValidationError(f"Invalid {field_name}: {value!r}. Must be a positive number.") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than zero (got {value!r}).")

    # Binance expects string quantities/prices without scientific notation
    return format(decimal_value.normalize(), "f").rstrip("0").rstrip(".") or "0"


def validate_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
    stop_price: str | None = None,
    time_in_force: str = "GTC",
) -> OrderRequest:
    """Validate and normalize CLI order parameters."""
    normalized_symbol = _normalize_symbol(symbol)
    normalized_side = _normalize_side(side)
    normalized_type = _normalize_order_type(order_type)
    normalized_quantity = _normalize_positive_decimal(quantity, "quantity")

    normalized_price: str | None = None
    normalized_stop_price: str | None = None
    normalized_tif = time_in_force.strip().upper()

    if normalized_tif not in ("GTC", "IOC", "FOK"):
        raise ValidationError(f"Invalid time-in-force: {time_in_force!r}. Must be GTC, IOC, or FOK.")

    if normalized_type == "LIMIT":
        if not price:
            raise ValidationError("Price is required for LIMIT orders.")
        normalized_price = _normalize_positive_decimal(price, "price")

    if normalized_type == "STOP_MARKET":
        if not stop_price:
            raise ValidationError("Stop price is required for STOP_MARKET orders.")
        normalized_stop_price = _normalize_positive_decimal(stop_price, "stop price")

    if normalized_type == "MARKET" and price:
        raise ValidationError("Price must not be set for MARKET orders.")

    return OrderRequest(
        symbol=normalized_symbol,
        side=normalized_side,
        order_type=normalized_type,
        quantity=normalized_quantity,
        price=normalized_price,
        stop_price=normalized_stop_price,
        time_in_force=normalized_tif,  # type: ignore[arg-type]
    )

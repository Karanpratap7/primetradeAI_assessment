"""CLI entry point for the Binance Futures Testnet trading bot."""

from typing import Optional

import typer
from dotenv import load_dotenv

from bot.client import BinanceAPIError, BinanceFuturesClient, BinanceNetworkError
from bot.logging_config import setup_logging
from bot.orders import format_order_response, format_order_summary, place_order
from bot.validators import ValidationError, validate_order_request

app = typer.Typer(
    name="trading-bot",
    help="Place orders on Binance Futures Testnet (USDT-M).",
    add_completion=False,
)

logger = setup_logging()


def _execute_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
    time_in_force: str = "GTC",
) -> None:
    try:
        request = validate_order_request(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
            time_in_force=time_in_force,
        )
    except ValidationError as exc:
        typer.secho(f"Validation error: {exc}", fg=typer.colors.RED, err=True)
        logger.error("Validation error: %s", exc)
        raise typer.Exit(code=1) from exc

    typer.echo(format_order_summary(request))
    typer.echo()

    try:
        client = BinanceFuturesClient()
        response = place_order(client, request)
    except ValueError as exc:
        typer.secho(f"Configuration error: {exc}", fg=typer.colors.RED, err=True)
        logger.error("Configuration error: %s", exc)
        raise typer.Exit(code=1) from exc
    except BinanceNetworkError as exc:
        typer.secho(f"Network error: {exc}", fg=typer.colors.RED, err=True)
        logger.error("Network error: %s", exc)
        raise typer.Exit(code=1) from exc
    except BinanceAPIError as exc:
        typer.secho(f"API error: {exc}", fg=typer.colors.RED, err=True)
        logger.error("API error: %s", exc)
        raise typer.Exit(code=1) from exc

    typer.echo(format_order_response(response))
    typer.echo()
    typer.secho("Order placed successfully.", fg=typer.colors.GREEN)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    symbol: Optional[str] = typer.Option(None, "--symbol", "-s", help="Trading pair, e.g. BTCUSDT"),
    side: Optional[str] = typer.Option(None, "--side", help="BUY or SELL"),
    order_type: Optional[str] = typer.Option(None, "--type", "-t", help="MARKET, LIMIT, or STOP_MARKET"),
    quantity: Optional[str] = typer.Option(None, "--quantity", "-q", help="Order quantity"),
    price: Optional[str] = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT)"),
    stop_price: Optional[str] = typer.Option(
        None, "--stop-price", help="Stop trigger price (required for STOP_MARKET)"
    ),
    time_in_force: str = typer.Option("GTC", "--tif", help="Time in force for LIMIT: GTC, IOC, FOK"),
    interactive: bool = typer.Option(False, "--interactive", "-i", help="Launch interactive order wizard"),
) -> None:
    """Place orders on Binance Futures Testnet (USDT-M)."""
    if ctx.invoked_subcommand is not None:
        return

    if interactive:
        _run_interactive()
        return

    missing = [name for name, val in [("symbol", symbol), ("side", side), ("type", order_type), ("quantity", quantity)] if not val]
    if missing:
        typer.echo(ctx.get_help())
        raise typer.Exit(code=1)

    _execute_order(
        symbol=symbol,  # type: ignore[arg-type]
        side=side,  # type: ignore[arg-type]
        order_type=order_type,  # type: ignore[arg-type]
        quantity=quantity,  # type: ignore[arg-type]
        price=price,
        stop_price=stop_price,
        time_in_force=time_in_force,
    )


def _run_interactive() -> None:
    """Interactive menu for placing orders (enhanced CLI UX)."""
    typer.echo("=== Binance Futures Testnet Trading Bot ===\n")

    symbol = typer.prompt("Symbol (e.g. BTCUSDT)", default="BTCUSDT")
    side = typer.prompt("Side (BUY/SELL)", default="BUY")
    order_type = typer.prompt("Order type (MARKET/LIMIT/STOP_MARKET)", default="MARKET")
    quantity = typer.prompt("Quantity", default="0.001")

    price: Optional[str] = None
    stop_price: Optional[str] = None
    time_in_force = "GTC"

    if order_type.upper() == "LIMIT":
        price = typer.prompt("Limit price")
        time_in_force = typer.prompt("Time in force (GTC/IOC/FOK)", default="GTC")
    elif order_type.upper() == "STOP_MARKET":
        stop_price = typer.prompt("Stop price")

    typer.echo()
    _execute_order(symbol, side, order_type, quantity, price, stop_price, time_in_force)


def run() -> None:
    """Load environment variables and run the CLI."""
    load_dotenv()
    try:
        app()
    except typer.Exit:
        raise
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        typer.secho(f"Unexpected error: {exc}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    run()

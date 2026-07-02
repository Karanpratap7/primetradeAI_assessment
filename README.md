# Binance Futures Testnet Trading Bot

A small Python CLI application that places orders on **Binance Futures Testnet (USDT-M)** with structured code, logging, and error handling.

## Features

- Place **MARKET** and **LIMIT** orders (BUY / SELL)
- Bonus: **STOP_MARKET** order type
- CLI via [Typer](https://typer.tiangolo.com/) with validation
- Interactive mode for guided order entry
- API client layer separated from CLI
- Request/response/error logging to `logs/trading_bot.log`

## Prerequisites

- Python 3.10+
- Binance Futures Testnet account and API keys

## Setup

### 1. Get Testnet API credentials

1. Register at [Binance Futures Testnet](https://testnet.binancefuture.com).
2. Generate API Key and Secret from the testnet dashboard.

### 2. Install dependencies

```bash
cd trading_bot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set your credentials:

```
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

> **Note:** If `testnet.binancefuture.com` is unavailable, try `https://demo-fapi.binance.com` as `BINANCE_BASE_URL`.

## How to Run

All commands are run from the `trading_bot` directory.

### Place a MARKET BUY order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a LIMIT SELL order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

### Place a STOP_MARKET order (bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 45000
```

### Interactive mode

```bash
python cli.py --interactive
```

### CLI options

| Option | Description |
|--------|-------------|
| `--symbol`, `-s` | Trading pair (e.g. `BTCUSDT`) |
| `--side` | `BUY` or `SELL` |
| `--type`, `-t` | `MARKET`, `LIMIT`, or `STOP_MARKET` |
| `--quantity`, `-q` | Order size |
| `--price`, `-p` | Limit price (required for LIMIT) |
| `--stop-price` | Trigger price (required for STOP_MARKET) |
| `--tif` | Time in force for LIMIT: `GTC`, `IOC`, `FOK` (default: `GTC`) |

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API client wrapper
│   ├── orders.py          # Order placement logic
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup
├── cli.py                 # CLI entry point
├── logs/
│   └── examples/          # Sample log excerpts (MARKET + LIMIT)
├── requirements.txt
├── .env.example
└── README.md
```

## Logging

Logs are written to `logs/trading_bot.log` and include:

- API request method, endpoint, and parameters (signature redacted)
- API response status and body
- Validation, network, and API errors

Example log excerpts from test orders are in `logs/examples/`.

## Assumptions

- **USDT-M Futures only** (not spot or COIN-M).
- **Testnet only** — no mainnet trading.
- Credentials are loaded from environment variables via `.env`.
- Default testnet URL follows the assignment: `https://testnet.binancefuture.com`.
- Account leverage and margin mode are managed on the testnet UI, not by this bot.
- Minimum quantity/price precision follows Binance symbol filters (invalid values return API errors).

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Invalid CLI input | Validation message, exit code 1 |
| Missing API keys | Configuration error message |
| Network failure | Timeout/connection error logged and displayed |
| Binance API error | Error code and message from API |

## License

MIT — for assignment submission purposes.

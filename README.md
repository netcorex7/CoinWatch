# CoinWatch

**CoinWatch** is a Python-based price monitoring tool for 18-karat Parsian gold coins listed on Digikala.

It collects product information, identifies supported coin weights, checks prices against configurable thresholds, tracks price and stock changes using SQLite, and sends notifications through Telegram or Bale.

## Features

- Fetches product listings from Digikala.
- Identifies Parsian gold coins using product titles.
- Supports Persian and Arabic numerals.
- Extracts coin weights from numeric, Persian word-based, and Sowt formats.
- Detects multi-coin packages and calculates the price per coin.
- Applies configurable minimum and maximum price thresholds.
- Tracks product prices and stock status using SQLite.
- Detects relevant events:
  - New offers entering the configured price range.
  - Price changes.
  - Back-in-stock events.
  - Out-of-stock events.
- Sends notifications through Telegram or Bale.
- Avoids duplicate notifications.
- Supports debug mode for troubleshooting.

## How It Works

1. CoinWatch searches Digikala using the keywords defined in `config.py`.
2. Product information is extracted, including title, seller, price, stock status, and product URL.
3. Persian and Arabic numerals are normalized.
4. Product titles are analyzed to identify supported coin weights and package quantities.
5. The price per coin is calculated for multi-coin packages.
6. Products are matched against the weight and price rules configured in `config.py`.
7. Product information and changes are stored in an SQLite database.
8. Relevant events and newly qualifying offers are reported through the selected notification provider.

The first run establishes a baseline and does not send regular offer notifications.

## Project Structure

```text
coinwatch/
├── main.py
├── config.py
├── matcher.py
├── storage.py
├── run.sh
├── requirements.txt
├── .env.example
├── .gitignore
│
├── sources/
│   ├── __init__.py
│   └── digikala.py
│
└── notifications/
    ├── __init__.py
    ├── manager.py
    ├── telegram.py
    └── bale.py
```

## Requirements

- Python 3.10 or newer
- Linux (recommended: Raspberry Pi OS or Ubuntu)
- Internet connection
- Telegram Bot or Bale Bot credentials
- SQLite (included with standard Python installations)

The scheduled runner also requires:

- `flock`
- `timeout`

## Installation

Clone the repository:

```bash
git clone https://github.com/netcorex7/CoinWatch.git
cd CoinWatch
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create your environment file:

```bash
cp .env.example .env
```

Edit `.env` and select your notification provider.

### Telegram

```dotenv
NOTIFICATION_PROVIDER=telegram

TELEGRAM_BOT_TOKEN=your_telegram_bot_token
TELEGRAM_CHAT_ID=your_telegram_chat_id
```

### Bale

```dotenv
NOTIFICATION_PROVIDER=bale

BALE_TOKEN=your_bale_bot_token
BALE_CHAT_ID=your_bale_chat_id
```

Only one notification provider is selected at a time. CoinWatch does not automatically switch providers if notification delivery fails.

### Price and Product Rules

Edit `config.py` to customize:

- Search keywords.
- Supported coin weights.
- Minimum and maximum prices.
- Price offset.
- Price-change alert threshold.
- Maximum pages per keyword.
- Request delay.

Price thresholds are defined in Toman. The configured price offset is subtracted from both the minimum and maximum thresholds.

The values in `config.py`, including `RULES` and `PRICE_OFFSET_TOMAN`, are example settings based on the author's market observations at the time of development. They may become outdated as market prices change.

Before running CoinWatch, review and update these values according to your own requirements and current market prices. These settings are not universal defaults and are not automatically updated.

## Running CoinWatch

Run manually:

```bash
python main.py
```

Run in debug mode:

```bash
python main.py --debug
```

Debug mode displays additional product matching information and can save the raw Digikala response to `dk_last.json` when no products are parsed.

## Scheduled Execution

The included `run.sh` script is designed for scheduled execution on Linux systems.

Make it executable:

```bash
chmod +x run.sh
```

Run it:

```bash
./run.sh
```

The script:

- Uses the project's virtual environment.
- Creates a logs directory.
- Prevents overlapping executions using `flock`.
- Limits each execution to 15 minutes.
- Stores execution output in `logs/cron.log`.

It can also be scheduled through Cron.

## Data Storage

CoinWatch uses SQLite to store product information and track changes.

Runtime files such as the database, logs, notification state, and local environment configuration are not intended to be committed to the Git repository.

## Limitations

- Digikala is currently the supported product data source.
- Product extraction depends on Digikala's API response structure, which may change.
- Product identification depends on product titles and the configured matching rules.
- Price thresholds require manual configuration and maintenance.
- Notification delivery requires valid bot credentials and network access.
- CoinWatch monitors prices only; it does not execute purchases or trades.

## AI Development Disclosure

The code in this project was generated using AI tools. CoinWatch is an AI-assisted software project.

## License

CoinWatch is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

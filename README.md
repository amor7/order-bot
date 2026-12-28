# Telegram Order Bot

**[فارسی](README.fa.md)**

A Telegram bot that takes orders for cafes, restaurants and small shops. Customers order in Persian, Turkish or English, and the owner manages everything inside Telegram.

## Features

**For customers**

- Menu with categories, a cart and quantity buttons
- Checkout with name, phone number, address and a note
- Order history and a message whenever the order status changes

**For the shop owner**

- A notification for every new order, with buttons to confirm, deliver or cancel it
- Add, hide, delete and reprice products without touching the code
- Statistics for the last day and month, best sellers and a CSV export
- Several admins

**Demo mode** lets visitors try both sides. They see only their own orders in the admin panel and cannot change the menu.

**Built with:** Python, aiogram 3, SQLite, Docker

## Before you start

1. Create a bot with [@BotFather](https://t.me/BotFather) and keep the token private.
2. Get your numeric ID from [@userinfobot](https://t.me/userinfobot).

## Install on Ubuntu or Debian

```bash
curl -fsSL https://raw.githubusercontent.com/amor7/order-bot/main/install.sh | sudo bash
```

The script asks for the settings and runs the bot as a service that starts again after a reboot. Run the same command to update. Your settings and orders are kept.

## Run with Docker

```bash
git clone https://github.com/amor7/order-bot.git && cd order-bot
cp .env.example .env && nano .env
docker compose up -d --build
```

## Settings

| Variable | Description |
|---|---|
| `BOT_TOKEN` | Token from BotFather |
| `ADMIN_IDS` | Numeric IDs of the admins, separated by commas |
| `SHOP_NAME` | Name shown in the welcome message |
| `CURRENCY` | Currency shown next to prices |
| `CONTACT` | Shown under the Contact button |
| `DB_PATH` | Database file |
| `DEMO` | `1` turns on demo mode |

The first run creates a sample cafe menu. Open the panel with `/admin` to change it.

## Development

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests simulate whole conversations and do not need a token or a network connection.

## Limitations

- Payment is not included. The shop agrees on it with the customer, for example cash on delivery.
- Prices are whole numbers.
- An unfinished checkout is lost if the bot restarts. The cart and the orders are kept.
- Categories are created on the first run and cannot be edited in the panel yet.

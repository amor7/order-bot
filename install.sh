#!/usr/bin/env bash
# Installs or updates the bot on Ubuntu/Debian: sudo bash install.sh
set -euo pipefail

APP_DIR="${APP_DIR:-/opt/order-bot}"
REPO="https://github.com/amor7/order-bot.git"
SERVICE=order-bot
APP_USER=orderbot

[ "$(id -u)" -eq 0 ] || { echo "Run this script with sudo."; exit 1; }

apt-get update -qq
apt-get install -y -qq git python3 python3-venv >/dev/null

if [ -d "$APP_DIR/.git" ]; then
    git -C "$APP_DIR" pull --ff-only
else
    git clone --depth 1 "$REPO" "$APP_DIR"
fi

id "$APP_USER" >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin "$APP_USER"

[ -d "$APP_DIR/.venv" ] || python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install -q -r "$APP_DIR/requirements.txt"

if [ ! -f "$APP_DIR/.env" ]; then
    exec 3</dev/tty
    ask() {
        local value
        read -r -u 3 -p "$1 [$2]: " value
        printf '%s' "${value:-$2}"
    }
    token=""
    while ! [[ "$token" =~ ^[0-9]+:[A-Za-z0-9_-]+$ ]]; do
        read -r -s -u 3 -p "Bot token from @BotFather (hidden while typing): " token
        echo
    done
    admins=""
    while ! [[ "$admins" =~ ^[0-9]+(,[0-9]+)*$ ]]; do
        read -r -u 3 -p "Your numeric Telegram ID (from @userinfobot): " admins
        admins="${admins// /}"
    done
    shop=$(ask "Shop name" "Lale Cafe")
    currency=$(ask "Currency" "TL")
    contact=$(ask "Contact" "@your_username")
    demo=$(ask "Demo mode? 1 = yes, 0 = no" "0")
    (
        umask 077
        clean() { printf '%s' "$1" | tr -d "'\\\\"; }
        cat > "$APP_DIR/.env" <<EOF
BOT_TOKEN=$token
ADMIN_IDS=$admins
SHOP_NAME='$(clean "$shop")'
CURRENCY='$(clean "$currency")'
CONTACT='$(clean "$contact")'
DB_PATH=data/shop.db
DEMO=$(clean "$demo")
EOF
    )
fi

mkdir -p "$APP_DIR/data"
chown -R "$APP_USER:$APP_USER" "$APP_DIR/data" "$APP_DIR/.env"

cat > "/etc/systemd/system/$SERVICE.service" <<EOF
[Unit]
Description=Telegram order bot
After=network-online.target
Wants=network-online.target

[Service]
User=$APP_USER
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/.venv/bin/python -m shopbot
Restart=always
RestartSec=5
NoNewPrivileges=true
ProtectSystem=strict
ReadWritePaths=$APP_DIR/data

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable -q "$SERVICE"
systemctl restart "$SERVICE"
sleep 4
if systemctl is-active -q "$SERVICE"; then
    echo "The bot is running. Logs: journalctl -u $SERVICE -f"
else
    echo "The bot did not start. Last log lines:"
    journalctl -u "$SERVICE" -n 15 --no-pager
    exit 1
fi

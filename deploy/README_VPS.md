# Развёртывание Mini App и бота на VPS (coolpizzadomain.mooo.com)

## 1. DNS и порты
- В панели домена `mooo.com` должна быть A-запись `coolpizzadomain.mooo.com` -> IP вашего VPS.
- На VPS должны быть открыты порты `80` и `443` (UFW: `sudo ufw allow 80,443/tcp`).

## 2. Установка пакетов на VPS (Ubuntu / Debian)
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip nginx certbot python3-certbot-nginx git
```

## 3. Копирование проекта и виртуальное окружение
```bash
sudo mkdir -p /opt/TgBotITTOPJournal
# Скопируйте файлы проекта в /opt/TgBotITTOPJournal (через git clone или scp)
cd /opt/TgBotITTOPJournal
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```

## 4. Настройка `.env` для продакшена
Создайте `/opt/TgBotITTOPJournal/.env` (на основе `.env.example`, **без** `WEBAPP_DEV_USER_ID`):
```env
BOT_TOKEN=ВАШ_ТОКЕН_БОТА
WEBAPP_URL=https://coolpizzadomain.mooo.com
WEBAPP_HOST=127.0.0.1
WEBAPP_PORT=8080
SCHEDULE_CHECK_INTERVAL=300
```

## 5. Настройка Nginx + SSL (Let's Encrypt)
```bash
sudo cp /opt/TgBotITTOPJournal/deploy/nginx-coolpizzadomain.conf /etc/nginx/sites-available/coolpizzadomain.mooo.com
sudo ln -sf /etc/nginx/sites-available/coolpizzadomain.mooo.com /etc/nginx/sites-enabled/coolpizzadomain.mooo.com
sudo nginx -t
sudo systemctl reload nginx

# Выпуск бесплатного HTTPS-сертификата и автонастройка редиректа 80 -> 443:
sudo certbot --nginx -d coolpizzadomain.mooo.com
```

## 6. Запуск бота в фоне через systemd
```bash
sudo cp /opt/TgBotITTOPJournal/deploy/tgbot-ittop.service /etc/systemd/system/tgbot-ittop.service
sudo systemctl daemon-reload
sudo systemctl enable --now tgbot-ittop
sudo systemctl status tgbot-ittop
```

## 7. Проверка
- Проверить healthcheck: `curl https://coolpizzadomain.mooo.com/health` (должно вернуть `{"ok": true, "status": "up"}`).
- Посмотреть логи бота: `sudo journalctl -u tgbot-ittop -f`.

#!/bin/bash
set -e

echo "🚀 Деплой Nutrition Bot..."

PROJECT_DIR="/root/nutrition-bot"
SERVICE_NAME="nutrition-bot"

# 1. Остановить старые процессы бота
echo "⏹️ Останавливаю старые процессы..."
pkill -9 -f "python.*bot/main.py" || true
pkill -9 -f "venv/bin/python" || true
sleep 2

# 2. Освободить порт 8080 если занят
echo "🧹 Проверяю порт 8080..."
PID_8080=$(lsof -t -i:8080 2>/dev/null || true)
if [ -n "$PID_8080" ]; then
    echo "   Порт 8080 занят PID $PID_8080, убиваю..."
    kill -9 "$PID_8080" || true
    sleep 1
fi

# 3. Удалить webapp если есть
echo "🗑️ Удаляю webapp..."
rm -rf "$PROJECT_DIR/webapp"

# 4. Проверить .env
echo "🔑 Проверяю .env..."
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo "❌ Файл .env не найден! Создай его:"
    echo "   cp $PROJECT_DIR/.env.example $PROJECT_DIR/.env"
    echo "   nano $PROJECT_DIR/.env"
    exit 1
fi

# 5. Создать/обновить systemd сервис
echo "⚙️ Настраиваю systemd..."
cat > /etc/systemd/system/$SERVICE_NAME.service << 'EOF'
[Unit]
Description=Nutrition Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/nutrition-bot
ExecStart=/root/nutrition-bot/venv/bin/python /root/nutrition-bot/bot/main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable $SERVICE_NAME

# 6. Запустить бота
echo "▶️ Запускаю бота..."
systemctl restart $SERVICE_NAME

sleep 2

# 7. Проверить статус
if systemctl is-active --quiet $SERVICE_NAME; then
    echo "✅ Бот успешно запущен!"
    echo ""
    echo "📋 Команды для управления:"
    echo "   systemctl status $SERVICE_NAME"
    echo "   journalctl -u $SERVICE_NAME -f"
    echo "   systemctl restart $SERVICE_NAME"
    echo "   systemctl stop $SERVICE_NAME"
else
    echo "❌ Ошибка запуска! Смотри логи:"
    echo "   journalctl -u $SERVICE_NAME -n 50"
    exit 1
fi

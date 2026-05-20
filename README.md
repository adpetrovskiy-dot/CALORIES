# Nutrition Bot + Telegram Web App Store

Проект включает:
- `bot/` — Telegram-бот (aiogram) для КБЖУ.
- `backend/` — FastAPI API для магазина курсов, создания платежей и вебхуков.
- `frontend/` — Telegram Web App (мини-приложение) с витриной курсов.

## Курсы в магазине

1. `Базовый курс` — `1000 ₽`
2. `Продвинутый курс` — `3000 ₽`
3. `VIP курс` — `5000 ₽`

## Оплаты

- `YooKassa (YooMoney)` — основной способ.
- `Crypto` — через `NOWPayments`.

После успешной оплаты:
- заказ помечается как `paid` в SQLite;
- пользователю в Telegram отправляется сообщение с кодом доступа и ссылкой на курс.

## Структура

```text
.
├── backend/
│   ├── main.py
│   ├── config.py
│   ├── courses.py
│   ├── db.py
│   ├── notifier.py
│   ├── schemas.py
│   ├── security.py
│   └── payments/
│       ├── yookassa.py
│       └── nowpayments.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── bot/
│   ├── main.py
│   ├── config.py
│   ├── keyboards.py
│   └── handlers/
│       ├── onboarding.py
│       ├── food.py
│       ├── stats.py
│       └── store.py
├── .env.example
└── requirements.txt
```

## Настройка `.env`

Скопируй:

```bash
cp .env.example .env
```

Заполни ключи:

1. `BOT_TOKEN` — токен Telegram-бота (BotFather).
2. `YOOKASSA_SHOP_ID` и `YOOKASSA_SECRET_KEY` — из кабинета YooKassa.
3. `NOWPAYMENTS_API_KEY` и `NOWPAYMENTS_IPN_SECRET` — из NOWPayments.
4. `WEBAPP_URL` — публичный URL мини-приложения (например `https://your-domain.com/webapp`).
5. `APP_BASE_URL` — публичный базовый URL backend.
6. `COURSE_*_LINK` — реальные ссылки на материалы курсов.

## Установка

```bash
pip install -r requirements.txt
```

## Запуск локально

Нужны два процесса.

### 1) Backend (FastAPI)

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Web App будет доступен по:

- `http://localhost:8000/webapp`

### 2) Telegram-бот

```bash
python bot/main.py
```

## Настройка Telegram Web App кнопки

В `.env`:

```env
WEBAPP_URL=https://your-domain.com/webapp
```

В боте появится кнопка `Открыть магазин`, которая открывает Web App внутри Telegram.

## Вебхуки платежей

### YooKassa

Webhook URL:

- `https://your-domain.com/webhooks/yookassa`

Что проверяется:
- IP-адрес отправителя по списку YooKassa (`VERIFY_YOOKASSA_IP=true`);
- повторная проверка платежа через API YooKassa (`status == succeeded`);
- связь платежа с внутренним `order_id` через `metadata`.

### NOWPayments

Webhook URL:

- `https://your-domain.com/webhooks/nowpayments`

Что проверяется:
- HMAC-подпись в заголовке `x-nowpayments-sig` (`VERIFY_NOWPAYMENTS_SIGNATURE=true`);
- статус `payment_status == finished`;
- соответствие `order_id` внутреннему заказу.

## База данных

Используется SQLite (`DATABASE_PATH`), backend создает таблицы:

- `store_users`
- `store_purchases`

Статусы заказа:
- `pending`
- `paid`

## Быстрая проверка

1. Открой бота и нажми `Открыть магазин`.
2. Выбери курс, нажми `Купить`, выбери способ оплаты.
3. Проведи тестовую оплату в платежной системе.
4. Убедись, что бот отправил доступ после webhook.


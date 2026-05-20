# RUNBOOK: запуск и управление ботом

## 1) Что это за сервисы

Проект состоит из 2 процессов:

- `backend` (FastAPI) — API + мини-апп + админка.
- `bot` (aiogram) — Telegram-бот, обработка команд, лимитов и уведомлений.

Основные URL:

- Мини-апп: `http://localhost:8000/webapp` (или ваш домен `/webapp`).
- Админка: `http://localhost:8000/admin` (или ваш домен `/admin`).
- Health-check: `http://localhost:8000/api/health`.

## 2) Обязательные переменные в `.env`

Минимум для работы:

- `BOT_TOKEN=...`
- `DATABASE_PATH=bot.db`
- `WEBAPP_URL=.../webapp`
- `ADMIN_PANEL_TOKEN=...` (вход в админку)

Рекомендуемые:

- `SUPPORT_USERNAME=...`
- `APP_BASE_URL=...`
- `BACKEND_HOST=0.0.0.0`
- `BACKEND_PORT=8000`

Пример см. в `.env.example`.

## 3) Установка зависимостей

```powershell
pip install -r requirements.txt
```

## 4) Локальный запуск (Windows / PowerShell)

### Backend

```powershell
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### Bot

```powershell
python bot/main.py
```

Запускать в 2 отдельных терминалах.

## 5) Запуск в фоне (Windows)

```powershell
Start-Process -FilePath python -ArgumentList '-m','uvicorn','backend.main:app','--host','0.0.0.0','--port','8000' -WorkingDirectory 'C:\path\to\WWWPROJECT' -WindowStyle Hidden -RedirectStandardOutput 'backend_out.log' -RedirectStandardError 'backend_err.log'

Start-Process -FilePath python -ArgumentList 'bot/main.py' -WorkingDirectory 'C:\path\to\WWWPROJECT' -WindowStyle Hidden -RedirectStandardOutput 'bot_out.log' -RedirectStandardError 'bot_err.log'
```

Проверка, что процессы живы:

```powershell
Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and ( $_.CommandLine -like '*uvicorn backend.main:app*' -or $_.CommandLine -like '*bot/main.py*' ) } | Select-Object ProcessId,CommandLine
```

## 6) Перезапуск сервисов

### Перезапуск backend

```powershell
$p = Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -like '*uvicorn backend.main:app*' } | Select-Object -First 1
if ($p) { Stop-Process -Id $p.ProcessId -Force }
Start-Process -FilePath python -ArgumentList '-m','uvicorn','backend.main:app','--host','0.0.0.0','--port','8000' -WorkingDirectory 'C:\path\to\WWWPROJECT' -WindowStyle Hidden -RedirectStandardOutput 'backend_out.log' -RedirectStandardError 'backend_err.log'
```

### Перезапуск bot

```powershell
$p = Get-CimInstance Win32_Process | Where-Object { $_.Name -eq 'python.exe' -and $_.CommandLine -like '*bot/main.py*' } | Select-Object -First 1
if ($p) { Stop-Process -Id $p.ProcessId -Force }
Start-Process -FilePath python -ArgumentList 'bot/main.py' -WorkingDirectory 'C:\path\to\WWWPROJECT' -WindowStyle Hidden -RedirectStandardOutput 'bot_out.log' -RedirectStandardError 'bot_err.log'
```

## 7) Логи

```powershell
Get-Content backend_out.log -Tail 100
Get-Content backend_err.log -Tail 100
Get-Content bot_out.log -Tail 100
Get-Content bot_err.log -Tail 100
```

Нормальные признаки работы:

- backend: `Uvicorn running on http://0.0.0.0:8000`
- bot: `Run polling for bot ...`

## 8) Управление через админку

1. Откройте `/admin`.
2. Вставьте `ADMIN_PANEL_TOKEN`.
3. Доступно:
- редактирование тарифов (`title`, `price_rub`, `daily_limit`, `is_active`),
- изменение `support_username`,
- статистика и аналитика,
- таблица пользователей,
- кастомный CSS-дизайн админки.

## 9) Тарифы и лимиты

Тарифы хранятся в БД (`subscription_plans`) и применяются в боте автоматически.

- `free` — 5 вводов/день
- `extended` — 20 вводов/день
- `full` — без ограничений

Лимит считается по локальной дате приложения.

## 10) Уведомления

Реализовано:

- Напоминание добавить еду (если сегодня нет записей), 1 раз в день.
- Предупреждения о лимите при остатке `2`, `1`, `0`.

## 11) Быстрая проверка API

```powershell
python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=10).read().decode())"
```

Ожидается: `{"status":"ok"}`

## 12) Частые проблемы

1. Мини-апп показывает старую версию.
- Закройте mini app в Telegram полностью и откройте снова.
- При необходимости увеличьте `?v=...` у подключаемых `admin.js/app.js`.

2. 401 в админке.
- Неверный `ADMIN_PANEL_TOKEN`.
- После изменения `.env` обязательно перезапустите backend.

3. Бот не отвечает.
- Проверить `BOT_TOKEN`.
- Проверить polling в `bot_out.log`.
- Проверить сетевые ошибки в `bot_err.log`.

4. В мини-аппе появляется экран `Visit Site`.
- Проверьте, что `WEBAPP_URL` в `.env` начинается с `https://` и указывает на актуальный публичный домен.
- В `@BotFather` откройте `Bot Settings -> Configure Mini App` и укажите тот же домен/URL.
- После смены URL перезапустите `backend` и `bot`, затем полностью закройте и заново откройте чат с ботом.

## 13) Резервная копия БД

Быстрый бэкап:

```powershell
Copy-Item -Path .\bot.db -Destination .\backup\bot_$(Get-Date -Format 'yyyyMMdd_HHmmss').db
```

Перед крупными изменениями тарифов/логики рекомендуется делать бэкап.

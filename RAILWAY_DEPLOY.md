# 🚀 Деплой на Railway

## Что такое Railway
Railway — облачный хостинг с бесплатным тарифом (500 часов/мес ≈ 20 дней непрерывной работы). Бот будет работать 24/7.

---

## 📋 Подготовка

### 1. Зарегистрируйся на Railway
👉 https://railway.app

### 2. Установи Railway CLI (опционально)
```bash
npm install -g @railway/cli
```

---

## 🔧 Настройка проекта

### 1. Загрузи код на GitHub
```bash
git init
git add .
git commit -m "ready for railway"
git branch -M main
git remote add origin https://github.com/ТВОЙ_НИК/nutrition-bot.git
git push -u origin main
```

### 2. Создай проект на Railway

**Способ 1 — через сайт:**
1. Зайди на https://railway.app/dashboard
2. Нажми **"New Project"** → **"Deploy from GitHub repo"**
3. Выбери свой репозиторий

**Способ 2 — через CLI:**
```bash
railway login
railway init
railway link
```

---

## 🔐 Переменные окружения

Важно! Файл `.env` **не загружается** на Railway. Нужно добавить переменные вручную:

1. В Railway Dashboard зайди в свой проект
2. Перейди во вкладку **"Variables"**
3. Добавь переменные:

| Переменная | Значение |
|-----------|----------|
| `BOT_TOKEN` | `8842937806:AAFfeb7-Uufn7IyudIyhj8XXau7IJrY4MoM` |
| `DATABASE_PATH` | `bot.db` |

⚠️ **База данных SQLite будет сбрасываться при каждом деплое!** Это нормально для MVP — пользователи просто пройдут онбординг заново.

---

## 🚀 Деплой

### Через сайт:
Railway автоматически деплоит при пуше в `main`. Просто запушь изменения.

### Через CLI:
```bash
railway up
```

---

## 📊 Мониторинг

После деплоя:
1. Зайди в **"Deployments"** в Railway Dashboard
2. Нажми на деплой → **"View Logs"** — увидишь логи бота
3. Если всё ок, увидишь:
   ```
   INFO:aiogram.dispatcher:Start polling
   ```

---

## 🔄 Обновление бота

Просто запушь изменения в GitHub:
```bash
git add .
git commit -m "обновление"
git push
```
Railway автоматически пересоберёт и перезапустит бота.

---

## 💰 Тарифы Railway

| Тариф | Цена | Лимит |
|-------|------|-------|
| **Hobby** (бесплатный) | $0 | 500 часов/мес + $5 кредит |
| **Pro** | $5/мес | Безлимитно |

На бесплатном тарифе бот работает ~20 дней в месяц. Для полного месяца нужен Pro ($5).

---

## 🆘 Если что-то не работает

1. **Бот не отвечает** — проверь логи в Railway Dashboard → Logs
2. **Ошибка `BOT_TOKEN not set`** — добавь переменную в Railway Variables
3. **База сбрасывается** — это нормально для SQLite на Railway. Для сохранения данных нужен PostgreSQL (сложнее) или Pro-план с Volume.

---

## 🎯 Быстрый старт (команды)

```bash
# Установка CLI
npm install -g @railway/cli

# Логин
railway login

# Инициализация проекта
railway init

# Деплой
railway up

# Просмотр логов
railway logs
```

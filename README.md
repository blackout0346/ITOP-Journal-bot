# ITOP-Journal-bot

Telegram-бот и **Telegram Mini App** для электронного журнала **ITTOP Academy** (`journal.top-academy.ru`) на базе `pyTelegramBotAPI` (`AsyncTeleBot`), `aiohttp`, `ittop-academy-api`, **PostgreSQL** (`SQLAlchemy` + `asyncpg`) и **Redis**.

Бот поддерживает одновременную работу нескольких студентов: каждый студент входит в свой аккаунт Журнала (через бота или прямо в Mini App) и получает персональные данные и уведомления.

---

## Возможности

- **Авторизация и безопасность**:
  - Вход в один шаг (`/login логин пароль` или через форму в Mini App).
  - Проверка подписи `Telegram.WebApp.initData` (`HMAC-SHA256`) на сервере Mini App.
  - Автоматическое удаление сообщений с паролем в чате.
- **Расписание (в Mini App и боте)**:
  - **Сегодня**, **Завтра**, **Период**, **События**.
  - **Неделя** — в виде FAQ-аккордеона (дни Пн–Вс кнопками, раскрытие по клику с автозакрытием предыдущего дня).
  - **Месяц** — календарная таблица на 7 колонок (Пн–Вс).
- **Домашние задания**:
  - Вкладки по статусам: **Текущее**, **Просроченные**, **Проверяются**, **Удалённые**.
  - Скачивание прикреплённых файлов задания и ответа.
  - Форма отправки ДЗ: загрузка файла (кроме `.txt` и `.csv`), текстовый ответ, затраченное время (`чч:мм`), оценка урока (звёзды + теги + комментарий), удаление черновика/ответа.
- **Учёба и рейтинг**:
  - Топ лидеров группы и потока с аватарами.
  - Экзамены, посещения, графики прогресса и среднего балла, академическая успеваемость, четвертные оценки, учебный план, счётчики.
- **Профиль**:
  - Фото профиля, ФИО, группа, поток, возраст, топкоины/баллы, место в рейтинге, достижения на русском языке и настройки.
- **Уведомления об изменении расписания**:
  - Фоновый мониторинг расписания на сегодня и завтра (`SCHEDULE_CHECK_INTERVAL`).
  - Мгновенные push-уведомления в Telegram при добавлении, отмене или изменении пары (время, предмет, кабинет, преподаватель).

---

## Структура проекта

```text
TgBotITTOPJournal/
├── main.py                  # Точка входа: запуск AsyncTeleBot, Mini App сервера и мониторинга
├── config.py                # Загрузка конфигурации из переменных окружения и .env
├── requirements.txt         # Зависимости для pip
├── pyproject.toml           # Описание проекта и зависимостей (Python >= 3.10)
├── uv.lock                  # Lock-файл зависимостей для uv
├── Dockerfile               # Образ Docker (python:3.12-slim)
├── docker-compose.yml       # Запуск сервисов: PostgreSQL, Redis и бот (127.0.0.1:8080)
│
├── model/                   # ORM-модели SQLAlchemy (учётные данные пользователей)
├── store/                   # Подключение к PostgreSQL и шифрованное хранилище сессий/кредов
├── Services/                # Слой работы с ittop-academy-api, Redis-кэшем и сессиями
├── Controllers/             # Бизнес-сценарии, форматирование ответов и уведомлений
├── View/                    # Обработчики команд и клавиатур Telegram-бота
├── WebApp/                  # HTTP-сервер Mini App (aiohttp) и фронтенд (static/)
├── deploy/                  # Конфиги Nginx, systemd и инструкция для VPS
└── tests/                   # Юнит-тесты (уведомления, кэш Redis, PostgreSQL-сессии, пагинация ДЗ)
```

---

## Переменные окружения (`.env`)

Создайте файл `.env` в корне проекта и заполните значения:

| Переменная | Описание | По умолчанию |
|---|---|---|
| `BOT_TOKEN` | Токен Telegram-бота от `@BotFather` | — (обязательно) |
| `WEBAPP_URL` | Публичный HTTPS-адрес Mini App (например `https://coolpizzadomain.mooo.com`) | `""` |
| `WEBAPP_HOST` | Хост HTTP-сервера Mini App | `0.0.0.0` |
| `WEBAPP_PORT` | Порт HTTP-сервера Mini App | `8080` |
| `SCHEDULE_CHECK_INTERVAL` | Интервал проверки изменений расписания (в секундах, минимум 30) | `300` |
| `WEBAPP_DEV_USER_ID` | ID пользователя для локальной отладки Mini App в браузере (не использовать на сервере!) | — |
| `POSTGRES_ENABLED` | Включить/выключить хранение данных в PostgreSQL (`true`/`false`) | `true` |
| `DATABASE_URL` / `POSTGRES_DSN` | Полная строка подключения к PostgreSQL (переопределяет отдельные `POSTGRES_*`) | — |
| `POSTGRES_HOST` | Хост PostgreSQL | `localhost` |
| `POSTGRES_PORT` | Порт PostgreSQL | `5432` |
| `POSTGRES_DB` | Имя базы данных PostgreSQL | `tgbot_ittop` |
| `POSTGRES_USER` | Пользователь PostgreSQL | `tgbot` |
| `POSTGRES_PASSWORD` | Пароль пользователя PostgreSQL | `tgbot_password` |
| `CREDENTIALS_SECRET_KEY` | Ключ шифрования учётных данных пользователей в БД (Fernet) | `""` |
| `REDIS_URL` | Строка подключения к Redis для кэширования | `redis://localhost:6379/0` |
| `REDIS_ENABLED` | Включить/выключить кэширование в Redis (`true`/`false`) | `true` |
| `CACHE_TTL_SCHEDULE` | TTL кэша расписания (в секундах) | `300` |
| `CACHE_TTL_RATING` | TTL кэша рейтинга (в секундах) | `300` |
| `CACHE_TTL_PROFILE` | TTL кэша профиля и настроек (в секундах) | `600` |
| `CACHE_TTL_GET` | TTL кэша остальных GET-запросов к API (в секундах) | `180` |
| `CACHE_TTL_SESSION` | TTL кэша токенов сессий и подписок на уведомления (в секундах, 30 дней) | `2592000` |

---

## Локальный запуск

1. Установите зависимости:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\pip install -r requirements.txt
   # Linux/macOS:
   .venv/bin/pip install -r requirements.txt
   ```
2. Создайте `.env` в корне проекта (укажите `BOT_TOKEN` и при необходимости параметры PostgreSQL/Redis).
3. Запустите бота:
   ```bash
   .venv\Scripts\python.exe main.py
   ```
4. Запуск тестов:
   ```bash
   .venv\Scripts\python.exe -m unittest discover -s tests -v
   ```

---

## Запуск на VPS через Docker

1. Настройте DNS A-запись домена на IP сервера и поставьте Nginx + SSL (`certbot`) по [deploy/README_VPS.md](deploy/README_VPS.md) (конфиг [deploy/nginx-coolpizzadomain.conf](deploy/nginx-coolpizzadomain.conf)).
2. Установите Docker и создайте `.env` в корне проекта (без `WEBAPP_DEV_USER_ID`).
3. Управление контейнером:
   ```bash
   # Сборка и запуск в фоне
   docker compose up -d --build

   # Обновление после git pull
   git pull && docker compose up -d --build

   # Остановка
   docker compose down

   # Просмотр логов
   docker compose logs -f
   ```
4. Проверка работоспособности Mini App:
   ```bash
   curl https://ваш-домен/health
   # {"ok": true, "status": "up"}
   ```

---

## Команды бота

- `/start` — приветствие и главное меню
- `/app` — открыть Telegram Mini App
- `/login` — вход в аккаунт Журнала (можно сразу `/login логин пароль`)
- `/today` — расписание на сегодня
- `/tomorrow` — расписание на завтра
- `/homework` — текущие домашние задания
- `/profile` — профиль и позиция в рейтинге
- `/notify` — включить или выключить уведомления об изменении расписания
- `/cancel` — отменить текущее действие
- `/logout` — выйти из аккаунта
- `/help` — список всех команд

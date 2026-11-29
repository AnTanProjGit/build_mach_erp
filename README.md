# SpecialTech AI ERP

Мультиагентная ERP-система для управления арендой спецтехники с экипажем.

**Стек:** React 19 + FastAPI + PostgreSQL 17 (pgvector) + Gemini AI

## 🚀 Быстрый старт (5 минут)

### Предварительные требования

- Docker Desktop (или Docker + docker-compose)
- Python 3.12+
- Node.js 20+

### Запуск через Docker (рекомендуется)

```bash
# 1. Клонируйте репозиторий
git clone <repo-url>
cd build_mach_erp

# 2. Настройте окружение
cp .env.example .env
# Откройте .env и укажите GEMINI_API_KEY

# 3. Запустите все сервисы
docker compose up -d

# 4. Примените миграции базы данных
docker compose exec backend python -m alembic upgrade head

# 5. Загрузите начальные данные (опционально)
# psql -h localhost -U postgres -d buildingmachinedb -f ../db/schema.sql
# psql -h localhost -U postgres -d buildingmachinedb -f ../db/data_migration.sql

# 6. Установите пароли для пользователей
docker compose exec backend python scripts/set_initial_passwords.py
```

**Готово!**

| Сервис | URL |
|--------|-----|
| Frontend | http://localhost |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Health Check | http://localhost:8000/api/v1/health |

### Локальный запуск (без Docker)

```bash
# 1. Запустите PostgreSQL 17 + pgvector
# 2. Создайте базу данных
createdb buildingmachinedb

# 3. Примените схему
psql -d buildingmachinedb -f db/schema.sql

# 4. Запустите бэкенд
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 5. В другом терминале — фронтенд
npm ci
npm run dev
```

## 📁 Структура проекта

```
build_mach_erp/
├── src/                    # React 19 фронтенд
│   ├── components/         # UI компоненты (13 разделов + 10 модалок)
│   ├── services/           # apiClient.ts (FastAPI клиент)
│   ├── types/              # TypeScript типы
│   ├── utils/              # Утилиты
│   └── tests/              # Vitest тесты
├── backend/                # FastAPI бэкенд
│   ├── app/
│   │   ├── api/v1/         # REST эндпоинты (24 роутера)
│   │   ├── core/           # config, database, security
│   │   ├── models/         # SQLAlchemy ORM (14 файлов, 56 таблиц)
│   │   └── schemas/        # Pydantic схемы
│   ├── alembic/            # Миграции базы данных
│   ├── tests/              # Pytest тесты
│   └── requirements.txt
├── db/                     # SQL схемы и данные
│   ├── schema.sql          # 12 схем, 56 таблиц, 22 ENUM
│   └── data_migration.sql  # Seed-данные
├── docker-compose.yml      # PostgreSQL + Redis + Backend + Nginx
├── Dockerfile.backend      # Multi-stage build backend
├── Dockerfile.frontend     # Multi-stage build frontend
├── nginx.conf              # Nginx конфигурация
└── scripts/                # Утилиты (set_initial_passwords.py)
```

## 🧪 Тесты

```bash
# Backend (pytest)
cd backend
pytest -v

# Frontend (vitest)
npm test

# С покрытием
cd backend && pytest --cov=app --cov-report=term-missing
npm run test:coverage
```

## 🔧 Конфигурация

Все переменные окружения в `.env`:

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `GEMINI_API_KEY` | API ключ для Gemini AI | — |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://postgres:postgres@localhost:5432/buildingmachinedb` |
| `JWT_SECRET_KEY` | Секрет для JWT токенов | случайный при запуске |
| `BOOTSTRAP_SETUP_TOKEN` | Токен для первичной настройки паролей | `super-secret-bootstrap-token-change-me` |

## 🔐 Аутентификация

Первичная настройка паролей:

```bash
# Через скрипт
python scripts/set_initial_passwords.py

# Или через API
curl -X POST http://localhost:8000/api/v1/auth/bootstrap-password \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@specialtech.ru",
    "new_password": "YourSecurePassword123!",
    "setup_token": "super-secret-bootstrap-token-change-me"
  }'
```

**Пользователи по умолчанию (7):**

| Email | Роль |
|-------|------|
| admin@specialtech.ru | Администратор |
| director@specialtech.ru | Топ-менеджер |
| fm.msk@specialtech.ru | Fleet Manager (МСК) |
| fm.kzn@specialtech.ru | Fleet Manager (КЗН) |
| lawyer@specialtech.ru | Юрист |
| accountant@specialtech.ru | Бухгалтер |
| sokolov.driver@specialtech.ru | Машинист |

## 🏗️ Архитектура

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  React 19   │────▶│  FastAPI     │────▶│  PostgreSQL  │
│  (Nginx)    │◀────│  (Backend)   │◀────│  + pgvector  │
└─────────────┘     └──────────────┘     └──────────────┘
                              │
                              ▼
                       ┌──────────────┐
                       │  Gemini AI   │
                       └──────────────┘
```

- **Фронтенд:** React 19, Tailwind CSS, Vite
- **Backend:** FastAPI, SQLAlchemy 2.0 (async), Alembic
- **База данных:** PostgreSQL 17, 12 схем, 56 таблиц
- **AI:** Gemini API, RAG-база знаний (pgvector)
- **CI/CD:** GitHub Actions (lint → typecheck → test → build)

## 📋 Roadmap

- [x] Фаза 1: MVP (фронтенд, бэкенд, БД)
- [x] Фаза 2: Docker, миграции, тесты
- [x] Фаза 3: CI/CD, линтинг, документация
- [ ] Фаза 4: Телематика (ГЛОНАСС/GPS)
- [ ] Фаза 5: Мультиагентная ИИ-система
- [ ] Фаза 6: PWA водителя + 1С интеграция

## 📄 Лицензия

© 2026 SpecialTech

# 2. Настройте окружение
cp .env.example .env
# Откройте .env и укажите GEMINI_API_KEY

# 3. Запустите все сервисы
docker compose up -d

# 4. Примените миграции базы данных
docker compose exec backend python -m alembic upgrade head

# 5. Загрузите начальные данные (опционально)
# psql -h localhost -U postgres -d buildingmachinedb -f db/data_migration.sql

# 6. Установите пароли для пользователей
docker compose exec backend python scripts/set_initial_passwords.py
```

**Готово!**

| Сервис | URL |
|--------|-----|
| Frontend | http://localhost |
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Health Check | http://localhost:8000/api/v1/health |

### Локальный запуск (без Docker)

```bash
# 1. Запустите PostgreSQL 17 + pgvector
# 2. Создайте базу данных
createdb buildingmachinedb

# 3. Примените схему
psql -d buildingmachinedb -f db/schema.sql

# 4. Запустите бэкенд
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 5. В другом терминале — фронтенд
npm ci
npm run dev
```

## 📁 Структура проекта

```
build_mach_erp/
├── src/                    # React 19 фронтенд
│   ├── components/         # UI компоненты (13 разделов + 10 модалок)
│   ├── services/           # apiClient.ts (FastAPI клиент)
│   ├── types/              # TypeScript типы
│   ├── utils/              # Утилиты
│   └── tests/              # Vitest тесты
├── backend/                # FastAPI бэкенд
│   ├── app/
│   │   ├── api/v1/         # REST эндпоинты (24 роутера)
│   │   ├── core/           # config, database, security
│   │   ├── models/         # SQLAlchemy ORM (14 файлов, 56 таблиц)
│   │   └── schemas/        # Pydantic схемы
│   ├── alembic/            # Миграции базы данных
│   ├── tests/              # Pytest тесты
│   └── requirements.txt
├── db/                     # SQL схемы и данные
│   ├── schema.sql          # 12 схем, 56 таблиц, 22 ENUM
│   └── data_migration.sql  # Seed-данные
├── docker-compose.yml      # PostgreSQL + Redis + Backend + Nginx
├── Dockerfile.backend      # Multi-stage build backend
├── Dockerfile.frontend     # Multi-stage build frontend
└── nginx.conf              # Nginx конфигурация
```

## 🧪 Тесты

```bash
# Backend (pytest)
cd backend
pytest -v

# Frontend (vitest)
npm test

# С покрытием
cd backend && pytest --cov=app --cov-report=term-missing
npm run test:coverage
```

## 🔧 Конфигурация

Все переменные окружения в `.env`:

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `GEMINI_API_KEY` | API ключ для Gemini AI | — |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://postgres:postgres@localhost:5432/buildingmachinedb` |
| `JWT_SECRET_KEY` | Секрет для JWT токенов | случайный при запуске |
| `BOOTSTRAP_SETUP_TOKEN` | Токен для первичной настройки паролей | `super-secret-bootstrap-token-change-me` |

## 🔐 Аутентификация

Первичная настройка паролей:

```bash
# Через скрипт
python scripts/set_initial_passwords.py

# Или через API
curl -X POST http://localhost:8000/api/v1/auth/bootstrap-password \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@specialtech.ru",
    "new_password": "YourSecurePassword123!",
    "setup_token": "super-secret-bootstrap-token-change-me"
  }'
```

**Пользователи по умолчанию (7):**

| Email | Роль |
|-------|------|
| admin@specialtech.ru | Администратор |
| director@specialtech.ru | Топ-менеджер |
| fm.msk@specialtech.ru | Fleet Manager (МСК) |
| fm.kzn@specialtech.ru | Fleet Manager (КЗН) |
| lawyer@specialtech.ru | Юрист |
| accountant@specialtech.ru | Бухгалтер |
| sokolov.driver@specialtech.ru | Машинист |

## 🏗️ Архитектура

```
┌─────────────┐     ┌──────────────┐     ┌──────────────┐
│  React 19   │────▶│  FastAPI     │────▶│  PostgreSQL  │
│  (Nginx)    │◀────│  (Backend)   │◀────│  + pgvector  │
└─────────────┘     └──────────────┘     └──────────────┘
                              │
                              ▼
                       ┌──────────────┐
                       │  Gemini AI   │
                       └──────────────┘
```

- **Фронтенд:** React 19, Tailwind CSS, Vite
- **Backend:** FastAPI, SQLAlchemy 2.0 (async), Alembic
- **База данных:** PostgreSQL 17, 12 схем, 56 таблиц
- **AI:** Gemini API, RAG-база знаний (pgvector)
- **CI/CD:** GitHub Actions (lint → typecheck → test → build)

## 📋 Roadmap

- [x] Фаза 1: MVP (фронтенд, бэкенд, БД)
- [x] Фаза 2: Docker, миграции, тесты
- [ ] Фаза 3: Телематика (ГЛОНАСС/GPS)
- [ ] Фаза 4: Мультиагентная ИИ-система
- [ ] Фаза 5: PWA водителя + 1С интеграция

## 📄 Лицензия

© 2026 SpecialTech

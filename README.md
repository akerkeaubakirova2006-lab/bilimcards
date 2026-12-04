# 🎓 BilimCards (БілімCards)

> **AI-Powered Educational Flashcard Platform** — умная обучающая платформа нового поколения на основе **Nuxt 4**, **FastAPI**, **PostgreSQL** и **Google Gemini AI**.
> Создана для детей, школьников, студентов и взрослых. Поддерживает казахский, русский и английский языки, автоматическую генерацию карточек из PDF и Word конспектов, интервальное повторение FSRS и игровые симуляции.

---

## 🌟 Ключевые возможности

- 📄 **Генерация карточек из документов (Gemini AI)**: Загружайте PDF, DOCX или вставляйте текст — ИИ автоматически выделит ключевые термины, определения, примеры и создаст готовую колоду.
- 🔄 **Интервальное повторение нового поколения (FSRS)**: Современная замена устаревшего SM-2 с математической моделью памяти (Difficulty, Stability, Retrievability) и 90%+ удержанием знаний.
- 🇰🇿 **Поддержка казахского языка**: Двойной алфавит (кириллица + новый латинский стандарт), аудио-произношение, культурный контекст и пословицы.
- 🇬🇧 **Изучение английского языка**: Уровни A1–C2, примеры контекста, грамматические подсказки.
- 🧒 **Kids Mode (Детский режим)**: Красочный интерфейс, маскот Ирбис 🐆, интерактивные мини-игры (Match, Memory), звёздочки, бейджи и квест «Путешествие по Казахстану».
- 🎮 **Игровые режимы и симуляции**:
  - `📇 Flashcards` (классические 3D карточки с жестами свайпа)
  - `🎯 Match Game` (соедини пары на скорость)
  - `⚡ Speed Round` (интенсивный блиц-опрос)
  - `📖 AI Story Mode` (рассказ от Gemini с использованием изучаемых слов)
  - `🗣️ AI Dialogue Simulator` (диалог на изучаемом языке)
- 📊 **Геймификация и аналитика**: XP, уровни, ежедневные серии (streaks), детальная статистика и прогноз забывания.

---

## 🛠️ Стек технологий

| Слой | Технологии |
|---|---|
| **Frontend** | Nuxt 4, Vue 3 Composition API, Nuxt UI, Tailwind CSS, Pinia, VueUse, @nuxtjs/i18n |
| **Backend** | FastAPI, Python 3.12, Pydantic v2, SQLAlchemy 2.0 (Async), Alembic |
| **Искусственный Интеллект** | Google Gemini API (gemini-2.5-flash, gemini-2.5-pro, google-genai SDK) |
| **Алгоритм повторения** | FSRS (Free Spaced Repetition Scheduler via py-fsrs) |
| **База данных** | PostgreSQL 16, Redis 7 |
| **Парсеры документов** | pdfplumber, python-docx |
| **Инфраструктура** | Docker, Docker Compose |

---

## 🚀 Быстрый старт

### 1. Предварительные требования
- Docker & Docker Compose
- Node.js 24 и npm (для локальной разработки фронтенда)
- Python 3.12+ (для локальной разработки бэкенда)
- API ключ Google Gemini ([Google AI Studio](https://aistudio.google.com/))

### 2. Клонирование и настройка окружения
```bash
git clone https://github.com/akerkeaubakirova2006-lab/bilimcards.git
cd bilimcards

# Скопируйте файл конфигурации и укажите ваш GEMINI_API_KEY
cp -n .env.example .env
```

### 3. Запуск через Docker Compose
```bash
docker compose up -d --build
docker compose ps
curl -fsS http://127.0.0.1/api/v1/health
```

Nginx обслуживает приложение на порту 80 и передаёт запросы `/api/v1/` в FastAPI.
Swagger доступен на `/docs`. PostgreSQL и Redis доступны внутри сети Compose.
Для генерации укажите рабочий `GEMINI_API_KEY` и при необходимости доступную для этого ключа
модель в `GEMINI_MODEL`. PDF должен содержать текстовый слой. Для отсканированного
PDF сначала распознайте текст.

Для обновления уже установленного приложения доставьте новую версию проекта в
каталог действующего развёртывания. Сохраните существующий `.env` и том
`postgres_data`. Из каталога проекта выполните:

```bash
docker compose up -d --build
docker compose restart nginx
docker compose ps
curl -fsS http://127.0.0.1/api/v1/health
```

---

## 📁 Структура проекта

```text
bilimcards/
├── backend/                  # FastAPI приложение
│   ├── app/
│   │   ├── api/v1/           # Эндпоинты (auth, decks, cards, study, ai, upload)
│   │   ├── core/             # Конфигурация, JWT, подключение к БД
│   │   ├── crud/             # Асинхронные репозитории данных
│   │   ├── models/           # SQLAlchemy ORM модели
│   │   ├── schemas/          # Pydantic v2 схемы валидации
│   │   ├── services/         # Сервисы (Gemini AI, FSRS, Document Parser)
│   │   └── main.py           # Точка входа FastAPI
│   ├── alembic/              # Миграции базы данных
│   ├── Dockerfile
│   └── pyproject.toml
│
├── frontend/                 # Nuxt 4 приложение
│   ├── app/
│   │   ├── components/       # UI компоненты, FlipCard, KidsCard, RatingButtons
│   │   ├── composables/      # useApi, useAuth, useDeck, useStudy, useAI
│   │   ├── layouts/          # default, auth, study, kids
│   │   └── pages/            # index, decks, study, create, library, profile
│   ├── i18n/                 # Локализация: kk.json, ru.json, en.json
│   ├── Dockerfile
│   ├── nuxt.config.ts
│   └── package.json
│
├── docker-compose.yml        # Оркестрация контейнеров
├── .env.example              # Пример переменных окружения
└── README.md
```

---

## 📄 Лицензия
MIT © 2026 BilimCards Team

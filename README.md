# Семантический поиск для объявлений (авито)

Сервис семантического поиска объявлений: асинхронная индексация через RabbitMQ, векторный поиск в Qdrant, backend на FastAPI, UI на Streamlit, мониторинг Prometheus + Grafana. Вся система поднимается одной командой Docker Compose.

## Бизнес-ценность
- Пользователи получают релевантные результаты по смыслу, а не по точному совпадению ключевых слов.
- Новые объявления принимаются асинхронно, UI остаётся отзывчивым.
- Продукт/операции видят метрики в реальном времени: RPS, задержки поиска, число проиндексированных объявлений.

## Архитектура

```mermaid
graph TD
    User[User/Client] -->|Search & View| Ui[Streamlit UI]
    Ui -->|Query/Create Ad| Api["Search Service (FastAPI)"]

    subgraph dataAsyncFlow [Data & Async Flow]
        Api -->|Publish New Ad| Mq[RabbitMQ]
        Mq -->|Consume| Worker[Indexer Worker]
        Worker -->|Embed Text| Model["Sentence Transformer"]
        Worker -->|Save Vectors| Qdrant[Qdrant Vector DB]
        Worker -->|Save Metadata| Pg[PostgreSQL]
    end

    subgraph syncSearch [Sync Search]
        Api -->|Embed Query| Model
        Api -->|Search Vectors| Qdrant
        Api -->|Fetch Details| Pg
    end

    subgraph observability [Observability]
        Prometheus -->|Scrape Metrics| Api
        Grafana -->|Visualize| Prometheus
    end
```

## Стек
- FastAPI + uvicorn (API), sentence-transformers для эмбеддингов.
- RabbitMQ для асинхронной индексации; Qdrant для векторного поиска.
- PostgreSQL для метаданных и логов поисковых запросов.
- Streamlit UI для поиска, добавления объявлений и простой аналитики.
- Prometheus + Grafana для метрик и дашбордов.

## Быстрый запуск
1) Клонируйте репозиторий и перейдите в папку.
2) Скопируйте переменные окружения (по умолчанию уже заданы):
   ```bash
   cp env.example .env
   ```
3) Соберите и запустите:
   ```bash
   docker-compose up --build
   ```
4) Откройте:
   - API docs: http://localhost:8000/docs
   - Streamlit UI: http://localhost:8501
   - RabbitMQ UI: http://localhost:15672 (guest/guest)
   - Grafana: http://localhost:3000 (admin/admin), источник Prometheus уже прописан.

## Демо-данные (быстро наполнить каталог)
Выполните в отдельном терминале (воркер должен быть запущен):
```bash
docker-compose exec api python -m app.seed_demo
```
Скрипт поставит 10 объявлений в очередь; на первую индексацию модели нужно ~15 секунд.

## Сервисы
- `api`: FastAPI с `/index`, `/search`, `/stats`, `/metrics`.
- `worker`: читает RabbitMQ, считает эмбеддинги, пишет в Postgres + Qdrant.
- `streamlit`: UI с поиском, формой добавления, аналитикой (статистика из API).
- `postgres`: метаданные и логи; инициализация через `db/init.sql`.
- `qdrant`: хранилище векторов для семантического поиска.
- `rabbitmq`: брокер для асинхронной индексации.
- `prometheus` + `grafana`: мониторинг с готовым дашбордом.
- `airflow`: планировщик ETL; DAG `daily_metrics` агрегирует метрики в Postgres.

## Эндпоинты (API)
- `POST /index` — поставить объявление в очередь на индексацию `{title, description, category?, price?}`.
- `GET /search?q=iphone&limit=5` — семантический поиск, возвращает объявления с оценкой.
- `GET /stats` — агрегаты по объявлениям и логам поиска.
- `/metrics` — метрики Prometheus (запросы, латентность поиска, счётчик объявлений, события индексации).

## Метрики в Grafana
- `api_requests_total` (по эндпоинтам)
- `api_search_latency_seconds` (гистограмма)
- `api_index_events_total`
- `api_ads_total` (gauge)

## Структура проекта
- `docker-compose.yml` — оркестрация всех сервисов.
- `dockerfiles/` — Dockerfile для API, worker, UI.
- `app/` — общий код API и worker.
- `ui/streamlit_app.py` — Streamlit UI.
- `db/init.sql` — схема БД.
- `monitoring/` — конфигурация Prometheus и провиженинг Grafana.
- `one_pager.md` — одностраничное описание.
- `airflow/dags/` — DAG `daily_metrics` для витрины метрик.

## Airflow (ETL витрина)
- Веб-интерфейс: http://localhost:8080 (admin/admin).
- DAG: `daily_metrics` (ежечасно) агрегирует `ads_total`, `searches`, `avg_price` в таблицу `daily_metrics` (Postgres).
- Поднимается вместе со стеком: `docker-compose up --build` (Airflow стартует автоматически).

## Локальный запуск без Docker (опционально)
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.api.main:app --reload
# worker отдельно:
python -m app.worker.consumer
```

## Примечания
- Модель по умолчанию: `sentence-transformers/all-MiniLM-L6-v2` (384-мерный вектор).
- Коллекция Qdrant создаётся автоматически при старте, если её нет.
- Дашборд Grafana автоподхватывается из `monitoring/grafana/provisioning/dashboards`.


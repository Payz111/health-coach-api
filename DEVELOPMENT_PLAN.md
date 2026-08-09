# Health Coach API — План разработки

**Методология:** harness-first (contract-first + TDD), мультиагентная разработка.
**Исполнитель кода:** Codex (OpenAI). **Второе мнение / ревью плана:** Claude.
**Стек:** Python 3.11+, FastAPI, SQLite, scikit-learn, Streamlit (фронт заменяем на React).

---

## 1. Идея приложения

Сервис-помощник для тренирующихся: пользователь логирует тренировки и субъективные метрики (сон, усталость, пульс покоя), а сервис считает спортивные показатели нагрузки и выдаёт рекомендацию — **push / hold / rest** — плюс оценку риска перетренированности.

Ядро ценности — не «дневник», а **рекомендация на основе данных пользователя**. Это то, что делает проект интересным и для портфолио (реальный ML внутри сервиса), и для мультиагентной сборки (чёткое разделение слоёв).

**Ключевая метрика (ядро логики): ACWR** — acute:chronic workload ratio.
- Acute load = сумма нагрузки за последние 7 дней.
- Chronic load = средненедельная нагрузка за последние 28 дней.
- ACWR = acute / chronic.
- Интерпретация (классические пороги спортивной науки):
  - ACWR < 0.8 → недогрузка → **push**
  - 0.8 ≤ ACWR ≤ 1.3 → оптимальная зона → **hold**
  - ACWR > 1.3 → зона риска → **rest**
- Нагрузка одной тренировки (session load) = длительность (мин) × RPE (subjective effort, 1–10).

Эти формулы фиксируются в harness как golden-тесты — они и есть «правда» проекта.

---

## 2. Архитектура

Contract-first: единый источник истины — `openapi.yaml`. Все слои общаются через контракт, а не через общий код.

```
health-coach/
├── openapi.yaml            # КОНТРАКТ — источник истины
├── AGENTS.md               # роли, границы, правила для агентов
├── run_harness.sh          # единая команда приёмки: lint + tests + coverage
├── requirements.txt
├── README.md
├── src/
│   ├── api/                # [Agent Backend]   FastAPI, роуты, схемы, БД
│   │   ├── main.py
│   │   ├── schemas.py      # Pydantic-модели (зеркало openapi.yaml)
│   │   ├── db.py           # SQLite, слой доступа к данным
│   │   └── routes.py
│   ├── ml/                 # [Agent ML]        метрики + предсказание
│   │   ├── metrics.py      # session_load, ACWR
│   │   ├── recommend.py    # push/hold/rest из ACWR
│   │   └── risk.py         # модель риска перетренированности
│   └── frontend/           # [Agent Frontend]  Streamlit-дашборд
│       └── app.py
└── tests/                  # [Agent QA]        HARNESS
    ├── conftest.py         # фикстуры, эталонные данные
    ├── fixtures/           # golden-файлы (вход + ожидаемый результат)
    ├── test_contract.py    # ответы соответствуют openapi.yaml
    ├── test_metrics.py     # golden-тесты ACWR / session_load
    ├── test_recommend.py   # пороги push/hold/rest
    └── test_endpoints.py   # приёмка API (httpx + FastAPI TestClient)
```

**Границы между слоями (контракты внутри кода):**
- `api` вызывает `ml` только через публичные функции (`metrics.compute_acwr`, `recommend.decide`, `risk.predict`). `api` не знает деталей ML.
- `ml` — чистые функции без БД и HTTP: вход — данные, выход — числа/строки. Легко тестировать golden-тестами.
- `frontend` ходит только в `api` по HTTP. Не импортирует `ml` и `db` напрямую.

---

## 3. Контракт API (эскиз для openapi.yaml)

| Метод | Путь | Назначение |
|---|---|---|
| POST | `/workouts` | Добавить тренировку (date, duration_min, rpe, type) |
| GET | `/workouts` | Список тренировок пользователя |
| GET | `/metrics` | Текущие acute/chronic load и ACWR |
| GET | `/recommendation` | `{decision: push\|hold\|rest, acwr, risk_score}` |
| GET | `/health` | Проверка живости сервиса |

Схема тренировки:
```json
{
  "date": "2026-08-04",
  "duration_min": 60,
  "rpe": 7,
  "type": "run"
}
```

Ответ `/recommendation`:
```json
{
  "decision": "hold",
  "acwr": 1.12,
  "risk_score": 0.23,
  "explanation": "ACWR в оптимальной зоне (0.8–1.3)."
}
```

---

## 4. Harness — слой приёмки (пишется ПЕРВЫМ)

Принцип: пока harness красный — работа не закончена. Тесты = ТЗ, которое машина проверяет сама.

**Что входит в harness:**
1. `openapi.yaml` — контракт.
2. `test_contract.py` — валидирует, что ответы API совпадают со схемой (через `schemathesis` или ручную проверку JSON-схемы).
3. `test_metrics.py` — golden-тесты: на фиксированном наборе тренировок `compute_acwr()` возвращает ожидаемое число (сверка с заранее посчитанными значениями в `fixtures/`).
4. `test_recommend.py` — таблица порогов: набор ACWR → ожидаемое решение.
5. `test_endpoints.py` — end-to-end: POST тренировки → GET рекомендации возвращает валидный ответ.
6. `run_harness.sh` — прогоняет `ruff` (lint) + `pytest` + `coverage` (порог, напр., 80%).

**Порядок:** harness пишется до реализации и стартует полностью красным. Это фиксирует цель до того, как агенты начнут кодить.

---

## 5. Роли агентов (для AGENTS.md)

Каждый агент правит **только свою папку** и добивается зелёных **своих** тестов, не ломая чужие.

| Агент | Владеет | Цель (Definition of Done) |
|---|---|---|
| **Architect** (ты + Claude) | `openapi.yaml`, `AGENTS.md`, структура | Контракт и harness зафиксированы, задачи розданы |
| **QA/Harness** | `tests/`, `run_harness.sh` | Harness покрывает контракт и логику; стартует красным |
| **Backend** | `src/api/` | Все `test_endpoints.py` и `test_contract.py` зелёные |
| **ML** | `src/ml/` | Все `test_metrics.py` и `test_recommend.py` зелёные |
| **Frontend** | `src/frontend/` | Дашборд рисует тренды и текущую рекомендацию из API |
| **DevOps/Docs** | `README.md`, `Dockerfile`, CI | Проект запускается одной командой; README полный |

**Правило синхронизации:** любое изменение контракта проходит только через Architect. Агент, которому нужен новый эндпоинт/поле, пишет запрос на изменение контракта, а не меняет его сам.

---

## 6. Дорожная карта (порядок и вехи)

**Фаза 0 — Каркас (Architect).**
Структура папок, `openapi.yaml`, `AGENTS.md`, пустой `run_harness.sh`, `requirements.txt`.
*Веха: репозиторий заводится, `run_harness.sh` запускается (тестов пока нет).*

**Фаза 1 — Harness (QA).**
Написать все тесты и golden-фикстуры. Реализации ещё нет → всё красное.
*Веха: `run_harness.sh` показывает N красных тестов = сформулированное ТЗ.*

**Фаза 2 — ML-ядро (ML).**
`session_load`, `compute_acwr`, `recommend.decide`. Чистые функции.
*Веха: `test_metrics.py` и `test_recommend.py` зелёные.*

**Фаза 3 — Backend (Backend).**
FastAPI, SQLite, роуты, Pydantic-схемы; подключение `ml`.
*Веха: `test_endpoints.py` и `test_contract.py` зелёные → API работает end-to-end.*

**Фаза 4 — Модель риска (ML).**
`risk.predict` — простая модель (логистическая регрессия / gradient boosting) на синтетическом или открытом датасете. Начать можно с эвристики, заменить на модель.
*Веха: `risk_score` в ответе, тест на диапазон [0,1] и монотонность зелёный.*

**Фаза 5 — Frontend (Frontend).**
Streamlit: форма логирования, график нагрузки/ACWR по времени, карточка текущей рекомендации.
*Веха: дашборд поднимается и отображает данные из API.*

**Фаза 6 — Упаковка (DevOps/Docs).**
Dockerfile, README (запуск, скриншоты, описание архитектуры и harness-подхода), GitHub Actions прогоняет `run_harness.sh` на каждый push.
*Веха: зелёный CI-бейдж, проект стартует одной командой.*

**Оценка сроков (с ИИ):** ядро (фазы 0–3) — 1–2 вечера; полный цикл (0–6) — несколько дней.

---

## 7. Задания для Codex-агентов (готовые промпты)

Ниже — стартовые промпты. Каждый даётся вместе с `openapi.yaml` и `AGENTS.md` в контексте.

### QA/Harness
> Прочитай `openapi.yaml` и раздел про ACWR в `DEVELOPMENT_PLAN.md`. Напиши тесты в `tests/`: контрактные (ответы соответствуют схеме), golden-тесты метрик (session_load, ACWR — посчитай эталонные значения вручную и положи в `tests/fixtures/`), таблицу порогов рекомендаций, и end-to-end тест API через FastAPI TestClient. Реализации ещё нет — все тесты должны собираться и падать (red). Не трогай `src/`.

### ML
> Реализуй `src/ml/metrics.py`, `recommend.py`, `risk.py` строго по формулам из `DEVELOPMENT_PLAN.md`. Только чистые функции: без БД и HTTP. Цель — зелёные `test_metrics.py` и `test_recommend.py`. Не меняй тесты и не трогай `src/api`.

### Backend
> Реализуй `src/api/` на FastAPI + SQLite по `openapi.yaml`. Pydantic-схемы — зеркало контракта. ML вызывай только через публичные функции `src/ml`. Цель — зелёные `test_endpoints.py` и `test_contract.py`. Контракт не меняй; если нужно поле — запроси у Architect.

### Frontend
> Собери Streamlit-дашборд `src/frontend/app.py`, который ходит в API по HTTP: форма добавления тренировки, график нагрузки и ACWR по датам, карточка текущей рекомендации с цветом (push/hold/rest). Не импортируй `src/ml` и БД напрямую.

### DevOps/Docs
> Напиши `Dockerfile`, `run_harness.sh` (ruff + pytest + coverage ≥ 80%), GitHub Actions workflow, прогоняющий harness на push, и полный `README.md` (архитектура, harness-подход, запуск, скриншоты). Не меняй логику в `src/`.

---

## 8. Definition of Done проекта

- `run_harness.sh` зелёный: lint + все тесты + покрытие ≥ 80%.
- API соответствует `openapi.yaml` (контрактные тесты проходят).
- Рекомендация корректна на golden-фикстурах.
- Дашборд поднимается и показывает данные из API.
- CI зелёный на GitHub.
- README объясняет архитектуру, harness-подход и запуск.

---

## 9. Где звать Claude за вторым мнением

- Ревью `openapi.yaml` и структуры тестов до старта кодинга (самая дешёвая точка для правок).
- Спорные пороги/формулы ACWR и дизайн модели риска.
- Разбор непроходящих тестов, когда Codex застрял в цикле.
- Финальное ревью README и архитектуры перед публикацией в портфолио.

---

## 10. Возможное развитие (после MVP)

- Импорт из Strava / Google Fit / Apple Health вместо ручного ввода.
- Персонализация модели под конкретного пользователя.
- Объяснимость рекомендаций через SHAP.
- Аутентификация и мультипользовательский режим.
- Замена Streamlit на React + деплой (Railway / Fly.io).
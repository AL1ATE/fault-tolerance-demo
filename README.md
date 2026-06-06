# Учебный проект для демонстрации темы:

**«Отказоустойчивость. Восстановление после сбоев: алерты и Self-Healing»**

## Возможности проекта

Проект демонстрирует:

* работу backend-сервиса;
* endpoint Health Check;
* сбор метрик Prometheus;
* визуализацию метрик в Grafana;
* Alert Rules;
* Alertmanager;
* имитацию отказа сервиса;
* автоматическое восстановление (Self-Healing);
* автоматический перезапуск контейнера через Docker Compose.

# Архитектура проекта

```text
Пользователь
    |
    v
FastAPI Backend
    |
    | /health
    | /metrics
    v
Prometheus
    |
    v
Alertmanager

Grafana читает данные из Prometheus

Docker Compose автоматически перезапускает Backend после падения
```

# Стек технологий

* Python FastAPI
* Docker
* Docker Compose
* Prometheus
* Grafana
* Alertmanager

# Установка проекта

## Клонирование репозитория

```bash
git clone https://github.com/AL1ATE/fault-tolerance-demo.git
```

Перейти в директорию проекта:

```bash
cd fault-tolerance-demo
```

# Запуск проекта

Выполнить:

```bash
docker compose up --build
```

После запуска будут доступны следующие сервисы:

| Сервис             | URL                           |
| ------------------ | ----------------------------- |
| Backend            | http://localhost:8000         |
| Health Check       | http://localhost:8000/health  |
| Metrics            | http://localhost:8000/metrics |
| Prometheus         | http://localhost:9090         |
| Prometheus Targets | http://localhost:9090/targets |
| Prometheus Alerts  | http://localhost:9090/alerts  |
| Alertmanager       | http://localhost:9093         |
| Grafana            | http://localhost:3000         |

# Проверка работы Backend

Открыть:

```text
http://localhost:8000
```

Ожидаемый ответ:

```json
{
  "message": "Backend service is running",
  "status": "ok"
}
```


# Проверка Health Check

Открыть:

```text
http://localhost:8000/health
```

Ожидаемый ответ:

```json
{
  "status": "healthy"
}
```

# Проверка метрик

Открыть:

```text
http://localhost:8000/metrics
```

Должны отображаться метрики Prometheus.


# Проверка Prometheus

Открыть:

```text
http://localhost:9090/targets
```

В списке Targets должен присутствовать:

```text
demo-backend
```

Статус должен быть:

```text
UP
```

---

Открыть:

```text
http://localhost:9090
```

Выполнить запрос:

```text
up{job="demo-backend"}
```

Нажать кнопку **Execute**.

Ожидаемый результат на графике:

```text
1
```

---

Проверить состояние приложения:

```text
app_health_status
```

Ожидаемый результат:

```text
1
```

# Проверка Grafana

Открыть:

```text
http://localhost:3000
```

Данные для входа:

```text
Login: admin
Password: admin
```

---

После входа перейти:

```text
Explore → Prometheus
```

Переключиться в режим:

```text
Code
```

Выполнить запрос:

```text
app_health_status
```

Нажать:

```text
Run Query
```

Должен появиться график со значением:

```text
1
```

---

Также можно выполнить:

```text
up{job="demo-backend"}
```

# Имитация отказа приложения

Выполнить:

```bash
curl http://localhost:8000/fail
```

После этого приложение станет unhealthy.

Проверить:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{
  "status": "unhealthy"
}
```

---

Проверить Prometheus:

```text
http://localhost:9090
```

Запрос:

```text
app_health_status
```

Ожидаемый результат:

```text
0
```


# Проверка Alert Rules

Открыть:

```text
http://localhost:9090/alerts
```

Через несколько секунд должен появиться alert:

```text
BackendServiceUnhealthy
```


# Проверка Alertmanager

Открыть:

```text
http://localhost:9093
```

Должен отображаться активный alert:

```text
BackendServiceUnhealthy
```


# Ручное восстановление приложения

Выполнить:

```bash
curl http://localhost:8000/recover
```

Проверить:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{
  "status": "healthy"
}
```

# Имитация полного падения приложения

Выполнить:

```bash
curl http://localhost:8000/crash
```

В терминале может появиться сообщение:

```text
curl: (52) Empty reply from server
```

Это ожидаемое поведение.

Backend аварийно завершает процесс и не успевает вернуть HTTP-ответ.


# Демонстрация Self-Healing

После выполнения команды:

```bash
curl http://localhost:8000/crash
```

Docker Compose автоматически перезапустит контейнер благодаря настройке:

```yaml
restart: always
```

---

Проверить контейнер:

```bash
docker ps
```

Контейнер должен снова находиться в состоянии:

```text
Up
```

---

Проверить количество перезапусков:

```bash
docker inspect demo-backend --format='{{.RestartCount}}'
```

Если значение больше нуля, контейнер уже был автоматически восстановлен.

---

Проверить работоспособность сервиса:

```bash
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{
  "status": "healthy"
}
```

# Остановка проекта

Остановить контейнеры:

```bash
docker compose down
```

Удалить контейнеры и volumes:

```bash
docker compose down -v
```

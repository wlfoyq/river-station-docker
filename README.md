# River Station API — воспроизводимое окружение

## 1. Описание проекта

Проект представляет собой демонстрационное REST API для учёта пассажиров речного вокзала.

Для реализации использованы:
- Python 3.12;
- FastAPI;
- PostgreSQL 16;
- Docker и Docker Compose.

Приложение предоставляет HTTP-интерфейс для создания и просмотра записей о пассажирах.

Доступные запросы:
- `GET /` — проверка работоспособности API;
- `POST /passengers` — добавление пассажира;
- `GET /passengers` — получение списка пассажиров.

Проект создан как отдельное демонстрационное приложение на предметную область работы «Речной вокзал». Он использует собственную базу данных PostgreSQL и не изменяет исходную учебную базу данных.

## 2. Структура проекта

```text
river_station_docker/
├── app/
│   └── main.py
├── init/
│   └── init.sql
├── .dockerignore
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── .env.example
└── README.md
```

## 3. Запуск проекта

Для запуска необходимы Git, Docker и Docker Compose.

Клонирование репозитория:

```bash
git clone https://github.com/wlfoyq/river-station-docker.git
cd river-station-docker
```

Создание файла переменных окружения:

```bash
cp .env.example .env
```

Запуск приложения и базы данных:

```bash
docker compose up -d --build --wait
```

Проверка состояния контейнеров:

```bash
docker compose ps
```

Проверка API:

```bash
curl http://localhost:8001/
```

Порт приложения задаётся переменной `APP_PORT` в файле `.env`.

## 4. Эксперименты

### Эксперимент 1. Запуск из чистой копии

**Цель:** проверить воспроизводимость окружения после клонирования репозитория.

Для эксперимента репозиторий был клонирован в новый каталог:

```powershell
git clone https://github.com/wlfoyq/river-station-docker.git river_station_clone
cd river_station_clone
Copy-Item .env.example .env
```

В файле `.env` был указан порт `8003`.

Запуск проекта с отдельным именем Compose:

```powershell
docker compose -p river_station_clone up -d --build --wait
```

Результат:

```text
[+] up 5/5
✔ Image river_station_clone-app Built
✔ Network river_station_clone_default Created
✔ Volume river_station_clone_db_data Created
✔ Container river_station_clone-db-1 Healthy
✔ Container river_station_clone-app-1 Healthy
```

Проверка состояния:

```powershell
docker compose -p river_station_clone ps
```

Оба контейнера находились в рабочем состоянии, PostgreSQL имел статус `healthy`.

Проверка API:

```powershell
curl.exe http://localhost:8003/
```

Ответ:

```json
{"message":"River Station API is running"}
```

Создание записи:

```powershell
curl.exe -X POST http://localhost:8003/passengers `
  -H "Content-Type: application/json" `
  -d '{\"last_name\":\"Test\",\"first_name\":\"Clone\",\"email\":\"clone@example.com\"}'
```

Ответ:

```json
{"message":"Passenger created","id":1}
```

Получение записей:

```powershell
curl.exe http://localhost:8003/passengers
```

Результат:

```json
[{"id":1,"last_name":"Test","first_name":"Clone","middle_name":null,"birth_date":null,"telephone":null,"email":"clone@example.com","sex":null}]
```

**Вывод:** проект успешно запускается из чистой копии репозитория. Оба сервиса создаются автоматически, а через HTTP можно добавить и получить запись. Для новой копии был создан отдельный том `river_station_clone_db_data`.

### Эксперимент 2. Проверка кэширования сборки

**Цель:** проверить, что изменение исходного кода не приводит к повторной установке зависимостей.

Для эксперимента в файл `app/main.py` был добавлен комментарий:

```python
# Проверка кэширования Docker build
```

После этого была повторно выполнена сборка:

```powershell
docker compose build --progress=plain app
```

В выводе сборки:

```text
COPY requirements.txt . CACHED
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt CACHED
COPY --from=builder /install /usr/local CACHED
COPY app/ ./app/ выполнен заново
```

**Вывод:** Docker использовал кэш для установки зависимостей, поскольку `requirements.txt` не изменялся. Шаг копирования исходного кода выполнился повторно, так как содержимое `app/main.py` было изменено. Это подтверждает правильный порядок инструкций в Dockerfile.

### Эксперимент 3. Пересоздание окружения

**Цель:** проверить сохранность данных при удалении и повторном создании контейнеров.

Перед остановкой проекта через API была создана запись о пассажире:

```json
{"message":"Passenger created","id":1}
```

Затем проект был остановлен:

```powershell
docker compose down
```

При этом параметр `-v` не использовался, поэтому именованный том с данными PostgreSQL не удалялся.

Проверка томов:

```powershell
docker volume ls
```

В списке присутствовал том:

```text
river_station_docker_db_data
```

Повторный запуск:

```powershell
docker compose up -d --build --wait
```

После запуска был выполнен запрос:

```powershell
curl.exe http://localhost:8001/passengers
```

В ответе сохранилась ранее созданная запись:

```json
[{"id":1,"last_name":"Sidorov","first_name":"Petr","middle_name":"Alexandrovich","birth_date":"2001-08-12","telephone":"+79991112233","email":"petr@example.com","sex":"male"}]
```

**Вывод:** данные сохранились после удаления и повторного создания контейнеров. Это обеспечивается именованным томом `river_station_docker_db_data`, который хранит данные PostgreSQL независимо от жизненного цикла контейнера.

### Эксперимент 4. Недоступность СУБД

**Цель:** проверить поведение приложения при остановке базы данных и восстановление его работы.

Остановка только сервиса PostgreSQL:

```powershell
docker compose stop db
```

После этого был выполнен запрос:

```powershell
curl.exe http://localhost:8001/passengers
```

Приложение вернуло ошибку:

```json
{"detail":"[Errno -5] No address associated with hostname"}
```

Для диагностики были просмотрены логи приложения:

```powershell
docker compose logs app
```

В логах зафиксирован ответ:

```text
500 Internal Server Error
```

Также было проверено состояние контейнеров:

```powershell
docker compose ps
```

Сервис приложения оставался запущенным, а база данных была остановлена.

Восстановление PostgreSQL:

```powershell
docker compose start db
docker compose up -d --wait
```

После восстановления был повторно выполнен запрос:

```powershell
curl.exe http://localhost:8001/passengers
```

Приложение снова успешно вернуло сохранённую запись о пассажире.

**Вывод:** при остановке PostgreSQL приложение не смогло выполнить запрос к данным и вернуло HTTP 500. После запуска базы данных работоспособность API восстановилась. Данные при этом не потерялись благодаря именованному тому.

## 5. Особенности Dockerfile

Dockerfile использует многостадийную сборку.

На первой стадии `builder` устанавливаются зависимости Python из `requirements.txt`.

На второй стадии `runtime` создаётся окружение для запуска приложения. С помощью инструкции `COPY --from=builder` в итоговый образ переносятся установленные зависимости. Затем копируется исходный код приложения.

Такой подход позволяет не включать в итоговый образ лишние файлы и инструменты, использованные на этапе подготовки.

Порядок инструкций также позволяет использовать кэш Docker: зависимости устанавливаются отдельно от исходного кода, поэтому обычные изменения приложения не требуют повторной установки библиотек.

## 6. Переменные окружения

Параметры подключения к PostgreSQL и порт приложения задаются через файл `.env`.

Для создания локального файла используется шаблон `.env.example`.

Файл `.env` не добавляется в репозиторий, поскольку может содержать локальные настройки и пароли.


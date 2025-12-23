# 🚀 FastAPI Микросервисы: ToDo и ShortURL

Два современных микросервиса на FastAPI, упакованные в Docker-контейнеры для удобного развертывания и масштабирования.

## 🐳 Запуск через Docker

### 1. Используя готовые образы с Docker Hub
Любой пользователь может запустить ваши сервисы следующими командами:
```bash
# Создайте тома для хранения данных SQLite
docker volume create todo_data
docker volume create shorturl_data

# Запустите ToDo-сервис
docker run -d --name todo-container -p 8000:8000 -v todo_data:/app/data sidorovaekaterina/todo-service:latest

# Запустите ShortURL-сервис
docker run -d --name shorturl-container -p 8001:8000 -v shorturl_data:/app/data sidorovaekaterina/shorturl-service:latest
2. Собрать образы самостоятельно из исходного кода
Если у вас есть исходный код, соберите образы самостоятельно:

bash
# Сборка ToDo-сервиса
docker build -t todo-service:latest todo_app/

# Сборка ShortURL-сервиса
docker build -t shorturl-service:latest shorturl_app/

# Запуск собранных образов
docker run -d --name todo-container -p 8000:8000 -v todo_data:/app/data todo-service:latest
docker run -d --name shorturl-container -p 8001:8000 -v shorturl_data:/app/data shorturl-service:latest
💻 Локальный запуск (без Docker)
Для запуска напрямую на вашем компьютере:

bash
# ToDo-сервис
cd todo_app
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000

# ShortURL-сервис (в другом окне терминала)
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8001
🌐 Доступ к сервисам
После успешного запуска сервисы будут доступны по следующим адресам:

📋 ToDo-сервис (список задач): http://localhost:8000/docs

🔗 ShortURL-сервис (сокращение ссылок): http://localhost:8001/docs

Автоматически сгенерированная документация Swagger UI (/docs) позволит протестировать все эндпоинты API в интерактивном режиме.

⚙️ Основные Docker команды для управления
bash
# Показать запущенные контейнеры
docker ps

# Остановить сервисы
docker stop todo-container shorturl-container

# Запустить сервисы снова
docker start todo-container shorturl-container

# Просмотреть логи
docker logs todo-container

# Удалить контейнеры (данные в томах сохранятся)
docker rm todo-container shorturl-container
🔗 Ссылки
Исходный код на GitHub: https://github.com/EkaZhuk/my-fastapi-project

Образ ToDo-сервиса на Docker Hub: sidorovaekaterina/todo-service:latest

Образ ShortURL-сервиса на Docker Hub: sidorovaekaterina/shorturl-service:latest

✨ Разработано с использованием FastAPI и Docker ✨
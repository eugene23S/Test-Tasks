# Интернет-магазин - Тестовое задание

## Запуск через Docker (рекомендуется)

### Требования:
- Docker Desktop

### Запуск:
```bash
docker-compose up --build
```

Приложение будет доступно: http://localhost:5000

### Остановка:
```bash
docker-compose down
```

---

## Запуск без Docker (альтернативный способ)

### Первоначальная настройка:

1. Установить Python 3.8+ и PostgreSQL

2. Создать базу данных в PostgreSQL:
```sql
CREATE DATABASE online_shop_db;
```

3. Настроить подключение в `database/config.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'online_shop_db',
    'user': 'ваш_пользователь',
    'password': 'ваш_пароль'
}
```

4. Установить зависимости:
```bash
pip install -r requirements.txt
```

### Запуск:
```bash
python run.py
```

Приложение будет доступно: http://127.0.0.1:5000

---

## Функционал
- Фильтрация по клиенту, товару, количеству
- Сортировка по дате, цене, количеству  
- Экспорт в Excel (все записи или только отфильтрованные)
- Динамическое отображение полей фильтра
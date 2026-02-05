import time
import psycopg2
from database.config import DB_CONFIG
import subprocess
import sys

print("Ожидание подключения к БД...")
for i in range(30):
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        conn.close()
        print("✓ База данных доступна")
        break
    except psycopg2.OperationalError:
        print(f"Попытка {i+1}/30...")
        time.sleep(1)
else:
    print("✗ Не удалось подключиться к БД")
    exit(1)

#tables create
print("Создание таблиц...")
subprocess.run([sys.executable, "database/create_tables.py"], check=True)

#data
conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM customers")
count = cursor.fetchone()[0]
cursor.close()
conn.close()

if count == 0:
    print("Генерация данных...")
    subprocess.run([sys.executable, "database/fill_data.py"], check=True)
    print("Данные добавлены")
else:
    print(f"В базе уже есть {count} клиентов, генерация пропущена")

print("Инициализация завершена")
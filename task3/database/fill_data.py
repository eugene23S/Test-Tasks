import psycopg2
from faker import Faker
import random
from datetime import datetime, timedelta
from config import DB_CONFIG


products_list = ['Ноутбук', 'Телефон', 'Наушники',
                 'Клавиатура', 'Мышь', 'Монитор',
                 'Планшет', 'Часы', 'Зарядка', 'Кабель']
fake = Faker('ru-RU')

conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

#customers table
for i in range(100):
    name = fake.name().replace('г-н ', '').replace('г-жа ', '').replace('тов.', '')
    email = fake.email()
    registration_date = fake.date()
    balance =  round(random.uniform(0, 10000), 2)

    cursor.execute("""
    INSERT INTO customers (name, email, registration_date, balance)
    VALUES (%s, %s, %s, %s)
    """, (name, email, registration_date, balance))

#products table
for i in range(100):
    name = random.choice(products_list)
    price = round(random.uniform(100, 24000), 2)
    stock_quantity = random.randint(10, 10000)
    added_date = fake.date()

    cursor.execute("""
    INSERT INTO products (name, price, stock_quantity, added_date)
    VALUES (%s, %s, %s, %s)
    """, (name, price, stock_quantity, added_date))

#orders table
for i in range(100):
    customer_id = random.randint(1, 100)
    product_id = random.randint(1, 100)
    quantity = random.randint(1, 10)
    order_date = fake.date()

    cursor.execute("SELECT price FROM products WHERE id = %s", (product_id,))
    price = cursor.fetchone()[0]
    total_price = price * quantity

    cursor.execute("""
    INSERT INTO orders (customer_id, product_id, quantity, order_date, total_price)
    VALUES (%s, %s, %s, %s, %s)
    """, (customer_id, product_id, quantity, order_date, total_price))


conn.commit()
cursor.close()
conn.close()

print("Данные успешно добавлены")
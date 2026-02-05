import psycopg2
from config import DB_CONFIG


conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

create_customers = """
CREATE TABLE IF NOT EXISTS customers (
id serial PRIMARY KEY,
name VARCHAR(100) NOT NULL,
email VARCHAR(100) NOT NULL,
registration_date DATE NOT NULL,
balance NUMERIC NOT NULL
);
"""

create_products = '''
CREATE TABLE IF NOT EXISTS products (
id serial PRIMARY KEY,
name VARCHAR(100) NOT NULL,
price NUMERIC NOT NULL,
stock_quantity NUMERIC NOT NULL,
added_date DATE NOT NULL
);
'''

create_orders = '''
CREATE TABLE IF NOT EXISTS orders (
id serial PRIMARY KEY,
customer_id INTEGER REFERENCES customers (id),
product_id INTEGER REFERENCES products (id),
quantity NUMERIC NOT NULL,
order_date DATE NOT NULL,
total_price NUMERIC NOT NULL
);
'''

cursor.execute(create_customers)
cursor.execute(create_products)
cursor.execute(create_orders)


conn.commit()
cursor.close()
conn.close()

print("Таблицы созданы")

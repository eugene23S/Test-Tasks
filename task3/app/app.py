from flask import Flask, render_template, request
import psycopg2
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.config import DB_CONFIG

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(**DB_CONFIG)
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor()

    customer_filter = request.args.get('customer_filter', '')
    product_filter = request.args.get('product_filter', '')
    sort_by = request.args.get('sort_by', '')
    quantity_min = request.args.get('quantity_min', '')
    quantity_max = request.args.get('quantity_max', '')

    query = '''
    SELECT
        customers.name AS customer_name,
        products.name AS product_name,
        orders.quantity AS order_quantity,
        orders.order_date AS order_date,
        orders.total_price AS order_total
    FROM orders
    JOIN customers ON customers.id = orders.customer_id
    JOIN products ON products.id = orders.product_id
    WHERE 1=1
    '''

    params = []

    if customer_filter:
        query += " AND customers.name LIKE %s"
        params.append(f'%{customer_filter}%')

    if product_filter:
        query += " AND products.name LIKE %s"
        params.append(f'%{product_filter}%')

    if quantity_min:
        query += " AND orders.quantity >= %s"
        params.append(int(quantity_min))

    if quantity_max:
        query += " AND orders.quantity <= %s"
        params.append(int(quantity_max))

    #sorting
    if sort_by == 'date':
        query += " ORDER BY orders.order_date"
    elif sort_by == 'price':
        query += " ORDER BY orders.total_price DESC"
    elif sort_by == 'quantity':
        query += " ORDER BY orders.quantity DESC"
    cursor.execute(query, params)

    orders = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template('index.html', orders=orders)


from flask import send_file
from openpyxl import Workbook
import io


@app.route('/export')
def export():
    #params
    customer_filter = request.args.get('customer_filter', '')
    product_filter = request.args.get('product_filter', '')
    sort_by = request.args.get('sort_by', '')

    quantity_min = request.args.get('quantity_min', '')
    quantity_max = request.args.get('quantity_max', '')

    conn = get_db_connection()
    cursor = conn.cursor()

    query = '''
    SELECT
        customers.name AS customer_name,
        products.name AS product_name,
        orders.quantity AS order_quantity,
        orders.order_date AS order_date,
        orders.total_price AS order_total
    FROM orders
    JOIN customers ON customers.id = orders.customer_id
    JOIN products ON products.id = orders.product_id
    WHERE 1=1
    '''

    params = []

    if customer_filter:
        query += " AND customers.name LIKE %s"
        params.append(f'%{customer_filter}%')

    if product_filter:
        query += " AND products.name LIKE %s"
        params.append(f'%{product_filter}%')

    if quantity_min:
        query += " AND orders.quantity >= %s"
        params.append(int(quantity_min))

    if quantity_max:
        query += " AND orders.quantity <= %s"
        params.append(int(quantity_max))
    if sort_by == 'date':
        query += " ORDER BY orders.order_date"
    elif sort_by == 'price':
        query += " ORDER BY orders.total_price DESC"
    elif sort_by == 'quantity':
        query += " ORDER BY orders.quantity DESC"

    cursor.execute(query, params)
    orders = cursor.fetchall()
    cursor.close()
    conn.close()

    #xlsx
    wb = Workbook()
    ws = wb.active
    ws.title = "Заказы"

    #headers
    ws.append(['Клиент', 'Товар', 'Количество', 'Дата заказа', 'Общая цена'])

    #data
    for order in orders:
        ws.append(order)

    #save
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(output,
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                     as_attachment=True,
                     download_name='orders.xlsx')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')

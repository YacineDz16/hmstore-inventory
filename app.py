from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# إنشاء أو تحديث قاعدة البيانات

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        sku TEXT,
        stock_quantity INTEGER,
        sold_quantity INTEGER DEFAULT 0,
        buy_price REAL,
        sell_price REAL
    )''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/products', methods=['GET'])
def get_products():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('SELECT * FROM products')
    rows = c.fetchall()
    conn.close()
    products = []
    for row in rows:
        available = row[3] - row[4]  # المتبقي = الكمية الأصلية - المبيعات
        product = {
            'id': row[0],
            'name': row[1],
            'sku': row[2],
            'stock_quantity': row[3],
            'sold_quantity': row[4],
            'buy_price': row[5],
            'sell_price': row[6],
            'available_quantity': available
        }
        products.append(product)
    return jsonify(products)

@app.route('/api/products', methods=['POST'])
def add_product():
    data = request.get_json()
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('INSERT INTO products (name, sku, stock_quantity, sold_quantity, buy_price, sell_price) VALUES (?, ?, ?, ?, ?, ?)', (
        data['name'],
        data['sku'],
        data['stock_quantity'],
        0,
        data['buy_price'],
        data['sell_price']
    ))
    conn.commit()
    conn.close()
    return jsonify({'message': 'تمت الإضافة بنجاح'})

@app.route('/api/products/<int:id>', methods=['PUT'])
def update_product(id):
    data = request.get_json()
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('UPDATE products SET name=?, sku=?, stock_quantity=?, sold_quantity=?, buy_price=?, sell_price=? WHERE id=?', (
        data['name'],
        data['sku'],
        data['stock_quantity'],
        data['sold_quantity'],
        data['buy_price'],
        data['sell_price'],
        id
    ))
    conn.commit()
    conn.close()
    return jsonify({'message': 'تم التعديل بنجاح'})

@app.route('/api/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('DELETE FROM products WHERE id=?', (id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'تم الحذف بنجاح'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

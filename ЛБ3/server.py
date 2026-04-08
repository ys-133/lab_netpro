import sqlite3
from flask import Flask, request, jsonify, g
from functools import wraps
import os

app = Flask(__name__)
DB_NAME = "shop.db"

# --- [Hard] Робота з БД (SQLite) ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_NAME)
        # Щоб отримувати результати як словники (dict), а не кортежі
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    """Ініціалізація БД: створення таблиць товарів та користувачів"""
    with app.app_context():
        db = get_db()
        # Таблиця товарів (id, name, price, size)
        db.execute('''CREATE TABLE IF NOT EXISTS items (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        price REAL NOT NULL,
                        size TEXT NOT NULL
                    )''')
        
        # Таблиця користувачів для Auth
        db.execute('''CREATE TABLE IF NOT EXISTS users (
                        username TEXT PRIMARY KEY,
                        password TEXT NOT NULL
                    )''')
        
        # Додамо дефолтного юзера (admin:secret), якщо його немає
        cursor = db.execute("SELECT * FROM users WHERE username = ?", ('admin',))
        if not cursor.fetchone():
            db.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('admin', 'secret'))
            db.commit()
            print("Admin user created (user: admin, pass: secret)")

# --- Аутентифікація (HTTP Basic Auth) ---
def auth_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not auth.username or not auth.password:
            return jsonify({"message": "Authentication required"}), 401
        
        # Перевірка в БД [Hard]
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (auth.username,)).fetchone()
        
        if user and user['password'] == auth.password:
            return f(*args, **kwargs)
        
        return jsonify({"message": "Invalid credentials"}), 401
    return decorated

# --- Endpoints ---

@app.route('/items', methods=['GET'])
@auth_required
def get_items():
    """Отримати список усіх товарів"""
    db = get_db()
    cursor = db.execute("SELECT * FROM items")
    items = [dict(row) for row in cursor.fetchall()]
    return jsonify(items), 200

@app.route('/items', methods=['POST'])
@auth_required
def create_item():
    """Створити новий товар"""
    data = request.get_json()
    
    # Валідація
    if not data or not all(k in data for k in ('name', 'price', 'size')):
        return jsonify({"error": "Missing fields. Required: name, price, size"}), 400
    
    db = get_db()
    cursor = db.execute("INSERT INTO items (name, price, size) VALUES (?, ?, ?)",
                        (data['name'], data['price'], data['size']))
    db.commit()
    
    return jsonify({"message": "Item created", "id": cursor.lastrowid}), 201

@app.route('/items/<int:item_id>', methods=['GET'])
@auth_required
def get_item(item_id):
    """Отримати один товар за ID"""
    db = get_db()
    item = db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    
    if item is None:
        return jsonify({"error": "Item not found"}), 404
    
    return jsonify(dict(item)), 200

@app.route('/items/<int:item_id>', methods=['PUT'])
@auth_required
def update_item(item_id):
    """Оновити товар"""
    data = request.get_json()
    db = get_db()
    
    # Перевіримо, чи існує товар
    item = db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if item is None:
        return jsonify({"error": "Item not found"}), 404

    # Оновлюємо поля (якщо вони є в запиті)
    name = data.get('name', item['name'])
    price = data.get('price', item['price'])
    size = data.get('size', item['size'])
    
    db.execute("UPDATE items SET name = ?, price = ?, size = ? WHERE id = ?",
               (name, price, size, item_id))
    db.commit()
    
    return jsonify({"message": "Item updated"}), 200

@app.route('/items/<int:item_id>', methods=['DELETE'])
@auth_required
def delete_item(item_id):
    """Видалити товар"""
    db = get_db()
    cursor = db.execute("DELETE FROM items WHERE id = ?", (item_id,))
    db.commit()
    
    if cursor.rowcount == 0:
        return jsonify({"error": "Item not found"}), 404
        
    return jsonify({"message": "Item deleted"}), 200

if __name__ == '__main__':
    # Ініціалізація БД перед запуску
    if not os.path.exists(DB_NAME):
        init_db()
    else:
        # Переконаємось, що таблиці існують навіть якщо файл є
        init_db()
        
    app.run(port=5000, debug=True)

import sqlite3
import random
from datetime import datetime, timedelta

def create_dummy_db():
    conn = sqlite3.connect('sample.db')
    cursor = conn.cursor()

    # Create Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create Products table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        price REAL NOT NULL,
        stock INTEGER NOT NULL
    )
    ''')

    # Create Orders table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        product_id INTEGER,
        quantity INTEGER NOT NULL,
        order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(product_id) REFERENCES products(id)
    )
    ''')

    # Insert Dummy Data if empty
    cursor.execute('SELECT COUNT(*) FROM users')
    if cursor.fetchone()[0] == 0:
        users = [
            ('Alice Smith', 'alice@example.com'),
            ('Bob Johnson', 'bob@example.com'),
            ('Charlie Brown', 'charlie@example.com'),
            ('Diana Prince', 'diana@example.com'),
            ('Evan Wright', 'evan@example.com')
        ]
        cursor.executemany('INSERT INTO users (name, email) VALUES (?, ?)', users)

    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        products = [
            ('Laptop', 999.99, 50),
            ('Smartphone', 699.99, 200),
            ('Headphones', 149.99, 100),
            ('Monitor', 299.99, 30),
            ('Keyboard', 79.99, 150)
        ]
        cursor.executemany('INSERT INTO products (name, price, stock) VALUES (?, ?, ?)', products)

    cursor.execute('SELECT COUNT(*) FROM orders')
    if cursor.fetchone()[0] == 0:
        orders = []
        for _ in range(20):
            user_id = random.randint(1, 5)
            product_id = random.randint(1, 5)
            quantity = random.randint(1, 3)
            # random date within last 30 days
            days_ago = random.randint(0, 30)
            order_date = datetime.now() - timedelta(days=days_ago)
            orders.append((user_id, product_id, quantity, order_date.strftime('%Y-%m-%d %H:%M:%S')))
        
        cursor.executemany('INSERT INTO orders (user_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?)', orders)

    conn.commit()
    conn.close()
    print("Successfully generated sample.db with dummy data.")

if __name__ == '__main__':
    create_dummy_db()
